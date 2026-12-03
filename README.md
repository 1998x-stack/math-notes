# math-notes

Math notes workspace. Bundled skill: `math-note-design` **v4.0.0** (latest, incl. WeChat branding).

## Skill locations

The same skill is checked in twice so both harnesses discover it from the repo root:

| Path | Used by |
| --- | --- |
| `.pi/skills/math-note-design/` | Pi |
| `.claude/skills/math-note-design/` | Claude Code |

Both copies are byte-identical. Entry point: `SKILL.md`.

## Provenance

- Source: <https://github.com/1998x-stack/math-notes-design-skill> branch `main` (= `v4.0.0`)
- Commit: `23dbf1c05c39a8c53eb87bbaec45becb5e306c64` — `docs: integrate WeChat into V4`
- Files: 167 (SKILL.md, `references/`, `assets/`, `scripts/`, `examples/`, `evals/`)
- Previous sync: `5aa198b` (v4.0.0 baseline, 165 files)

## Usage

```bash
cd .pi/skills/math-note-design   # or .claude/skills/math-note-design
pip install -r requirements.txt
python scripts/build.py examples/dot-product.json --out output/dot-product.html
python scripts/export.py output/dot-product.html --out output/png
```

See `SKILL.md` for the full workflow, content contract and quality gates.
