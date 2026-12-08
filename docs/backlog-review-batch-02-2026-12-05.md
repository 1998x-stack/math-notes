# Backlog review — batch 02: fractions (2026-12-05)

Baseline: 9e095597af8066f042d940d5b2ed5fdd49eabaf6 (PR #42). Independent continuation of batch 01 / PR #43; this branch changes three different topic directories only.

## Direct editorial inspection
Read all 18 original HTML source files and both canonical-language source decks for each of the three topics. Consulted the corresponding Grade Three catalog records. This is source-level inspection, not screenshots or human visual approval.

| Topic | Original issue | Proposed repair |
| --- | --- | --- |
| PRI-G03-S2-C04-001 | Comparison changes apples to dots; no group model for the collection; comparison language overstates different amounts. | Keep apples in both examples, show four equal groups of one vs two, connect unit fraction to division. |
| PRI-G03-S2-C04-002 | Same-numerator rule lacks positivity boundary; no common-whole visual model; exercise checks only same denominator. | Equal-width quarter-cell rows, positive-numerator condition, zero-numerator equality practice and shortcut limitation. |
| PRI-G03-S2-C04-003 | No fraction model; denominator rule and simplification not separated; whole-as-fraction rule needs a nonzero denominator. | Result-only 5/7 circle, explicit positive denominators, separate 1/6+1/6=2/6=1/3 example and recap. |

## Evidence and release boundary
The code is a deterministic editorial candidate, not regenerated assets yet. CI must validate schema, exact numerical examples, bilingual parity, communication, existing renderer, PNG decode/hash/order, platform HTML body parity and publication state. Keep review status pending. No external publication, no queue mutation, no Skill modification. A failure is not a pass; inspect the workflow logs and fix the specific page before merging. The site-derived ZIPs are rebuilt by the normal site builder, not committed here.

Separately, main Pages run 47480664707 stopped at the deployment size gate: 2,523,847,322 bytes vs 1,000,000,000 bytes. This batch does not relax that gate.

## 2026-12-08 consolidated repair evidence

- PR #45 is superseded; its original branch remains available. The canonical revision adds an explicit numerator/denominator card.
- The initial repair run [47997638922](https://github.com/1998x-stack/math-notes/actions/runs/47997638922) validated and pushed C04-001 and C04-002; C04-003 exposed an English recap overflow after the original figure/equation issue was removed.
- Follow-up run [47998011717](https://github.com/1998x-stack/math-notes/actions/runs/47998011717) passed: all three candidates passed preflight, both previously committed topics were revalidated, and C04-003 rendered and committed all six editions at `27195674b5726280d313be5241bdd0f6a844dd7b`.
- Total: 3 topics / 18 rendered editions; schema and deterministic asset gates passed. Independent math-agent and human visual approval on these revisions remain NOT_RUN; publication remains reviewing. The main Pages size gate is unchanged.
- This evidence-only commit triggers general PR CI against the final rendered asset tree, not merely the candidate scripts. Do not merge until that check is green.
