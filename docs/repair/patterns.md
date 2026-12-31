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
