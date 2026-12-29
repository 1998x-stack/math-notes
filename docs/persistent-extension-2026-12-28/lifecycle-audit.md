# Lifecycle audit · Pi 1.11.0 (pinned)

Environment audited on 2026-12-28 before writing the extension.

| Item | Value |
|---|---|
| `pi --version` | **1.11.0** (`/opt/homebrew/bin/pi` → `/opt/homebrew/lib/node_modules/@earendil-works/pi-coding-agent`) |
| Package | `@earendil-works/pi-coding-agent@1.11.0`, `type: module`, bin `dist/bundle/cli.js` |
| Low-level agent loop | `@earendil-works/pi-agent-core` (bundled in the same install) |
| Provider / model | provider `iagent` (`https://iagent.iauto.com/v1`, `openai-completions`, `apiKey: $IAUTO_API_KEY`), model id `iagent/standard` ("IAgent Standard", reasoning, 524 288 ctx / 38 400 out) — `~/.pi/agent/models.json` |
| Defaults | `defaultProvider: iagent`, `defaultModel: iagent/standard`, `defaultThinkingLevel: high` — `~/.pi/agent/settings.json` |
| Project trust | `/Users/x/Desktop/codes/math-notes: true` in `~/.pi/agent/trust.json`; project `.pi/extensions` loads after trust (`-a` approves for one process) |
| Pi Core modified? | No. No upgrade performed. |

All line numbers below are from the installed 1.11.0 `dist/` tree; they pin the contract this
extension was written against.

## 1. `agent_before_settle` — the actionable boundary

| Contract | Source |
|---|---|
| Event = `BoundaryState & {type:"agent_before_settle"}` where `BoundaryState = {entries: SessionBoundaryDraft[]; continue: boolean; context: BoundaryContextPreview; outcome: "completed"\|"aborted"\|"error"}` | `dist/core/extensions/types.d.ts:837-850` (`BoundaryState` 837-842, `AgentBeforeSettleEvent` 848-850) |
| Handler result `BoundaryResult = {entries?: SessionBoundaryDraft[]; continue?: boolean}`; omitted fields keep the current proposal | `dist/core/extensions/types.d.ts:843-846`, docs/extensions.md §turn_end / agent_before_settle |
| Draft kinds allowed: `custom`, `custom_message`, `context_edit`, `compaction` | `dist/core/extensions/types.d.ts:804-829` (draft interfaces 804-829, union 829) |
| Registration `pi.on("agent_before_settle", …)` | `dist/core/extensions/types.d.ts:1283` |
| Dispatched through `emitBoundary(...)`, not plain `emit()` | `dist/core/agent-session.js:1713`, docs/extensions.md:750 |
| Emitted only when at least one handler exists (`hasHandlers`) | `dist/core/agent-session.js:1708` |
| Drafts committed before continuation decision; pending custom messages flushed; abort during the boundary suppresses continuation; `continue: true` rejected when `finalContext.canContinue` is false (`_reportInvalidBoundaryContinuation`) | `dist/core/agent-session.js:1707-1733` |
| This is why the extension is the **only** continuation hook: `turn_end` was deliberately not used (a second hook could double-continue). | — |

## 2. Run loop: `agent_end` → retry/compaction → boundary → settle

`AgentSession.prompt()` (`dist/core/agent-session.js:1773`) drives one session-level run
(`dist/core/agent-session.js:1588-1607`):

```
await this.agent.prompt(messages)
while (!this._agentRunAbortRequested) {
    if (await this._handlePostAgentRun()) {          // native retry, compaction retry, queued follow-ups
        if (this._agentRunAbortRequested) break
        await this.agent.continue(); continue
    }
    if (this._agentRunAbortRequested || !(await this._runBeforeSettleBoundary())) break
    if (this._agentRunAbortRequested) break
    await this.agent.continue()                      // ← our continue:true lands here
}
finally { …; await this._emitAgentSettled() }
```

