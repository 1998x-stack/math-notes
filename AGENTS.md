# AGENTS.md · Math Notes repository contract

## Scope
- Use .pi/skills/math-note-design/SKILL.md (actual singular "note"; local v4.0.0 with updated WeChat branding) for every requested note. Read its relevant references, content schema, branding and stage rules. Do not invent another renderer or modify either Skill mirror as part of ordinary note creation. The main-branch `profiles.json` is the authoritative brand source; WeChat is 上海初高中数学直通车 / emptyandbetter, not neutral project branding. Both mirrors must remain identical.
- A catalog import, site design, or maintenance request is not permission to mass-generate notes or publish to social media. Generate exactly the selected knowledge point and requested variants. Do not mark unreviewed content published.
- Read README.md, schemas/topic.schema.json, schemas/publication.schema.json and the relevant source row before changes.

## Canonical data and dependency graph
- data/topics/**/*.jsonl is authoritative; append unique IDs, preserve existing IDs and grade-system distinctions. No edits directly to derived views. A source URL must be a real immutable GitHub blob reference for an imported topic (new material: establish a traceable source first).
- Use domain registry; initial labels proposed. Do not force grade or curriculum mapping for cross-level topics. Retain null descriptions until researched. Candidate links are NOT prerequisites; verify scope and mathematical dependency before promoting.
- Every prerequisite_ids edge must have reciprocal successor_ids; no dangling IDs, self-edges, cycles. Do not infer prerequisites solely from chapter order. Retain dependency_status and provenance.
- python tools/catalog.py --write-views and python tools/scaffold.py --write after catalog edits, then python tools/catalog.py. Update import report only for a new migration, not ordinary append.

## Note production (one topic per task)
1. Locate ID, source, audience, prerequisites, mathematical conditions; preserve original problem. Check existing variants in the directory returned by tools/catalog.py note_dir(topic); avoid duplicates.
2. Resolve platform, stage, language, content type and audience mode as required by Skill. Use precise mathematics, independent solution, exact diagram geometry, appropriate practice/feedback and owner footer. Author content.json under notes/<stage>/<track>/<unit>/<ID>/<language>/<platform>/ (e.g. zh-CN/xiaohongshu). Validate with Skill communication.py and build.py.
3. Export real PNG using Skill export.py to png/; do not fabricate screenshots, hashes, manifests, proofs, test results or user feedback. Review every card at phone size and full size; document mathematical checks and concrete visual fixes in review.md. If cannot render, leave draft/reviewing.
4. publication.json is the sole production status. To mark published: real content.json, note.html, png/manifest.json PASS, exact ordered PNG files, review.math=pass, review.visual=pass, review.evidence points to review.md, skill_version and published_at. No social publishing implied.
5. Run python tools/catalog.py; python tools/build_site.py; python -m unittest discover -s tests -v. Browser checks if possible. Do not commit _site, generated ZIPs, caches, proprietary fonts or secrets. Report real limitations, create PR, avoid merge unless authorized.
6. Do not modify previous note assets without explicit revision scope. New language/platform variants are separate folders; published topic counts deduplicate ID, variant counts count folders.

## Website
- Site is derived from JSONL and publication manifests, no manual topic HTML edits. Preserve stable topic URLs and relative links for project Pages. No CDN, secret, network tracking or fake stats.
- Keep pending pages honest: no download button until validated PNG exists; sample assets clearly labelled and excluded from progress. Build must reject missing, corrupt, stale or mismatched PNG and dependency errors.
- On changing routes or theme, verify desktop/mobile, 404, search/filters, individual PNG and ZIP contents. Keep site shell separate from Skill-generated HTML and branding.

## Edition slots
- Default browser and production edition: zh-CN / xiaohongshu. Six slots: zh-CN/en × xiaohongshu/douyin/wechat. Only create requested editions; a placeholder is not a draft. English en-GB maps to en directory. Use variant_id(platform,language) and note_dir(topic). Never silently substitute another edition for browsing/download. For WeChat use owner-supplied 上海初高中数学直通车 / emptyandbetter from the main-branch Skill profile; do not claim official verification.
- For curriculum supplements, use kind=supplement, grade=null unless exact edition and grade verified, source.kind=editorial_syllabus_extension, source.commit=null and allowed real curriculum URL. Record provenance and do not imply complete official coverage.
- The previous catalog snapshot had 956 records: 661 imported and 295 editorial additions. Of the editorial additions, 82 were added in the first December depth audit, including cross-level supplements; the existing 143 A-Level 9709 records now contain formula/term references, NOT full mathematical review. 106 Olympiad plans now have independently authored editorial outlines. Preserve source.original_description=null, source.description_origin=editorial_outline and the source's planned status; do not mistake the outlines for source text or independently verified mathematics.

- Round 2 adds 22 pending editorial topics (16 K12/cross-stage, 6 Cambridge 9709) and fixes six 9709 reference records. That round ended with 149 9709 topics. Historical audit snapshots are immutable; current totals belong in review-report.json. Do not confuse Cambridge 9231 or Pearson Edexcel with the 9709 track.

- 9709 depth audit: 31 net new lessons after reconciling parallel main updates, 180 A-Level records, 987 total catalog records at this revision. See data/research/2026-12-03/a-level-9709/README.md. Preserve historic IDs and note paths; new prerequisites remain editorial proposals and new notes pending.

- P0 audit: before writing a note, consult targeted math correction evidence and run tools/p0_audit.py as needed. Use Shanghai crosswalk candidates only as research leads; retain original canonical grade/term/chapter and verify exact edition before teaching as current. Formula triage flags and editorial prerequisite edges are not complete mathematical verification. Do not use candidate or related edges in the DAG.

- Junior depth integration: 45 new topics, 284 junior records (81 supplements), 1032 catalog records at integration. Retain main IDs and the ID map in data/research/2026-12-03/junior-merge-reconciliation.json; preserve P0 formula evidence.

- Primary depth integration: 43 new topics, 82 primary supplements, 1075 catalog records at integration. See data/research/primary-depth-2026-12-03/merge-reconciliation.json for ID reallocation.

- Senior depth integration: 63 additional domestic senior topics, 126 senior supplements, 1138 total records at integration. Preserve P0 evidence; see data/research/2026-12-03/senior-merge-reconciliation.json.

- Run `python tools/catalog_quality.py` after catalog changes. Formula references can be a precise property or worked example for conceptual topics; do not invent a universal equation. Maintain nonempty descriptions and relevant terms. Keep same-title source tracks distinct and do not infer prerequisites. The unified audit is editorial enrichment, not independent certification.

- Bilingual catalog completion: preserve both Chinese and English titles; check `python tools/catalog_quality.py` and the unified regression tests. Keep source, paths, and review flags intact. Weighing and telephone-model boundary evidence is recorded in `data/research/unified-2026-12-03/bilingual-audit.json`.
