# Branch reconciliation — 2026-12-08

## Scope and baseline

All 32 remote branch refs (31 non-main) were compared against main at `725e969603439f343b153e973d4af0e437cef4cf`. No open PR remained after PR #48. Twenty-eight non-main refs were already ancestors of main. Three remaining refs had six source-only commits combined.

| Ref | Source-only commits | Resolution |
| --- | ---: | --- |
| integration/production-preflight-2026-12-08 | 3 | Retain the tested Python inventory/audit scanner and pinned replay workflow. Manual replay on main is permitted; no automatic Pages deployment or production mutation. |
| review/backlog-html-batch-02-fractions | 1 | Preserve historical editorial report. Keep #44 canonical renderer and 18 validated editions. Do not activate the superseded parity-failing generator or push workflow. |
| review/backlog-html-batch-03-area | 2 | Preserve historical editorial report. Keep #47 canonical renderer, workflow and 30 validated editions; resolve duplicate paths in favor of main. |

The reconciliation commit has the current main plus all three branch heads as parents. This is an explicit curated merge, not a claim that every superseded proposed edit was implemented. Original candidates remain inspectable in Git history. The old scripts and workflow versions are not copied into the active tree; historical editorial suggestions remain available for future individual content review. The notes, data, schemas, Skill, runner, and site trees must remain identical to the pre-reconciliation main.

## Verified evidence

- #44 and #47 merged with successful six-edition rendering and general PR CI; 48 revised editions and 372 PNGs in main.
- #48 merged at `725e969603439f343b153e973d4af0e437cef4cf`, with parent `b7d10108fb2c28ab55960ab249c79b043fc0c7db`, preserving 2,576 source commits. The production preflight [48006593817](https://github.com/1998x-stack/math-notes/actions/runs/48006593817) reported 226 complete path groups, 1,356 manifests, 9,114 PNGs, 2,349 incoming audit objects, zero removals, zero rule-based secret findings. This is not an independent math or human visual review.
- Pages automatic deployment was paused in `99e45e6830512a9fe0a75aaa9df937bc2164c4dd` at the owner's request. All build and validation steps remain enabled. Manual deployment still requires the original capacity gate. Do not interpret merge as live publication.
- The preflight is a reproducible replay of the pinned pre-#48 merge, not an assertion that the same source is still unmerged. The script's paths and expected counts are specific to that batch; a future batch must receive new reviewed parameters. See the workflow inputs/environment and script before reuse.

## Remaining validation

Complete main CI and inspect any failures; do not set human approvals, fabricate seals, reset the local queue, or overwrite existing verified assets. Review remaining editorial observations in the archived reports individually if further pedagogical revisions are wanted. Pages storage redesign and live deployment remain separate tasks.
