# Math Notes repair campaign · 2026-12-27

> **Retired 2026-12-29.** The harness scripts, its durable state and the launchd plist were
> archived at `~/.local/share/math-notes-repair/archive/2026-12-29/{codex-harness,launchd}/`.
> Commands and paths below are historical (nothing is installed or loaded any more).

## Checkpoint at resumption

The original clean main was `25057685ac`, 1,237 commits ahead of origin/main. The SQLite backup in
`~/.local/share/math-notes-codex/campaign/baseline.db` passed integrity checks and matched all 1,071 IDs
in the pinned 21 December queue (SHA-256 `67dc32dc38daa119abd202dd2f3c0eedd0dd329c8938913f0c5876922b3bfe69`).
Campaign 5 had 697 committed, 189 unchanged, 135 blocked, 50 partial, zero errors, zero queued and
zero leased. Variant rows represent earlier asset history, so topic state is counted from topics.
No new round had started when the delegation was interrupted. At resumption the same counts and
a clean checkout at `b2ef8dbcd1` were confirmed. No earlier handoff or final message was present.

The 54 original repair tests passed. On a copy of the database, a topic last handled in campaign 1
could be claimed again in campaign 6 immediately after release. A different owner could also
release it. Commit `b2ef8dbcd1` fixed these and bounded crash retries in a scoped campaign.
All 57 tests then passed. The initial garbage collection removed 139 abandoned directories
(938.3 MB). The historical error log recorded 81 dirty checkout failures and one failed Git commit.

## Reproduction evidence

Chromium 159.0.8154.6 measured the reading edition and Skill rebuild for each of 185 × 6 variants.
The 185 source rows, file fingerprints, page counts and per-element dimensions are saved in
`~/.local/share/math-notes-codex/campaign/baseline-measurements.jsonl`. There were 14 topics with
reading-only layout errors, 14 with rebuild-only errors, 8 with both and 149 with neither.
110 topics had at least one HTML discrepancy. The ten ALE-P3 cases each failed inputs()
on zh-CN/douyin. Their additional illustrated explanation is reading page 3 in all six editions.
The source and exported card counts already agreed. The original page screenshots live under
`~/.local/share/math-notes-codex/evidence/mapping/` and initial layout captures under `evidence/preflight/`
in the same directory, outside the repair screenshot retention pool.

## Operations

```sh
tools/repair_background.sh status
tools/repair_background.sh health
tools/repair_background.sh monitor
/tmp/math-notes-codex/status.sh
~/.local/share/math-notes-codex/harness/status.sh
/tmp/math-notes-codex/cancel.sh
/tmp/math-notes-codex/resume.sh
```

The loopback dashboard is at http://127.0.0.1:8001/. Delegation state and logs live under
`~/.local/share/math-notes-codex/{state.d,checkpoints.jsonl,logs/}`. The scripts live in
`/tmp/math-notes-codex/` and its durable mirror `~/.local/share/math-notes-codex/harness/`.
Delegation controls are separate from repair STOP and resume. The production monitor is independent.
