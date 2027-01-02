# Snowball finding index

The [historical index](../gotchas.md) retains the prior production incidents.
See [per-topic records](gotchas/) for individual derivations. Search the local
`.state/snowball/gotchas.json` by cause, invariant, scope, topic, operation or SHA.
Exact normalized triples share a key. Similar wording alone does not establish equivalence.

| ID | Trigger | Evidence and guard |
| --- | --- | --- |
| SB-001 | Localized MathML encodes quantities as solid dots | [Counting parity](abstractions.md), [fixture](../../tests/test_count_parity.py) |
| SB-002 | Process dies after the Git commit and before SQLite receipt | [Recovery cases](patterns.md), [fixture](../../tests/test_snowball.py) |
| SB-003 | Later exports leave a previous review digest triple as the last recorded hashes | [Review lineage](abstractions.md), [fixture](../../tests/test_review_lineage.py) |
| SB-011 | An interrupted review leads to another audit of the same inputs | [Proposal replay](patterns.md), [regression tests](../../tests/test_snowball.py) |
| SB-012 | The CLI interprets the final stdin marker as another image | [Attachment boundary](patterns.md), [argument test](../../tests/test_snowball.py) |
| SB-013 | Fixed Pi model image support: metadata, 2-image gateway limit and split visual passes | [Provider config](patterns.md#sb-013), [models config](../../tools/repair/pi-models.json) |
| SB-014 | Mobile matcha/lavender takeaway keeps desktop left border after padding reset | [CSS cascade](abstractions.md#sb-014), [probe fixture](../../tests/test_pi_repair.py) |
| SB-015 | Split image passes disagree in wording and lose attachment evidence | [Visual batches](patterns.md#sb-015), [batch fixture](../../tests/test_snowball.py) |
| SB-016 | External systemic commit moves HEAD during an active operation | [Base discipline](patterns.md#sb-016) |
| SB-017 | Shared Skill renderer change leaves committed note.html/PNG stale | [Stale re-export](patterns.md#sb-017), [sync fixture](../../tests/test_snowball.py) |
| SB-018 | Mobile internal headings start at y=156, above the y=180 central-square boundary | [Safe area](abstractions.md#sb-018) |
| SB-019 | cuboid-net/cube-net visible note says flat-net faces are not seen at once | [Figure note](abstractions.md#sb-019), [shape fixture](../../.pi/skills/math-note-design/evals/test_solid_figures.py) |
| SB-020 | Pi print exits 0 with empty output during a visual batch | [Empty reply retry](patterns.md#sb-020), [fixture](../../tests/test_snowball.py) |
| SB-021 | Audit over-applied the center-square crop to bottom takeaways | [Center-square scope](patterns.md#sb-021) |
| SB-022 | Sequential 19 image batches took minutes and transient batches aborted review | [Parallel batches](patterns.md#sb-022) |
| SB-023 | MathML mtext leading spaces collapse, joining numbers and units | [MathML space](abstractions.md#sb-023), [fixture](../../tests/test_pi_repair.py) |
| SB-024 | Sphere English label overlapped its leader and sphere silhouette | [Sphere label](abstractions.md#sb-024), [shape fixture](../../.pi/skills/math-note-design/evals/test_solid_figures.py) |
| SB-025 | sticks-100 shared aria/title said "separate single sticks" in every language | [Sticks label](abstractions.md#sb-025), [fixture](../../.pi/skills/math-note-design/evals/test_production_figures.py) |
| SB-026 | Audit returned unresolved for delegated visual/hash checks and historical review claims | [Audit scope](patterns.md#sb-026) |
| SB-027 | Mobile footer rule overrode the 32px account name with 30px | [Footer size](abstractions.md#sb-027), [fixture](../../tests/test_pi_repair.py) |
| SB-028 | Audit could not express a deck-level title edit and blocked on `en.title` | [Deck title](patterns.md#sb-028), [fixture](../../tests/test_pi_repair.py) |
| SB-029 | Downscaled preview sheets produced false glyph and footer defects in split review | [Sheet artifacts](patterns.md#sb-029) |
| SB-030 | Audit did not see review-only visual observations on retry | [Review handoff](patterns.md#sb-030) |
| SB-031 | Audit proposed an immutable publication.json title fix as a no-op `en.title` change | [Backlog BD-001](rule-change-backlog.md#bd-001--publication-title-metadata-cannot-be-repaired-through-the-candidate-interface) |
| SB-032 | Gallery `figures/fig-01.png` label defect has no editable topic path | [Backlog BD-002](rule-change-backlog.md#bd-002--gallery-figure-asset-defect-is-outside-editable-topic-paths) |
| SB-033 | Stale historical review.md claims force review unresolved | [Backlog BD-003](rule-change-backlog.md#bd-003--stale-historical-reviewmd-evidence-blocks-candidate-review) |
| SB-034 | Split image-pass glyph misread blocks otherwise pixel-identical editions | [Backlog BD-004](rule-change-backlog.md#bd-004--split-image-pass-glyph-misread-creates-an-unresolvable-conflict) |
| SB-035 | Shared cylinder preset stage wording classified unresolved | [Backlog BD-005](rule-change-backlog.md#bd-005--shared-cylinder-preset-wording-flagged-as-stage-inappropriate-unresolved) |
| SB-036 | Cylinder preset guide-stroke/label collision needs shared generator fix | [Backlog BD-006](rule-change-backlog.md#bd-006--cylinder-preset-guide-strokeflabel-collision-is-outside-candidate-paths) |
| SB-037 | Audit proposed deck-level `en.goal` unsupported by apply_changes | [Backlog BD-007](rule-change-backlog.md#bd-007--audit-proposed-deck-level-engoal-unsupported-by-apply_changes), [fixture](../../tests/test_pi_repair.py) |
| SB-038 | Long English header series interleaves platform label across wrapped lines | [Backlog BD-008](rule-change-backlog.md#bd-008--long-english-header-series-interleaves-platform-label-across-wrapped-lines), [fixture](../../tests/test_pi_repair.py) |
| SB-039 | Shared place-value/clock figure presets emit English SVG title/aria-label in zh-CN decks | [Backlog BD-009](rule-change-backlog.md#bd-009--place-value-figure-preset-emits-english-svg-titlearia-label-in-zh-cn-decks) |
| SB-040 | Audit proposed formula edit through unsupported `changes` key, discarding valid prose repairs | [Backlog BD-010](rule-change-backlog.md#bd-010--audit-proposes-formula-edits-through-unsupported-changes-key) |
| SB-041 | Header wrap fix conflicts with export probe `header metadata overflow` | [Backlog BD-011](rule-change-backlog.md#bd-011--shared-header-flex-wrap-change-causes-header-metadata-overflow-export-gate-failures) |
| SB-042 | Placeholder-only catalog topics cannot be audited without missing editions | [Backlog BD-012](rule-change-backlog.md#bd-012--catalog-topics-with-placeholder-only-workspaces-block-as-missing-editions) |
| SB-043 | Non-JSON Pi review reply escapes as raw JSONDecodeError block | [Backlog BD-013](rule-change-backlog.md#bd-013--pi-review-returned-non-json-reply-causing-unclassified-jsondecodeerror-block) |
| SB-044 | Audit page rewrite dropped explicit labelled takeaway/action gate | [Backlog BD-014](rule-change-backlog.md#bd-014--audit-page-replacement-can-fail-the-communication-takeawayaction-gate) |
| SB-045 | Advisory sub-8px phone-preview SVG label warnings drive review unresolved | [Backlog BD-015](rule-change-backlog.md#bd-015--advisory-sub-8px-phone-preview-svg-label-warnings-drive-review-unresolved) |
| SB-046 | English cover-title slash/wrap ambiguity treated as blocking unresolved | [Backlog BD-016](rule-change-backlog.md#bd-016--review-treats-english-cover-title-wrapslash-ambiguity-as-blocking-unresolved) |
| SB-047 | Deck-level `series` metadata has no permitted repair key | [Backlog BD-017](rule-change-backlog.md#bd-017--deck-level-series-metadata-is-not-editable-through-candidate-keys) |
| SB-048 | Shared angle/arc SVG geometry crosses label regions with sub-8px labels | [Backlog BD-018](rule-change-backlog.md#bd-018--shared-anglearc-svg-geometry-passes-through-label-regions-and-sub-8px-labels) |
| SB-049 | Audit replacement page supplied invalid figure_scene object | [Backlog BD-019](rule-change-backlog.md#bd-019--audit-replacement-page-can-supply-invalid-figure_scene-object-rejected-by-scene-validator) |
| SB-050 | Split image batch returned conclusive:false when attachment not rendered | [Backlog BD-020](rule-change-backlog.md#bd-020--split-image-batch-returns-conclusivefalse-when-attachment-is-not-rendered-causing-review-unresolved) |
| SB-051 | Provider output-token truncation leaves active op / incomplete visual batch block | [Backlog BD-021](rule-change-backlog.md#bd-021--repeated-provider-output-token-truncation-leaves-active-operation-and-blocks-as-incomplete-visual-batch) |
| SB-052 | Shared ruler question-mode figure leaks computed answer text in note.html | [Backlog BD-022](rule-change-backlog.md#bd-022--shared-ruler-figure-question-mode-leaks-answer-text-in-notehtml) |
| SB-053 | English figure card child overflow (svg/FIGCAPTION) blocks layout gate | [Backlog BD-023](rule-change-backlog.md#bd-023--figure-child-overflow-svgfigcaption-blocks-english-editions) |
| SB-054 | Parenthesized MathML grouping (mrow) renders without grouping in delivered PNG | [Backlog BD-024](rule-change-backlog.md#bd-024--parenthesized-mathml-grouping-mrow-renders-without-grouping-in-png) |
