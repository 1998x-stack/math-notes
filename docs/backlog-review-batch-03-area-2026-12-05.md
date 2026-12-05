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
