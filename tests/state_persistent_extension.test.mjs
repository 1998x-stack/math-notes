// Isolated tests for .pi/extensions/state-persistent.ts (run with: node --test tests/state_persistent_extension.test.mjs)
import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const EXT = new URL("../.pi/extensions/state-persistent.ts", import.meta.url).href;
const mod = await import(EXT);

const FAKE_TOOL = `import pathlib, sys
p = pathlib.Path(".state/fake_status.json")
if not p.exists():
    sys.exit(2)
sys.stdout.write(p.read_text())
`;

function makeStatus(over = {}) {
  const base = {
    ok: true,
    problems: [],
    generated_at: "2026-12-28T10:00:00Z",
    expected_topics: 10,
    counts: { completed: 8, blocked: 2 },
    digest: "a".repeat(64),
    outstanding: ["T1", "T2"],
    actionable: ["T1", "T2"],
    external_blockers: [],
  };
  return { ...base, ...over };
}

function project(status = makeStatus(), { config = {}, enabled = true } = {}) {
  const cwd = mkdtempSync(join(tmpdir(), "state-persistent-"));
  mkdirSync(join(cwd, ".state"), { recursive: true });
  writeFileSync(join(cwd, "fake_status.py"), FAKE_TOOL);
  writeFileSync(join(cwd, ".state/fake_status.json"),
    typeof status === "string" ? status : JSON.stringify(status));
  writeFileSync(join(cwd, ".state/config.json"), JSON.stringify({
    tool: "fake_status.py", max_continuations: 5, stale_limit: 2, prompt_topics: 3, ...config,
  }));
  writeFileSync(join(cwd, ".state/control.json"), JSON.stringify({ enabled }));
  return cwd;
}

function writeStatus(cwd, status) {
  writeFileSync(join(cwd, ".state/fake_status.json"), JSON.stringify(status));
}

function mount(cwd, sessionId = "S1") {
  const pi = {
    handlers: {},
    commands: {},
    sent: [],
    on(event, handler) { (this.handlers[event] ||= []).push(handler); },
    registerCommand(name, options) { this.commands[name] = options; },
    sendMessage(message, options) { this.sent.push({ message, options }); },
  };
  mod.default(pi);
  const notes = [];
  let sid = sessionId;
  const ctx = {
    cwd,
    mode: "print",
    hasUI: false,
    signal: undefined,
    ui: {
      notify: (text, level) => notes.push(["notify", text, level]),
      setStatus: (key, value) => notes.push(["status", key, value]),
    },
    sessionManager: { getSessionId: () => sid },
  };
  const fire = async (event, payload = {}) => {
    const out = [];
    for (const handler of pi.handlers[event] || []) out.push(await handler(payload, ctx));
    return out;
  };
  const boundary = async (extra = {}) => (await fire("agent_before_settle", {
    type: "agent_before_settle", entries: [], continue: false, outcome: "completed", context: {}, ...extra,
  }))[0];
  const control = () => JSON.parse(readFileSync(join(cwd, ".state/control.json"), "utf-8"));
  const log = () => readFileSync(join(cwd, ".state/lifecycle.jsonl"), "utf-8")
    .trim().split("\n").map((line) => JSON.parse(line));
  const command = async (args) => pi.commands.persistent.handler(args, ctx);
  return { pi, ctx, notes, fire, boundary, control, log, command, setSession: (s) => { sid = s; } };
}

test("automatic continuation and partial completion", async () => {
  const cwd = project(makeStatus());
  const h = mount(cwd);
  await h.fire("session_start", { type: "session_start", reason: "startup" });

  const first = await h.boundary();
  assert.equal(first.continue, true);
  assert.equal(first.entries.length, 1);
  assert.equal(first.entries[0].type, "custom_message");
  assert.equal(first.entries[0].display, false);
  assert.match(first.entries[0].content, /continuation 1\/5/);
  assert.match(first.entries[0].content, /T1, T2/);

  await h.fire("agent_start", { type: "agent_start" });
  writeStatus(cwd, makeStatus({
    digest: "b".repeat(64), outstanding: ["T2"], actionable: ["T2"], counts: { completed: 9, blocked: 1 },
  }));
  const second = await h.boundary();
  assert.equal(second.continue, true);
  assert.match(second.entries[0].content, /continuation 2\/5/);
  assert.match(second.entries[0].content, /Next actionable: T2/);
  assert.equal(h.log().filter((e) => e.kind === "continue").length, 2);

  await h.fire("agent_start", { type: "agent_start" });
  writeStatus(cwd, makeStatus({
    digest: "c".repeat(64), outstanding: [], actionable: [], counts: { completed: 10 },
  }));
  const done = await h.boundary();
  assert.equal(done, undefined);
  assert.equal(h.control().enabled, false);
  const settles = h.log().filter((e) => e.kind === "settle");
  assert.equal(settles.at(-1).reason, "no-actionable-tasks");
});