* `_handlePostAgentRun()` (`dist/core/agent-session.js:1667-1705`): abort check → retryable error →
  `_prepareRetry` → error after retries exhausted (`auto_retry_end`) → `_checkCompaction`
  (`:1700`) → `agent.hasQueuedMessages()`. Auto-retry / auto-compaction / queued follow-ups
  therefore happen **before** `agent_before_settle`, and `agent_end` is not a final-idle signal.
* `agent.continue()` re-enters the low-level loop **in the same session** (same session file and
  id; `ctx.sessionManager.getSessionId()` is stable across continuations).
* `_emitAgentSettled()` (`dist/core/agent-session.js:783-800`) emits `agent_settled{aborted}` to
  extensions and the host after the loop ends; deferred `sendCustomMessage(triggerTurn)` calls
  made inside settled handlers run afterwards (`_deferredSettledActions`, `:2060-2064`).

## 3. Other names audited

| Name asked for | Finding in Pi 1.11.0 |
|---|---|
| `agent_end` | `dist/core/agent-session.js` (`_handlePostAgentRun` entry); not final idle — retry/compaction/follow-up follow. Not used by the extension. |
| `agent_settled` | `dist/core/agent-session.js:783-800`, `types.d.ts:852-856`; notification only; work requested here is deferred until all settled handlers finish (`:2060-2064`). Extension uses it only to record `settled` / disable on `aborted`. |
| `finishRun` | exists on the low-level agent: `node_modules/@earendil-works/pi-agent-core/dist/agent.js:369,389` (`finishRun()` clears runtime state); not a hook. |
| `finishTurn` | `AgentSession` wraps `this.agent.finishTurn` (`dist/core/agent-session.js:624-635`) to dispatch the `turn_end` boundary; extension does not use `turn_end`. |
| `prepareNextTurn` / `prepareNextTurnWithContext` | `dist/core/agent-session.js:636-652` — wraps `_compactBeforeNextAssistantResponse` before the next assistant response (compaction compatibility). |
| `getFollowUpMessages` | `node_modules/@earendil-works/pi-agent-core/dist/agent.js:346` (`followUpQueue.drain()`), consumed mid-loop at `agent-loop.js:197-201`. Extension does not queue follow-ups; it returns `continue: true` + one `custom_message` draft. |
| `sendCustomMessage` | `dist/core/agent-session.js:2040-2068`: `deliverAs: "nextTurn"` → pending list; streaming → `followUp`/`steer` queue; idle + `triggerTurn` → `_startRun({messageType:"custom"})`; exposed as `pi.sendMessage` (`context.sendMessage`, `:3810`). Extension calls it only from `/persistent resume` (idle, `triggerTurn: true, deliverAs: "followUp"`). |

## 4. Continuation semantics used

* `continue: true` guarantees **one** next provider request for that boundary invocation
  (satisfied by tool results/steering/follow-ups if those already force a request). An
  unconditional `continue: true` is re-evaluated after the next response and loops forever —
  hence the extension's budgets: `max_continuations`, `max_wall_ms`, `stale_limit` on the queue
  digest, plus one-continuation-per-run (`pendingContinue`, cleared on `agent_start`).
* `custom_message` draft = user-role model message authored by the extension; it does **not**
  run human input hooks, slash commands, skills or prompt templates (docs/extensions.md:748).
* Abort: an aborted run skips `agent_before_settle` (`agent-session.js:1598` checks
  `_agentRunAbortRequested` first), `agent_settled{aborted:true}` ends the run, and the extension
  disables itself on that event so a user abort is never overridden.
* API error: the run ends with `outcome: "error"` → extension settles without continuing and
  keeps `enabled` so a later run (or `/persistent resume`) can continue.
* Compaction: boundary `entries` may carry `compaction` drafts; the extension appends its
  `custom_message` **after** every existing draft (`[...event.entries, draft]`) so compaction
  output survives.
* Session switch: `ctx.sessionManager.getSessionId()` change resets the runtime counters and
  logs `session-reset`.
