# Snowball V2 audit

## Starting evidence · 2026-12-31 UTC

The [inventory](inventory.json) records the exact order returned by `catalog.load()` at
`4cf0e9852860ad7cfb8ba4700038edf96d3c43b9`. It contains 1,138 unique IDs, 169 reciprocal
prerequisite edges and 70 candidates. The old queue covers the 1,071 IDs with six decks.
All 67 remaining IDs have empty slots. No legacy ID falls outside the catalog.
The site build decoded and packaged 6,426 editions. Editorial approvals total zero.

SQLite integrity and the Pi digest matched. All 881 committed and 190 unchanged rows
remain historical. Of 1,025 commit references, 22 needed abbreviation expansion.
Only SUP-PRI-066 points outside the starting ancestry. Its original ea1be36d59 and
cac7d2834582a5e44bc050f04de816d5717fd256 have stable patch ID
`8ebee36919688f324977764cf74c1c9dc327d7c0`. Their catalog and view trees match.
The 46 empty commit references belong to unchanged rows. The V2 verified count starts at zero.

The old Pi settlement hook is disabled. Its snapshot covers only its original ledger.
That controller journals before copying files, requires a clean tree to recover and
runs up to two editing workers. A crash halfway through copying leaves the clean-tree
test unsatisfied. The new controller shares its exclusive lock, uses the same database,
and allows mixed original and verified file hashes during recovery.
The previous controller's STOP file and the extension toggle remain untouched.

## Running and observing

Use the repair virtual environment in the repository root on `audit/snowball-v2`.

```sh
export PATH="$HOME/.local/share/math-notes-repair/venv/bin:$PATH"
export TMPDIR=/private/tmp
python -m tools.repair.snowball status
python -m tools.repair.snowball run
```

The live [local report](../../.state/snowball/audit-summary.md) and machine-readable
`.state/snowball/checkpoint.json` are projections. The local directory is ignored.
While a controller is running, status shows the last checkpoint. Read heartbeat.json
for the most recent CLI poll. Read events.jsonl for failures and the invocation stage.
The durable operation and all past attempts remain in queue.db. The report in each
topic commit carries the operation ID. Use `git log --grep=Snowball-Operation` to
locate commits and compare against the receipt SHA. Never change publication status
based on a review record.

Create `.state/snowball/STOP` to stop the supervisor. After resolving the cause, remove
only that stop file and run the same command to recover. Use `retry TOPIC` in place
of `status` to re-enqueue a blocked or verified topic with new evidence. Leave Git
locks and conflicting user edits intact. If ownership or a commit cannot be established,
inspect the event, Git trailer, changed paths and hashes before resuming.

## Acceptance still outstanding

The mission requires 1,138 individual audit records with current receipts, complete
applicable assets, no open defects, stale receipts or queued work, a clean reconciliation,
a full build and test run and independent final review. An empty runnable queue alone
cannot confer acceptance. Missing decks remain unresolved. No mass generation,
publication or merging is part of the controller.
