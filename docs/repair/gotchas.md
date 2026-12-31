# Snowball finding index

The [historical index](../gotchas.md) retains the prior production incidents.
See [per-topic records](gotchas/) for individual derivations. Search the local
`.state/snowball/gotchas.json` by cause, invariant, scope, topic, operation or SHA.
Exact normalized triples share a key. Similar wording alone does not establish equivalence.

| ID | Trigger | Evidence and guard |
| --- | --- | --- |
| SB-001 | Localized MathML encodes quantities as solid dots | [Counting parity](abstractions.md), [fixture](../../tests/test_count_parity.py) |
| SB-002 | Process dies after the Git commit and before SQLite receipt | [Recovery cases](patterns.md), [fixture](../../tests/test_snowball.py) |
