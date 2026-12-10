# Evidence-backed BLOCKED recovery candidates

These two bilingual source drafts address the committed 2026-12-04 snapshot in
`data/production-blocked.json`. They are not publications, checkpoints, reviewer
PASS records, or proof that the live SQLite queue contains only these two topics.

| Topic | Draft changes |
| --- | --- |
| PRI-G01-S1-C04-001 | Complete forward/backward and even sequences; ten countable sticks; place-value counter examples for 11, 15 and 18; physical-stick practice and immediate feedback; 10 and 20 with zero ones. |
| PRI-G01-S2-C04-001 | Distinguish material from unit; preserve source denomination examples without claiming current circulation; worked yuan/jiao and jiao/fen conversions; matching independent practice and feedback, including reverse conversions. |

The counter scenes use existing closed figure_scene geometry; captions identify
the tens and ones positions. The stick activity requires real sticks for the
bundling exercise. The RMB image is a schematic note, not a currency reproduction.

Run the offline candidate regression suite:
```sh
python -m unittest discover -s scripts/tests -p test_blocked_recovery_candidates.py -v
```
These tests do not replace independent math review, actual HTML/PNG export, or
visual/layout inspection.

## Batch 04 editorial depth review (2026-12-10)

- Counting: the original step-two list starts at 2 only. An independent task
  starts at 15 and produces 17, 19; the step remains 2. The 18 answer caption
  identifies the actual place-value beads, rather than describing loose sticks
  as if they were shown. The earlier concrete stick activity remains intact.
- RMB: adjacent-unit examples used exact multiples of ten. The mixed-unit task
  converts 2 yuan 3 jiao into 23 jiao, then checks the reverse regrouping.
  No claim about present circulation is added.
- Both additions use separate question and answer cards, retain the previous
  recap and practice IDs, and are covered by the candidate regression suite.
  These are source changes only; they do not constitute local recovery,
  independent mathematical approval, or a rendered asset receipt.

## Apply one topic at a time on the actual production checkout

1. Stop the controller safely and resolve any pending recovery or migration
   transaction. Confirm the current branch binding and exact queue evidence.
2. Run `python -m scripts.cli triage --topic ID` and
   `python -m scripts.cli inspect --topic ID`. Only when the current checkpoint
   is eligible for explicit repair, with protected slots empty and no seal, use:
```sh
python -m scripts.cli retry --key ID --repair --candidate scripts/recovery_candidates/ID.json
python -m scripts.cli run --topic ID
python -m scripts.cli verify --topic ID
```
   Replace ID with one of the two identifiers above. Do not force the commands
   if the real queue instead reports existing assets, a seal, unsafe paths,
   incompatible runtime, or another recovery category.
3. Inspect actual six-edition assets and mathematical review; stop on failure.
   Repeat for the second ID only after the first has been reconciled.
4. After the controller stops, export the real queue snapshot via
   `python -m scripts.export_blocked` and review it before committing.

No state or publication flags are changed by the drafts. No independent Agent
review or browser rendering has been performed when authoring them remotely.
