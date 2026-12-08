# Batch 03 — area and perimeter (2026-12-05)

Base: 69c60d2ce406d56aac4946983912cec02ac977e2. Continuation of #43; deliberately disjoint from #44/#45.
Directly inspected all 30 original HTML files and ten canonical source decks, plus the matching Grade Three catalog entries. The three platform bodies match within each language when removing footer and platform attributes. Source-level review only, no claim of human visual approval.

| ID | Findings | Revision |
| --- | --- | --- |
| PRI-G03-S2-C06-001 | Counting grids lacks explicit non-overlap/no-gap condition; cut/rearrange is named but not explained. | Area definition, covering conditions, concrete rearrangement and recap. |
| PRI-G03-S2-C06-002 | Approximate palm/tile analogy can confuse side length with area or actual size. | Measurable square constructions, explicitly schematic picture, unit choice. |
| PRI-G03-S2-C06-003 | Adjacent formula and grid renderer use opposite multiplication order; square's given side is only in caption; formula scope omitted. | Consistent factor order, commutativity, explicit side length, same-unit and shape conditions. |
| PRI-G03-S2-C06-004 | Only large-to-small conversion; physical area vs numerical measure not distinguished; no visual count. | Half-grid labelled explicitly, reverse exercise, two-step conversion. |
| PRI-G03-S2-C07-002 | Only one direction of independence of perimeter and area is demonstrated. | Both counterexamples, positive sides and common units. |

## Validation and boundaries

Use the existing Skill and existing six-edition renderer, not a new renderer. Preflight each topic against an immutable baseline; validate exact examples, schema, communication, bilingual parity; render all six, validate PNG decode/hash/order and body parity, retain pending approvals. Push one validated topic commit at a time on the isolated review branch so later failures do not discard earlier successes. No queue or catalog mutations, no external publication, no deployment-gate changes. Candidate code is not evidence that rebuilt assets exist; consult the actual workflow and commit history. Main Pages deployment still exceeds its capacity budget.

## 2026-12-08 consolidated repair evidence

- PR #46 is superseded; its original branch remains available. The canonical repair incorporates its area-versus-perimeter distinction and before/after deterministic asset auditing.
- [47997656077](https://github.com/1998x-stack/math-notes/actions/runs/47997656077) validated and pushed C06-001 through C06-003; C06-004 exposed oversized conversion MathML.
- [47998072336](https://github.com/1998x-stack/math-notes/actions/runs/47998072336) revalidated the first three and validated/pushed C06-004; C07-002 exposed an English visual perimeter-card overflow.
- [47998373669](https://github.com/1998x-stack/math-notes/actions/runs/47998373669) passed after retaining the rectangle's positive same-unit dimensions in a more compact visual card. All five topics have six rendered editions; final asset commit: `e65d2cf98ad1c74d4d7e5ad0f0cdba5adee4d9a5`.
- Total: 5 topics / 30 rendered editions; candidate preflight, per-topic before/after asset audit, schema, bilingual structure, platform-body consistency, and deterministic browser-export gates passed. Independent math-agent and human visual review on these revisions remain NOT_RUN; publication remains reviewing. No Pages size-gate changes.
- Evidence-only commit triggers general PR CI against the final asset tree. Do not merge until that check is green.