test("successful settlement when all tasks are complete", async () => {
  const cwd = project(makeStatus({ outstanding: [], actionable: [], counts: { completed: 10 }, digest: "d".repeat(64) }));
  const h = mount(cwd);
  await h.fire("session_start", { type: "session_start", reason: "startup" });
  assert.equal(await h.boundary(), undefined);
  assert.equal(h.control().enabled, false);
  assert.ok(h.notes.some(([, text]) => /state-persistent stopped: no-actionable-tasks/.test(text)));
});

test("recorded external blockers do not keep the loop running", async () => {
  const cwd = project(makeStatus({
    outstanding: ["T9"], actionable: [], external_blockers: ["T9"],
    counts: { completed: 9, blocked: 1 }, digest: "e".repeat(64),
  }));
  const h = mount(cwd);
  assert.equal(await h.boundary(), undefined);
  assert.equal(h.control().enabled, false);
  const settle = h.log().find((e) => e.kind === "settle");
  assert.equal(settle.reason, "no-actionable-tasks");
  assert.equal(settle.external, 1);
});

test("stale snapshot is rejected and never treated as completion", async () => {
  const cwd = project(makeStatus());
  const h = mount(cwd);
  writeStatus(cwd, makeStatus({ ok: false, problems: ["digest mismatch (snapshot stale)"] }));
  assert.equal(await h.boundary(), undefined);
  assert.equal(h.control().enabled, false);
  const settle = h.log().find((e) => e.kind === "settle");
  assert.match(settle.reason, /^state-invalid/);
  assert.ok(h.notes.some(([, text, level]) => level === "error" && /state invalid/.test(text)));
});

test("stale label reconciles once the queue changes", async () => {
  const cwd = project(makeStatus({ digest: "1".repeat(64) }));
  const h = mount(cwd);
  const a = await h.boundary();
  assert.equal(a.continue, true);
  await h.fire("agent_start", { type: "agent_start" });
  writeStatus(cwd, makeStatus({ digest: "2".repeat(64), outstanding: ["T2"], actionable: ["T2"] }));
  const b = await h.boundary();
  assert.equal(b.continue, true);
  assert.equal(h.log().filter((e) => e.kind === "continue").at(-1).stale, 0);
});

test("missing or corrupted state files fail closed", async () => {
  // tool exits non-zero: status file missing
  const missing = project(makeStatus());
  writeFileSync(join(missing, ".state/fake_status.json"), "");
  const h1 = mount(missing);
  assert.equal(await h1.boundary(), undefined);
  assert.match(h1.log().find((e) => e.kind === "settle").reason, /^state-invalid/);

  // garbage output
  const garbage = project("not json at all");
  const h2 = mount(garbage);
  assert.equal(await h2.boundary(), undefined);
  assert.equal(h2.control().enabled, false);

  // malformed payloads never pass validation
  const noBlockers = makeStatus();
  delete noBlockers.external_blockers;
  for (const bad of [
    makeStatus({ expected_topics: 0 }),
    makeStatus({ digest: "short" }),
    makeStatus({ actionable: ["A", "B", "C"], outstanding: ["A"] }),
    makeStatus({ ok: false, problems: ["task records missing: 2"] }),
    noBlockers,
    makeStatus({ external_blockers: null }),
    makeStatus({ external_blockers: "T9" }),
    makeStatus({ external_blockers: [1, 2] }),
    makeStatus({ actionable: [], external_blockers: ["T9"] }),
    makeStatus({ counts: { completed: 8, blocked: 1 } }),
    makeStatus({ counts: { completed: "8", blocked: 2 } }),
  ]) {
    assert.throws(() => mod.parseStatus(JSON.stringify(bad)));
  }
  assert.throws(() => mod.parseStatus("{}"));
  assert.throws(() => mod.parseStatus("[]"));
});

test("duplicate boundary events and session switching", async () => {
  const cwd = project(makeStatus());
  const h = mount(cwd);
  const first = await h.boundary();
  assert.equal(first.continue, true);
  const dup = await h.boundary(); // same run, no agent_start in between
  assert.equal(dup, undefined);
  assert.ok(h.log().some((e) => e.reason === "duplicate-continuation-suppressed"));

  await h.fire("agent_start", { type: "agent_start" });
  h.setSession("S2");
  await h.fire("session_start", { type: "session_start", reason: "new" });
  writeStatus(cwd, makeStatus({ digest: "f".repeat(64) }));
  const after = await h.boundary();
  assert.equal(after.continue, true);
  assert.match(after.entries[0].content, /continuation 1\/5/);
  assert.ok(h.log().some((e) => e.kind === "session-reset" && e.session === "S2"));
});

test("no-progress protection stops an unchanged digest", async () => {
  const cwd = project(makeStatus({ digest: "9".repeat(64) }));
  const h = mount(cwd);
  assert.equal((await h.boundary()).continue, true);
  await h.fire("agent_start", { type: "agent_start" });
  assert.equal((await h.boundary()).continue, true);
  await h.fire("agent_start", { type: "agent_start" });
  assert.equal(await h.boundary(), undefined);
  const settle = h.log().find((e) => e.kind === "settle");
  assert.equal(settle.reason, "no-progress");
  assert.equal(h.control().enabled, false);
});

