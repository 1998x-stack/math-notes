# AGENTS.md · Math Notes repository contract

## Scope
- Use .pi/skills/math-note-design/SKILL.md (actual singular "note"; v4.0.0) for every requested note. Read its relevant references, content schema, branding and stage rules. Do not invent another renderer or modify either Skill mirror as part of ordinary note creation.
- A catalog import, site design, or maintenance request is not permission to mass-generate notes or publish to social media. Generate exactly the selected knowledge point and requested variants. Do not mark unreviewed content published.
- Read README.md, schemas/topic.schema.json, schemas/publication.schema.json and the relevant source row before changes.

## Canonical data and dependency graph
- data/topics/**/*.jsonl is authoritative; append unique IDs, preserve existing IDs and grade-system distinctions. No edits directly to derived views. A source URL must be a real immutable GitHub blob reference for an imported topic (new material: establish a traceable source first).
- Use domain registry; initial labels proposed. Do not force grade or curriculum mapping for cross-level topics. Retain null descriptions until researched. Candidate links are NOT prerequisites; verify scope and mathematical dependency before promoting.
- Every prerequisite_ids edge must have reciprocal successor_ids; no dangling IDs, self-edges, cycles. Do not infer prerequisites solely from chapter order. Retain dependency_status and provenance.
- python tools/catalog.py --write-views after catalog edits, then python tools/catalog.py. Update import report only for a new migration, not ordinary append.

## Note production (one topic per task)
1. Locate ID, source, audience, prerequisites, mathematical conditions; preserve original problem. Check existing notes/<ID>/ variants; avoid duplicate.
2. Resolve platform, stage, language, content type and audience mode as required by Skill. Use precise mathematics, independent solution, exact diagram geometry, appropriate practice/feedback and owner footer. Author content.json under notes/<ID>/<variant>/ (e.g. xhs-zh-cn). Validate with Skill communication.py and build.py.
3. Export real PNG using Skill export.py to png/; do not fabricate screenshots, hashes, manifests, proofs, test results or user feedback. Review every card at phone size and full size; document mathematical checks and concrete visual fixes in review.md. If cannot render, leave draft/reviewing.
4. publication.json is the sole production status. To mark published: real content.json, note.html, png/manifest.json PASS, exact ordered PNG files, review.math=pass, review.visual=pass, review.evidence points to review.md, skill_version and published_at. No social publishing implied.
5. Run python tools/catalog.py; python tools/build_site.py; python -m unittest discover -s tests -v. Browser checks if possible. Do not commit _site, generated ZIPs, caches, proprietary fonts or secrets. Report real limitations, create PR, avoid merge unless authorized.
6. Do not modify previous note assets without explicit revision scope. New language/platform variants are separate folders; published topic counts deduplicate ID, variant counts count folders.

## Website
- Site is derived from JSONL and publication manifests, no manual topic HTML edits. Preserve stable topic URLs and relative links for project Pages. No CDN, secret, network tracking or fake stats.
- Keep pending pages honest: no download button until validated PNG exists; sample assets clearly labelled and excluded from progress. Build must reject missing, corrupt, stale or mismatched PNG and dependency errors.
- On changing routes or theme, verify desktop/mobile, 404, search/filters, individual PNG and ZIP contents. Keep site shell separate from Skill-generated HTML and branding.
