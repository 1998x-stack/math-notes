# Recovery and regression evidence

## SB-002 · Ambiguous commit success · v1

A failed state update can follow a successful Git write. Re-running commit from
the original plan could duplicate the effect. The test worker exits with code
72 after Git returns. Its replacement compares parent, trailer, complete path
set and blob digests against the staged evidence. A real temporary repository
must contain exactly the initial commit and one operation commit. An unrelated
staged file must stay staged. A different edit at any affected path must stop
publication. No checkout, reset, stash, force-push or lock deletion is needed.

The same fixture terminates at each of the seven phase boundaries, during a
partial candidate write, after the first applied file and after index intent.
It corrupts projection files, reopens SQLite and repeats the recovery. Other
cases exercise an occupied Git index, conflicting writer, stale token, unknown
schema, unauthorized publication edits and a supervisor restart. These tests
model process loss on a local filesystem. They cannot guarantee recovery from
disk loss, an unavailable provider, abandoned native Git locks or a machine reboot.

## Ownership

* JSONL owns catalog identity and content. The original SQLite tables own Pi history.
* The snowball.inventory key freezes order in queue.db. sb_tasks owns eligibility,
  attempt counts and the current receipt pointer. sb_operations owns immutable
  completed operation payloads and one active operation. sb_events records transitions.
* Controller ownership uses the old controller.lock and a fresh database token.
  Process death releases the kernel lock. Elapsed wall time cannot steal a live lock.
* Git owns the content and review artifact at each commit. The database binds the SHA
  to the operation after reading back the objects. Every startup checks ancestry,
  worktree changes, topic and report trees, source rows and prerequisite closure.
* Changes to the watched tools, tests, Skill, scripts, schemas and dependency versions
  conservatively invalidate prior receipts. Alternate primary and regression work
  when both are available. All old evidence remains available by operation ID.

## SB-011 · Interrupted independent review

Operation faa4355335bf4c989b46f8115779a40f on PRI-G01-S1-C02-002 recorded the
proposal in SQLite event 182 and passed asset checks at 183. The review hit
a usage limit at 184. Four further audit requests then hit the same limit.
Rebuilding the saved proposal reproduced all six recorded manifest digests.

Only reuse a proposal for the same active STAGE operation, base, pristine
candidate, source and validator fingerprints, reviewer context, guidance and
audit prompt. Compare the saved proposal digest. Missing or incompatible
bindings require a fresh audit. A damaged bound proposal is an error.
Reconstruct and check the candidate, and always require a separate review.
The recovery fixture interrupts a staged write during the first verification
attempt. After reopening the same SQLite database, one audit and two candidate
evaluations yield one Git commit. No approval is cached.

## SB-012 · Attachment boundary

The review of PRI-G01-S1-C02-001 reported a nonexistent image named `-`
in addition to the 37 real attachments. PRI-G01-S1-C02-002 had a similar
diagnostic with 43 images. Codex accepts multiple files per image option.
Terminate option parsing before the stdin marker. The argument fixture checks
this exact boundary. Keep the image-count and visual-verdict requirements.
Recheck earlier receipts and the affected blocked review individually.

## SB-013 · Image attachments on the fixed Pi model · v1

The local Pi models file declares `iagent/standard` with `input: ["text"]`. Pi
therefore strips attachment images before the provider call, and the reviewer
honestly reported that no PNG or preview sheet could be inspected. A synthetic
red-square and blue-circle probe returned `{"saw": false}` under the default
configuration. The gateway itself accepts images for the same fixed model: an
isolated `--agent-dir` whose `iagent/standard` entry declares `["text","image"]`
reported both synthetic shapes and a two-image count correctly.

`tools/repair/pi-models.json` records that verified capability. Each audit or
review copies it into a transient agent directory, copies any local auth file
with mode 0600 when present, and passes `--agent-dir` plus the unchanged provider,
model, thinking level, read-only tool allowlist, JSON schema and offline flags.
No user configuration is modified and no credential is committed. The fixture
checks the image declaration and CLI arguments. This probe is evidence for the
gateway as observed on 2027-01-01; re-run the synthetic probe if the provider or
model changes. Image inspection is still not human approval.

The same gateway also rejects more than two image blocks in one prompt, including
images accumulated by repeated `read` tool calls. Audit and aggregate review passes
therefore never open binary images with `read`; review splits attachments into
batches of at most two fresh read-only `--no-tools` image passes, requires one
conclusive record per global index, and only then asks a text-only pass to compose
the unchanged review schema with the exact total image count. A batch failure
aborts the review; no observation is synthesized by the controller.

## SB-015 · Split image passes and evidence reconciliation · v1

The first full image review of PRI-G01-S1-C01-003 used 19 image-only passes and
one aggregate pass. The batches actually detected a real CSS defect, but the
aggregate also blocked on wording differences (tight versus touching) and on
optional gallery art not appearing on cards. The final verdict could not
distinguish a reproducible defect from an independent pass phrased differently.

Batch prompts now ask for structured per-attachment records, reserve `defects`
for unambiguous visible failures (clipping, overlap, unreadable contrast, wrong
text/footer/labels), explicitly exclude style preferences and speculative CSS
causes, and identify preview sheets as composites. Observations are journaled in
one `REVIEW-IMAGES` event before the aggregate call, so evidence survives a
failed review. The aggregate reconciles records: harmless wording differences
are not contradictions; any concrete reported defect stays unresolved unless
candidate HTML/CSS or gate evidence refutes it. Gallery-only illustrations need
not appear on cards. External historical claims and human approval remain honest
limitations rather than defects of the supplied candidate.

