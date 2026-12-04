# patches/：流水线原生 patch 格式的可执行改动

每份 `<KEY>.json` 是一个 patch op 数组，格式与 `scripts/bundle.py:resolve_generation` 接受的完全一致：

```json
[{"op":"replace","path":"/en/cards/1/title","value":"Right angle benchmark"}]
```

- 允许的路径：`/(zh-CN|en)/{title,series,goal,curriculum,source}`、
  `/(zh-CN|en)/cards/N/{title,eyebrow,lead,caption,takeaway,cue}`、
  `/(zh-CN|en)/cards/N/blocks/M/{title,text}`。
- **不允许**新增 card/block、不允许改 `formula`/`figure_spec`/`figure_scene`/`layout`
  （这几类改动必须整包重生成，见 README §7.3 / §7.4）。
- 中文与英文成对出现，因为 `scripts/bundle.py:structural()` 要求两侧每个文本字段的
  数字/运算符 token 序列完全一致。

## 重放

```bash
cd /Users/x/Desktop/codes/math-notes
scripts/.venv/bin/python data/research/2026-12-04/blocked-13/harness/replay.py \
    <KEY> data/research/2026-12-04/blocked-13/patches/<KEY>.json
```

`verification-log.txt` 是 13 份 patch 逐一重放的原始输出（schema / parity / communication / 两语言浏览器审计）。

## 实测收口状态

| KEY | schema | parity | comm | layout zh | layout en |
|---|---|---|---|---|---|
| PRI-G02-S1-C02-001 | OK | OK | PASS | PASS | PASS |
| PRI-G02-S1-C02-002 | OK | OK | PASS | PASS | PASS |
| PRI-G02-S1-C04-003 | OK | OK | PASS | PASS | PASS |
| PRI-G02-S2-C07-001 | OK | OK | PASS | PASS | PASS |
| PRI-G01-S2-C06-001 | OK | OK | PASS | FAIL | FAIL |
| PRI-G01-S2-C06-003 | OK | OK | PASS | FAIL | FAIL |
| PRI-G02-S1-C04-001 | OK | OK | PASS | FAIL | FAIL |
| PRI-G02-S1-C04-002 | OK | OK | PASS | FAIL | FAIL |
| PRI-G02-S1-C05-001 | OK | OK | PASS | FAIL | FAIL |
| PRI-G02-S2-C03-001 | OK | OK | PASS | FAIL | FAIL |
| PRI-G02-S2-C03-002 | OK | OK | FAIL(147.4) | FAIL | — |
| PRI-G02-S1-C02-005 | OK | OK | PASS | FAIL | FAIL |
| PRI-G02-S2-C05-002 | OK | OK | PASS | FAIL | FAIL |
| PRI-G02-S2-C06-001 | OK | OK | PASS | FAIL | FAIL |

FAIL 的原因不是 patch 不对，而是**同一主题还有结构性版式溢出**（图 + 2 块挤成 42px 容器），
必须拆卡，见 README §7.4。
