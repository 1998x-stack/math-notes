#!/usr/bin/env python3
"""Fail CI on topic/publication JSON Schema 2020-12 or format violations."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from catalog import load

TOPIC_SCHEMA = json.loads((ROOT / "schemas/topic.schema.json").read_text(encoding="utf-8"))
PUBLICATION_SCHEMA = json.loads((ROOT / "schemas/publication.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(TOPIC_SCHEMA)
Draft202012Validator.check_schema(PUBLICATION_SCHEMA)
TOPIC_VALIDATOR = Draft202012Validator(TOPIC_SCHEMA, format_checker=FormatChecker())
PUBLICATION_VALIDATOR = Draft202012Validator(PUBLICATION_SCHEMA, format_checker=FormatChecker())


def publication_errors(record):
    """Return stable, path-aware publication validation failures."""
    failures = []
    for err in PUBLICATION_VALIDATOR.iter_errors(record):
        path = ".".join(map(str, err.absolute_path))
        failures.append(f"{path}: {err.message}" if path else err.message)
    return failures


def main():
    rows = load()
    failures = []
    for row in rows:
        for err in TOPIC_VALIDATOR.iter_errors(row):
            failures.append(f'{row["id"]}: {".".join(map(str, err.absolute_path))}: {err.message}')
    publications = sorted((ROOT / "notes").rglob("publication.json"))
    for path in publications:
        record = json.loads(path.read_text(encoding="utf-8"))
        for error in publication_errors(record):
            failures.append(f"{path.relative_to(ROOT)}: {error}")
    if failures:
        raise SystemExit("JSON Schema validation failed:\n" + "\n".join(failures[:50]))
    print(f"JSON Schema 2020-12: {len(rows)} topics and {len(publications)} publications validated, no errors.")


if __name__ == "__main__":
    main()
