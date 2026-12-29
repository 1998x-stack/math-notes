/**
 * state-persistent: keep one Pi session working until every outstanding math-notes task is
 * reconciled, verified and recorded. Authoritative task store stays the repair queue
 * (~/.local/share/math-notes-repair/queue.db), reached through tools/persistent_state.py;
 * .state/manifest.json + .state/task-<ID>.json are the validated local snapshot.
 *
 * One continuation hook only: agent_before_settle. Disabled by default; /persistent on|off|status|resume.
 */
import { execFileSync } from "node:child_process";
import { appendFileSync, existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";

export const VERSION = 1;
export const DEFAULT_CONFIG = {
  max_continuations: 12,
  max_wall_ms: 8 * 60 * 60 * 1000,
  stale_limit: 2,
  tool_timeout_ms: 30_000,
  tool: "tools/persistent_state.py",
  prompt_topics: 8,
};

export interface TaskStatus {
  ok: boolean;
  problems: string[];
  generated_at: string;
  expected_topics: number;
  counts: Record<string, number>;
  digest: string;
  outstanding: string[];
  actionable: string[];
  external_blockers: string[];
}

export interface Runtime {
  sessionId: string | null;
  continuations: number;
  startedAt: number;
  lastDigest: string | null;
  stale: number;
  pendingContinue: boolean;
  disabledReason?: string;
}

type Ctx = ExtensionContext;

function stateDir(cwd: string): string {
  return join(cwd, ".state");
}

export function defaultPython(): string {
  const venv = join(homedir(), ".local/share/math-notes-repair/venv/bin/python");
  return existsSync(venv) ? venv : "python3";
}

function readJson<T>(path: string, fallback: T): T {
  try {
    return JSON.parse(readFileSync(path, "utf-8")) as T;
  } catch {
    return fallback;
  }
}

function atomicWrite(path: string, text: string): void {
  mkdirSync(join(path, ".."), { recursive: true });
  const tmp = `${path}.${process.pid}.tmp`;
  writeFileSync(tmp, text, "utf-8");
  renameSync(tmp, path);
}

export function loadConfig(cwd: string): typeof DEFAULT_CONFIG {
  const raw = readJson<Record<string, unknown>>(join(stateDir(cwd), "config.json"), {});
  const cfg = { ...DEFAULT_CONFIG };
  for (const key of Object.keys(DEFAULT_CONFIG) as (keyof typeof DEFAULT_CONFIG)[]) {
    const value = raw?.[key];
    if (typeof value === "number" && Number.isFinite(value) && value > 0) (cfg as any)[key] = value;
    if (key === "tool" && typeof value === "string" && value.length > 0) cfg.tool = value;
  }
  return cfg;
}

export function loadControl(cwd: string): { enabled: boolean } {
  const raw = readJson<{ enabled?: unknown }>(join(stateDir(cwd), "control.json"), {});
  return { enabled: raw?.enabled === true };
}

export function saveControl(cwd: string, enabled: boolean): void {
  atomicWrite(join(stateDir(cwd), "control.json"),
    JSON.stringify({ enabled, updated_at: new Date().toISOString() }, null, 1) + "\n");
}

export function logEvent(cwd: string, kind: string, detail: Record<string, unknown> = {}): void {
  try {
    mkdirSync(stateDir(cwd), { recursive: true });
    appendFileSync(join(stateDir(cwd), "lifecycle.jsonl"),
      JSON.stringify({ ts: new Date().toISOString(), kind, ...detail }) + "\n", "utf-8");
  } catch {
    /* logging must never break the run */
  }
}

/** Validate the JSON printed by `persistent_state.py status --json`. Fail closed. */
export function parseStatus(raw: string): TaskStatus {
  let data: any;
  try {
    data = JSON.parse(raw);
  } catch {
    throw new Error("status output is not JSON");
  }
  if (!data || typeof data !== "object") throw new Error("status output is not an object");
  if (typeof data.expected_topics !== "number" || data.expected_topics <= 0) {
    throw new Error("status has no expected task inventory");
  }
  if (typeof data.digest !== "string" || data.digest.length !== 64) throw new Error("status digest invalid");
  if (!Array.isArray(data.outstanding) || !Array.isArray(data.actionable)) {
    throw new Error("status lacks task lists");
  }
  if (!Array.isArray(data.external_blockers)) throw new Error("status lacks external blockers list");
  if (!data.counts || typeof data.counts !== "object") throw new Error("status lacks counts");
  if (!Array.isArray(data.problems)) throw new Error("status lacks problems list");
  const lists = [data.outstanding, data.actionable, data.external_blockers];
  if (!lists.every((list) => list.every((id: unknown) => typeof id === "string" && id.length > 0))) {
    throw new Error("status lists must contain topic ids");
  }
  if (Object.values(data.counts).some((n) => typeof n !== "number" || !Number.isFinite(n))) {
    throw new Error("status counts must be numbers");
  }
  const counted = Object.values(data.counts as Record<string, number>).reduce((a, b) => a + b, 0);
  if (counted !== data.expected_topics) {
    throw new Error(`status counts sum ${counted} does not match expected ${data.expected_topics}`);
  }
  const known = new Set<string>(data.outstanding);
  if (!data.actionable.every((id: string) => known.has(id))) throw new Error("actionable is not a subset of outstanding");
  if (!data.external_blockers.every((id: string) => known.has(id))) {
    throw new Error("external blockers are not a subset of outstanding");
  }
  if (data.actionable.length > data.outstanding.length) throw new Error("actionable exceeds outstanding");
  if (data.ok !== true) throw new Error(`state invalid: ${data.problems.join("; ") || "unknown"}`);
  return data as TaskStatus;
}

export function readStatus(cwd: string, cfg: typeof DEFAULT_CONFIG, python = defaultPython()): TaskStatus {
  const out = execFileSync(python, [cfg.tool, "status", "--json"], {
    cwd,
    encoding: "utf-8",
    timeout: cfg.tool_timeout_ms,
    stdio: ["ignore", "pipe", "pipe"],
  });
  return parseStatus(out);
}

export type Decision =
  | { action: "settle"; reason: string }
  | { action: "continue"; reason: string; prompt: string };

export const PROMPT_HEADER = "Persistent state reconciliation";

export function buildPrompt(status: TaskStatus, runtime: Runtime, cfg: typeof DEFAULT_CONFIG): string {
  const counts = Object.entries(status.counts)
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([k, v]) => `${k} ${v}`)
    .join(" · ");
  const shown = status.actionable.slice(0, cfg.prompt_topics);
  const more = status.actionable.length - shown.length;
  const lines = [
    `${PROMPT_HEADER} (continuation ${runtime.continuations}/${cfg.max_continuations}).`,
    "",
    `Authoritative repair queue: ${status.expected_topics} topics · ${counts}`,
    `Outstanding actionable: ${status.actionable.length}` +
      (status.external_blockers.length ? ` · recorded external blockers: ${status.external_blockers.length}` : ""),
    `Next actionable: ${shown.join(", ") || "none"}${more > 0 ? ` (+${more} more)` : ""}`,
    "",
    "Reconcile these records with the actual repository state before acting:",
    "- Determine for each topic whether it is genuinely unfinished, blocked, or awaiting review;",
    "  inspect its content.json/note.html/png, review.md and the queue reason instead of trusting the label.",
    "- Resolve actionable defects, remove internal blockers, complete missing work and required reviews,",
    "  then run the repository validation pipeline (verify_repair_topic.py, tests) for the changed topic.",
    "- Record each resolved topic with concrete evidence:",
    "  python tools/persistent_state.py complete <TOPIC> --commit <sha> --reason \"<what changed + verification>\";",
    "  make one focused local git commit per topic first (never git push).",
    "- If a topic cannot be resolved within current authorization (renderer/layout capability, human",
    "  arbitration), record it honestly:",
    "  python tools/persistent_state.py blocker <TOPIC> --cause \"<precise cause>\" --action \"<required action>\".",
    "- Do not repeat already completed work. Do not mark a topic complete just to end the loop.",
    "- The loop settles by itself when no actionable task remains; keep working until then.",
  ];
  return lines.join("\n");
}