test("budget exhaustion stops the loop", async () => {
  const cwd = project(makeStatus(), { config: { max_continuations: 2, stale_limit: 9 } });
  const h = mount(cwd);
  let digest = 0;
  const step = async () => {
    await h.fire("agent_start", { type: "agent_start" });
    writeStatus(cwd, makeStatus({ digest: String(++digest).repeat(64) }));
    return h.boundary();
  };
  assert.equal((await step()).continue, true);
  assert.equal((await step()).continue, true);
  assert.equal(await step(), undefined);
  assert.equal(h.log().find((e) => e.kind === "settle").reason, "budget-exhausted");
});

test("user abort is respected", async () => {
  const cwd = project(makeStatus());
  const h = mount(cwd);
  assert.equal(await h.boundary({ outcome: "aborted" }), undefined);
  assert.match(h.log().find((e) => e.kind === "settle").reason, /^run-outcome-aborted/);

  h.ctx.signal = { aborted: true };
  assert.equal(await h.boundary(), undefined);
  assert.ok(h.log().some((e) => e.kind === "abort-respected"));
  delete h.ctx.signal;

  await h.fire("agent_settled", { type: "agent_settled", aborted: true });
  assert.equal(h.control().enabled, false);
});

test("API errors settle without continuing and retries re-enter the boundary", async () => {
  const cwd = project(makeStatus());
  const h = mount(cwd);
  assert.equal(await h.boundary({ outcome: "error" }), undefined);
  const settle = h.log().find((e) => e.kind === "settle");
  assert.equal(settle.reason, "run-outcome-error");
  assert.equal(h.control().enabled, true, "an API error must not disable the loop");

  // native retry: agent_end retries then one boundary -> exactly one continuation
  await h.fire("agent_end", { type: "agent_end", messages: [] });
  await h.fire("agent_end", { type: "agent_end", messages: [] });
  await h.fire("agent_start", { type: "agent_start" });
  const cont = await h.boundary();
  assert.equal(cont.continue, true);
  assert.equal(h.log().filter((e) => e.kind === "continue").length, 1);
});

test("compaction entries are preserved and prompts stay bounded", async () => {
  const many = Array.from({ length: 180 }, (_, i) => `TOPIC-${String(i).padStart(3, "0")}`);
  const cwd = project(makeStatus({
    expected_topics: 180, outstanding: many, actionable: many, counts: { completed: 0, blocked: 180 },
  }), {
    config: { prompt_topics: 4 },
  });
  const h = mount(cwd);
  const compaction = { type: "compaction", summary: "earlier work", firstKeptEntryId: null };
  const result = await h.boundary({ entries: [compaction] });
  assert.equal(result.continue, true);
  assert.deepEqual(result.entries[0], compaction);
  assert.equal(result.entries.length, 2);
  const prompt = result.entries[1].content;
  assert.match(prompt, /TOPIC-000, TOPIC-001, TOPIC-002, TOPIC-003/);
  assert.doesNotMatch(prompt, /TOPIC-004/);
  assert.match(prompt, /\(\+176 more\)/);
  assert.ok(prompt.length < 4000);
});

test("resume refuses invalid state and leaves the toggle off", async () => {
  const cwd = project(makeStatus(), { enabled: false });
  const h = mount(cwd);
  writeStatus(cwd, makeStatus({ ok: false, problems: ["digest mismatch (snapshot stale)"] }));
  await h.command("resume");
  assert.equal(h.control().enabled, false, "invalid state must not arm the loop");
  assert.equal(h.pi.sent.length, 0);
  assert.ok(h.notes.some(([, text, level]) => level === "error" && /cannot resume, state invalid/.test(text)));
});

test("commands: on / off / status / resume", async () => {
  const cwd = project(makeStatus(), { enabled: false });
  const h = mount(cwd);
  assert.equal(await h.boundary(), undefined, "disabled by default");

  await h.command("on");
  assert.equal(h.control().enabled, true);
  assert.ok(h.notes.some(([, text]) => /state-persistent on/.test(text)));
  assert.equal((await h.boundary()).continue, true);

  await h.command("off");
  assert.equal(h.control().enabled, false);
  await h.fire("agent_start", { type: "agent_start" });
  assert.equal(await h.boundary(), undefined);

  await h.command("status");
  assert.ok(h.notes.some(([, text]) => /state-persistent v1 · off/.test(text)));

  await h.command("resume");
  assert.equal(h.control().enabled, true);
  assert.equal(h.pi.sent.length, 1);
  assert.equal(h.pi.sent[0].options.triggerTurn, true);
  assert.match(h.pi.sent[0].message.content, /Persistent state reconciliation \(continuation 1\/5\)/);

  writeStatus(cwd, makeStatus({ outstanding: [], actionable: [], digest: "7".repeat(64) }));
  await h.command("resume");
  assert.equal(h.pi.sent.length, 1, "nothing actionable -> no message");
  assert.equal(h.control().enabled, false);
});
