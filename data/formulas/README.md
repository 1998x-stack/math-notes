# 数学公式声明库 / Formula Registry

`data/topics/` 仍是唯一权威知识点来源。此目录是逐条源公式对应的数学语义层，不替换原文，不宣称整条知识点已审核。

- `curated.jsonl`：人工明确数学语义、适用条件和 AST 的编辑输入。必须精确匹配 topic_id/index/source_text/source_context_sha256；原文或教学语境变更时构建失败，要求重新确认。
- `records/<stage>/<track>.jsonl`：由 compiler 生成，每条原始 formula 对应一条记录，按原 JSONL 分片，不手工编辑。
- `schema.json`：注册表数据结构；符号 claim 的严格语法和数学约束由现有 Skill verifier 强制执行。
- `summary.json`：生成的统计，source_digest 由完整来源对象（含原文和语境哈希）派生。无需依赖易变化的 Git HEAD，Git 历史可追溯。
- ID `<topic-id>-F001` 为源公式位置的稳定定位符（不是可永久复用的语义 ID）；源公式重排或修改后哈希变化，引用者必须检查 hash，不能假设内容相同。

## 语义和验证状态

| status | meaning |
|---|---|
| VERIFIED_NUMERIC | exact rational numeric relation evaluates true |
| VERIFIED_SYMBOLIC | curated symbolic statements PROVED by Skill CAS |
| FALSE_NUMERIC_REVIEW | numeric relation evaluates false; might be a counterexample, not auto-corrected |
| AMBIGUOUS_NOTATION_REVIEW | notation grouping ambiguous; no inferred statement |
| UNDEFINED_NUMERIC_REVIEW | undefined arithmetic; manual context review |
| REVIEW_REQUIRED | no sufficiently certain semantic conversion; original preserved |

`semantic_kind` identifies the interpreted mathematics; `interpretation` distinguishes exact numeric syntax from editorial interpretation. A source formula can contain multiple statements. Never interpret a definition such as a+b=c as a universal identity. Curated claims support identity, derivative, antiderivative, definite-integral and equation-solutions. These are not automatically inferred from legacy text; each source must be interpreted explicitly.

## Examples

Numeric chain `5 = 1 + 4` → `{"kind":"numeric-relation","terms":[5,["add",1,4]],"relations":["eq"]}`.

Symbolic identity `(a+b)² = a² + 2ab + b²` → `{"kind":"identity","variables":["a","b"],"domain":{"kind":"real","exclude":[]},"lhs":["pow",["add","a","b"],2],"rhs":["add",["pow","a",2],["mul",2,"a","b"],["pow","b",2]]}`.

## Regeneration

```sh
python -m pip install jsonschema -r .pi/skills/math-note-design/requirements-symbolic.txt
python scripts/formulas/compile_registry.py --write
python scripts/formulas/compile_registry.py --check
```

Do not edit generated records. Review additions to curated.jsonl, require CAS proof for every declared claim, regenerate and commit together. Existing website and production pipeline continue reading original topics; the registry is an additive data source for future integration. Verification means the machine assertion is true in its stated domain, not that source wording, all pedagogical details or a published note are independently certified.

## Review extension

- Registry reuses the exact Skill symbolic AST and claim schema; compiler rejects schema drift. In addition to identities, it accepts derivative, antiderivative, definite-integral and complete finite equation-solution claims. Each curated record uses one semantic kind, and every link in an explicitly migrated equality/solution chain is checked. General parameterized identities, arbitrary assumptions and mathematical definitions still need separate semantic types.
- Each source stores a context digest (title, description and classification); each verification stores a statement digest. Summary records compiler/schema/Skill hashes, SymPy version and curated-file digest. Digests are traceability metadata, not signatures or independent proofs. A changed context requires editorial re-review even if the formula text is unchanged.
- `python scripts/formulas/query_registry.py TOPIC_ID --verified-only` returns source-linked verified records and rejects local source/statement drift. It does not rerun CAS; run `--check` for full regeneration verification.
- Corrected the previously confirmed decimal equality and explicitly grouped the two mixed-division expressions in canonical sources; Git preserves the prior text. Regenerate catalog views and the registry together.
- CI checks committed records without regenerating them. The migration was materialized on an isolated branch; the one-time write job has been removed.

Curated declarations now pin `source_context_sha256` as well as the exact source text. A change in title, description, stage or domain invalidates the curation until explicitly reviewed; use the generated context digest only after checking the new source. `query_registry.py TOPIC_ID --verified-only --reverify` optionally reruns supported math assertions. Numeric evaluation also bounds intermediate rational sizes and AST work. A different checkout's verifier cannot be attributed to the currently imported one.


## P0 assumptions, inequalities and semantic candidates

The registry mirrors the expanded Skill claim schema (inequality, counterexample and explicit assumptions). A counterexample is verified only when its exact witness refutes the stated relation. `semantic_triage` is an advisory source-text classification, independent of verified claims and always review-required; ambiguous equalities are never automatically certified. The summary contains semantic candidate counts and fingerprints for both new verification/triage modules. Curated assumptions stay in the statement AST; no omitted restrictions. Unsupported equality cases, coupled hypotheses and general theorem proofs remain in review.
