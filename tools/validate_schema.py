#!/usr/bin/env python3
"""Fail CI on any topic JSON Schema 2020-12 or URI-format violation."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from catalog import load

schema = json.loads((ROOT / "schemas/topic.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema, format_checker=FormatChecker())
rows = load()
failures = []
for row in rows:
    for err in validator.iter_errors(row):
        failures.append(f'{row["id"]}: {".".join(map(str, err.absolute_path))}: {err.message}')
if failures:
    raise SystemExit("JSON Schema validation failed:\n" + "\n".join(failures[:50]))
print(f"JSON Schema 2020-12: {len(rows)} topics validated, no errors.")