## SB-016 · Systemic commits and active operation base · v1

An operation that fails with a transient provider error remains active at its
recorded base SHA. A later systemic commit moved HEAD, so resuming correctly
failed closed with `unexpected HEAD` and recorded a blocked attempt. The topic
was recovered with `retry`, which created a fresh operation at the new base;
the prior evidence stays in SQLite. Always check that no active operation exists
before committing outside the controller, or reconcile and retry the affected
topic after a systemic change. Never rewrite the operation base or delete the
lock to force recovery.

## SB-017 · Stale rendered editions after a shared Skill change · v1

Changing `assets/card.css` changes `build(content.json)` for every existing
edition. A clean topic audit that returns no content changes would otherwise
run gates against an old `note.html`, fail or hide stale renderings, and block
without a repair path. The evaluator now compares every `note.html` with the
current `build(content.json)` before the audit call. It re-exports stale
editions first so the audit and independent review examine the current renderer;
the proposal binding includes the rebuilt candidate hashes. When content is
unchanged, it records an evidence-only SB-017 finding and keeps the solution and
publication intact. Gates and independent review run on that candidate. Content, practice
linkage and publication stay unchanged. The fixture patches the builder to check
stale detection; real re-exports are verified by the browser and ZIP gates.

## SB-020 · Empty Pi print response · v1

One visual batch of PRI-G01-S1-C01-003 returned exit code 0 with empty stdout,
which was classified as a validation failure and blocked the topic instead of a
transient provider failure. The gateway can drop an occasional response without a
nonzero exit. Empty replies now retain the tail of stderr in the event, classify
as provider failures when the controller sees them, and are retried once within
the same batch call. Nonempty malformed JSON remains a validation failure. The
fixture proves one empty reply is retried and the second response is used.

## SB-021 · Center-square scope · v1

The mobile guidance says the y=180..1260 center-square simulation checks the core
title position and permits header/footer cropping. The PRI-G01-S1-C03-002 audit
extended it into a bottom safe-area gate for takeaways and returned `repair` with
no candidate changes, causing a blocked `no edits` failure. A trial CSS change
adding 68px bottom content padding did not constrain overflowing flex children
(takeaway bottoms reached 1314 on dense sampled cards) and was reverted.

The audit and review prompts now state the documented scope: keep the core title
within the square, allow header/footer and bottom-takeaway cropping, and fail only
on actual clipping, overlap or cut-off text. The audit must return `unresolved`
with the shared fix when a defect requires a Skill/controller change; `repair`
requires actual `changes` or `pages`.

## SB-022 · Parallel review batches · v1

Sequential two-image batches for a five-card six-platform topic needed 19 calls
and roughly four minutes. The gateway handled four concurrent small probe calls
(with distinct image batches) without error. Batch calls now run in a bounded
pool of up to four workers, keep one transient-free retry for exit-0/rate-limit/
connection/timeout replies, validate each global index, and concatenate records
in index order before the aggregate review. Workers skip SQLite journal writes
and write atomic heartbeat files only; the controller thread still owns SQLite.
Evaluator receipts now record the bare fixed model id.

## SB-026 · Audit outcome scope versus delegated checks · v1

Several re-audits returned `unresolved` without a candidate math defect:
PRI-G01-S1-C01-005 flagged a historical review rationale, PRI-G01-S2-C02-001
flagged a shared figure label, and PRI-G01-S1-C02-002 listed only delegated
pixel/hash limitations. The audit now returns `unresolved` only for an
unresolved mathematical/condition/translation/semantics/lesson defect or a
proven shared-component defect requiring a Skill/controller change. Deterministic
gates and the independent review own pixel rendering; the controller owns Git
and hash binding. Historical review claims and optional enrichment are recorded
in limitations, not as blocking findings. `repair` still requires real candidate
`changes` or `pages`.

## SB-028 · Deck-level title repairs · v1

PRI-G01-S2-C02-003's audit correctly requested sentence-case "Hundred chart" for
the English deck title and cover, emitting `changes: {"en.title": ...}`. The
repair gate only accepted `lang.card.field` keys and blocked with
`invalid text field en.title`, even though build uses the deck title for the
HTML title and communication checks inspect it.

`apply_changes` now accepts exactly `en.title` or `zh-CN.title`, validates the
100-character build limit and prose markup/URLs, and updates every platform deck
of that language so same-language parity holds. Card/block fields keep their
existing card-numbered keys and limits. The fixture covers both languages and
rejects unknown deck keys.

## SB-029 · Preview-sheet artifacts in split review · v1

PRI-G01-S1-C02-002's preview sheet was misread as containing malformed Chinese text
(`每个方配上圆的圆`) even though the full-resolution card and content said
`每个方配上圆的圆。` correctly, and PRI-G01-S2-C05-002 had an unreconciled sheet
footer discrepancy. The aggregate review treated these sheet-only conflicts as
unresolved because it could not recheck pixels itself. Preview sheets are
controller-generated composites at reduced scale; standalone card PNGs are the
candidate visual artifacts. Batch prompts now forbid recording defects from
preview sheets, and the aggregate ignores sheet-only defects unless corroborated
by a full-resolution card record or candidate HTML/CSS/gates.

## SB-030 · Passing review concerns to the next audit · v1

The repair loop passes prior semantics and limitations into the audit context so
a blocked review can be repaired on retry. PRI-G01-S1-C02-002's repeated takeaway
heading was recorded only in the review visual text, so the next audit did not
see it. The audit context now carries prior `semantics`, `visual` and
`limitations` observations. Audit prompts also require unique figure_scene object
ids after a repair page rewrite failed with `duplicate id C`.
