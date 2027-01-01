# Rule-change backlog (freeze active)

Freeze declared by monitor at 2027-01-01 19:45 GMT+8. Until `checkpoint.json`
reports `verified >= 30` and three consecutive batches show no wholesale
invalidation:

- Do not edit files under `tools/`, `tests/`, `.pi/skills/math-note-design`,
  `.pi/skills/math-note-repair`, `schemas/`, `scripts/*.py`, `data/taxonomy.json`,
  `data/research/p0-2026-12-03`, or the `.claude/skills/**` mirror. The rules
  digest covers these paths.
- Record new systemic defects here and in the gotchas index. Only topic content
  and durable evidence documents may change.
- Break the freeze only for a total deadlock in which no topic can pass; record
  the reason and affected stale receipt count in this file.

## BD-001 · Publication title metadata cannot be repaired through the candidate interface

- **Observed:** 2027-01-01 19:32 GMT+8, `PRI-G01-S1-C01-001` operation
  `2f7c1413af65458f92916d735a472b9f`. Audit returned `outcome: repair` with
  `changes: {"en.title": "Count them"}`, intending to update
  `publication.json` title (`Count Them`) to the already sentence-case deck title
  (`Count them`). The evaluated deck title was already `Count them`, so
  `pi_repair.apply_changes` correctly raised `ValueError: no effective edits` and
  the topic blocked with `retry: 0`.
- **Cause:** `publication.json` is intentionally immutable during topic repair
  (`transaction.editable` excludes it and `verify_repair_topic` rejects any
  publication change). The audit prompt does not tell the auditor that
  publication metadata is read-only, so it expressed a publication-metadata fix
  as an `en.title` deck-level change, producing a no-op repair rather than a
  clean/limitation outcome.
- **Invariant:** Every `repair` outcome must map to at least one effective change
  within the editable candidate paths; audit findings outside editable paths must
  be returned as limitations or unresolved shared/controller issues, not as
  no-op changes.
- **Repro:**
  ```sh
  python - <<'PY'
  import json, glob
  base = glob.glob('notes/primary/g01/*/PRI-G01-S1-C01-001')[0]
  deck = json.load(open(base + '/en/xiaohongshu/content.json'))
  pub = json.load(open(base + '/en/xiaohongshu/publication.json'))
  print(deck['title'], '|', pub['title'])
  PY
  ```
  Observed `Count them | Count Them`. The latest operation's `AUDIT` event has
  `changes` with the same value already in `content.json`.
- **Proposed post-freeze change:** Add to `AUDIT` prompt: `publication.json` is
  read-only; do not request publication metadata edits; report a publication/deck
  metadata casing mismatch in `limitations` unless it is a visible candidate
  defect. Optionally ignore no-op change keys as validation error with retry
  guidance. Re-audit affected topics after change.
- **Estimated affected topics:** 2 topics / 6 slots currently differ between
  `publication.json.title` and `content.json.title`:
  `PRI-G01-S1-C01-001` (`Count Them` vs `Count them`, 3 en slots) and
  `PRI-G01-S1-C01-004` (`More or Less?` vs `More or less?`, 3 en slots). Other
  topics may trigger the same audit behavior if metadata casing drifts.
- **Current disposition under freeze:** `PRI-G01-S1-C01-001` remains blocked with
  `no effective edits`; continue processing other topics. `PRI-G01-S1-C01-004`
  is in regression and may block on the same issue; do not edit rules to fix it
  until freeze ends.