export interface BoundaryInput {
  enabled: boolean;
  outcome: string;
  status: TaskStatus | null;
  statusError?: string;
  runtime: Runtime;
  now: number;
  config: typeof DEFAULT_CONFIG;
}

/** Pure continuation decision: exactly one authoritative hook calls this. */
export function decideBoundary(input: BoundaryInput): Decision {
  const { status, runtime, config, now } = input;
  if (!input.enabled) return { action: "settle", reason: "disabled" };
  if (input.outcome !== "completed") return { action: "settle", reason: `run-outcome-${input.outcome}` };
  if (runtime.pendingContinue) return { action: "settle", reason: "duplicate-continuation-suppressed" };
  if (input.statusError || !status) return { action: "settle", reason: `state-invalid: ${input.statusError || "no status"}` };
  if (status.actionable.length === 0) return { action: "settle", reason: "no-actionable-tasks" };
  if (runtime.disabledReason) return { action: "settle", reason: `halted: ${runtime.disabledReason}` };
  if (runtime.continuations >= config.max_continuations) return { action: "settle", reason: "budget-exhausted" };
  if (now - runtime.startedAt > config.max_wall_ms) return { action: "settle", reason: "wall-clock-exhausted" };
  if (runtime.lastDigest !== null && status.digest === runtime.lastDigest && runtime.stale + 1 >= config.stale_limit) {
    return { action: "settle", reason: "no-progress" };
  }
  return { action: "continue", reason: "outstanding-actionable",
    prompt: buildPrompt(status, { ...runtime, continuations: runtime.continuations + 1 }, config) };
}

export function freshRuntime(sessionId: string | null): Runtime {
  return { sessionId, continuations: 0, startedAt: Date.now(), lastDigest: null, stale: 0, pendingContinue: false };
}

function sessionIdOf(ctx: Ctx): string | null {
  try {
    return ctx.sessionManager?.getSessionId?.() ?? null;
  } catch {
    return null;
  }
}

function summaryLine(status: TaskStatus): string {
  const counts = Object.entries(status.counts).map(([k, v]) => `${k} ${v}`).join(", ");
  return `${status.expected_topics} topics (${counts}) · actionable ${status.actionable.length}` +
    (status.external_blockers.length ? ` · external blockers ${status.external_blockers.length}` : "");
}

export default function statePersistent(pi: ExtensionAPI): void {
  let runtime: Runtime = freshRuntime(null);
  let lastStatus: TaskStatus | null = null;

  const resetForSession = (ctx: Ctx) => {
    const sid = sessionIdOf(ctx);
    if (runtime.sessionId !== sid) {
      runtime = freshRuntime(sid);
      logEvent(ctx.cwd, "session-reset", { session: sid });
    }
  };

  const refresh = (ctx: Ctx, cfg = loadConfig(ctx.cwd)) => {
    try {
      lastStatus = readStatus(ctx.cwd, cfg);
      return { status: lastStatus, error: undefined as string | undefined };
    } catch (err) {
      lastStatus = null;
      return { status: null, error: err instanceof Error ? err.message : String(err) };
    }
  };

  const setFooter = (ctx: Ctx, text?: string) => {
    try {
      ctx.ui?.setStatus?.("state-persistent", text ?? "");
    } catch {
      /* ignore ui failures in headless modes */
    }
  };

  pi.on("session_start", async (_event, ctx) => {
    const sid = sessionIdOf(ctx);
    if (runtime.sessionId !== null && runtime.sessionId !== sid) {
      logEvent(ctx.cwd, "session-reset", { session: sid, previous: runtime.sessionId });
    }
    runtime = freshRuntime(sid);
    const cfg = loadConfig(ctx.cwd);
    const control = loadControl(ctx.cwd);
    if (!control.enabled) {
      setFooter(ctx, "persistent: off");
      logEvent(ctx.cwd, "session-start", { session: runtime.sessionId, enabled: false });
      return;
    }
    const { status, error } = refresh(ctx, cfg);
    logEvent(ctx.cwd, "session-start", {
      session: runtime.sessionId, enabled: true, ok: !!status, error,
      actionable: status?.actionable.length, external: status?.external_blockers.length,
    });
    if (status) setFooter(ctx, `persistent: ${status.actionable.length} actionable`);
    else setFooter(ctx, "persistent: state invalid");
  });

  pi.on("agent_start", async () => {
    runtime.pendingContinue = false;
  });

  pi.on("agent_before_settle", async (event, ctx) => {
    const cfg = loadConfig(ctx.cwd);
    const control = loadControl(ctx.cwd);
    resetForSession(ctx);
    if (!control.enabled) return;
    if (ctx.signal?.aborted) {
      logEvent(ctx.cwd, "abort-respected", { session: runtime.sessionId });
      return;
    }
    const { status, error } = refresh(ctx, cfg);
    if (!status) {
      runtime.disabledReason = `state-invalid: ${error}`;
      logEvent(ctx.cwd, "state-invalid", { session: runtime.sessionId, error });
      setFooter(ctx, "persistent: state invalid");
      try { ctx.ui?.notify?.(`state-persistent: task state invalid (${error}); refusing to continue`, "error"); } catch {}
    }
    const decision = decideBoundary({
      enabled: control.enabled, outcome: event.outcome, status, statusError: error,
      runtime, now: Date.now(), config: cfg,
    });
    if (decision.action !== "continue") {
      if (decision.reason !== "disabled") {
        logEvent(ctx.cwd, "settle", {
          session: runtime.sessionId, reason: decision.reason,
          continuations: runtime.continuations, digest: status?.digest ?? runtime.lastDigest,
          actionable: status?.actionable.length, external: status?.external_blockers.length,
        });
        if (decision.reason === "no-actionable-tasks" || decision.reason === "budget-exhausted"
            || decision.reason === "no-progress" || decision.reason === "wall-clock-exhausted"
            || decision.reason.startsWith("halted") || decision.reason.startsWith("state-invalid")) {
          saveControl(ctx.cwd, false); // stop automatically once settled / halted
          setFooter(ctx, `persistent: stopped (${decision.reason})`);
          try { ctx.ui?.notify?.(`state-persistent stopped: ${decision.reason}`, decision.reason === "no-actionable-tasks" ? "info" : "warning"); } catch {}
        }
      }
      return;
    }
    // Continue: account budget and progress before handing the prompt back.
    if (status) {
      if (runtime.lastDigest !== null && status.digest === runtime.lastDigest) runtime.stale += 1;
      else { runtime.stale = 0; runtime.lastDigest = status.digest; }
      runtime.continuations += 1;
    }
    runtime.pendingContinue = true;
    logEvent(ctx.cwd, "continue", {
      session: runtime.sessionId, n: runtime.continuations, digest: status?.digest,
      actionable: status?.actionable.length, external: status?.external_blockers.length,
      stale: runtime.stale,
    });
    if (status) setFooter(ctx, `persistent: ${status.actionable.length} actionable (run ${runtime.continuations}/${cfg.max_continuations})`);
    return {
      entries: [
        ...event.entries,
        {
          type: "custom_message" as const,
          customType: "state-persistent",
          content: decision.prompt,
          display: false,
        },
      ],
      continue: true,
    };
  });

  pi.on("agent_settled", async (event, ctx) => {
    runtime.pendingContinue = false;
    logEvent(ctx.cwd, "settled", { session: runtime.sessionId, aborted: event.aborted, continuations: runtime.continuations });
    if (event.aborted) {
      saveControl(ctx.cwd, false);
      setFooter(ctx, "persistent: aborted");
    }
  });

  pi.registerCommand("persistent", {
    description: "state-persistent: on | off | status | resume",
    handler: async (args, ctx) => {
      const sub = (args || "").trim().split(/\s+/)[0] || "status";
      const cfg = loadConfig(ctx.cwd);
      resetForSession(ctx);
      if (sub === "on") {
        saveControl(ctx.cwd, true);
        runtime = freshRuntime(sessionIdOf(ctx));
        const { status, error } = refresh(ctx, cfg);
        logEvent(ctx.cwd, "command-on", { session: runtime.sessionId, ok: !!status, error });
        const msg = status ? `state-persistent on · ${summaryLine(status)}` : `state-persistent on · state invalid: ${error}`;
        setFooter(ctx, status ? `persistent: ${status.actionable.length} actionable` : "persistent: state invalid");
        ctx.ui?.notify?.(msg, status ? "info" : "warning");
        return;
      }
      if (sub === "off") {
        saveControl(ctx.cwd, false);
        logEvent(ctx.cwd, "command-off", { session: runtime.sessionId });
        setFooter(ctx, "persistent: off");
        ctx.ui?.notify?.("state-persistent off", "info");
        return;
      }
      if (sub === "resume") {
        runtime = freshRuntime(sessionIdOf(ctx));
        const { status, error } = refresh(ctx, cfg);
        logEvent(ctx.cwd, "command-resume", { session: runtime.sessionId, ok: !!status, error });
        if (!status) {
          saveControl(ctx.cwd, false);
          ctx.ui?.notify?.(`state-persistent: cannot resume, state invalid: ${error}`, "error");
          return;
        }
        if (status.actionable.length === 0) {
          ctx.ui?.notify?.(`state-persistent: nothing actionable · ${summaryLine(status)}`, "info");
          saveControl(ctx.cwd, false);
          return;
        }
        saveControl(ctx.cwd, true);
        const prompt = buildPrompt(status, { ...runtime, continuations: runtime.continuations + 1 }, cfg);
        ctx.ui?.notify?.(`state-persistent resume · ${summaryLine(status)}`, "info");
        setFooter(ctx, `persistent: ${status.actionable.length} actionable`);
        pi.sendMessage(
          { customType: "state-persistent", content: prompt, display: false },
          { triggerTurn: true, deliverAs: "followUp" },
        );
        return;
      }
      if (sub === "status") {
        const control = loadControl(ctx.cwd);
        const { status, error } = refresh(ctx, cfg);
        const lines = [
          `state-persistent v${VERSION} · ${control.enabled ? "on" : "off"}`,
          status ? summaryLine(status) : `state invalid: ${error}`,
          `continuations ${runtime.continuations}/${cfg.max_continuations} · session ${runtime.sessionId ?? "?"}` +
            (status?.external_blockers.length ? ` · external blockers: ${status.external_blockers.slice(0, 6).join(", ")}` : ""),
        ];
        for (const line of lines) ctx.ui?.notify?.(line, "info");
        return;
      }
      ctx.ui?.notify?.("usage: /persistent on|off|status|resume", "warning");
    },
  });
}
