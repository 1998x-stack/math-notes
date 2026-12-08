#!/usr/bin/env python3
"""Read-only pinned production merge inventory and redacted audit scan.

This scans current incoming audit files and source-only historical audit blobs.
Pattern-based scanning is not a comprehensive security certification. A clean
result is not a seal, mathematical review, visual approval, or deployment.
"""
import argparse
import collections
import json
from pathlib import Path
import re
import subprocess

SLOTS = {(lang, platform) for lang in ("zh-CN", "en")
         for platform in ("xiaohongshu", "douyin", "wechat")}
ALLOWED = ("notes/junior/", "notes/senior/", "notes/primary/supplement/",
           "scripts/audit/")
PATTERNS = {
    "private_key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "github_token": re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})"),
    "aws_key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "api_token": re.compile(r"\b(?:sk-[A-Za-z0-9_-]{24,}|xox[baprs]-[A-Za-z0-9-]{20,})\b"),
    "bearer": re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~-]{24,}"),
}
SECRET_FIELDS = re.compile(r"(?i)^(?:api[_-]?key|access[_-]?token|refresh[_-]?token|password|client[_-]?secret|authorization|private[_-]?key|credential)$")

def git(*args):
    return subprocess.check_output(["git", *args])

def entries(ref):
    result = {}
    for row in git("ls-tree", "-r", "-z", ref).split(b"\0"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        mode, kind, sha = meta.decode("ascii").split()
        if kind != "blob":
            raise ValueError("Unexpected non-blob entry")
        result[path.decode("utf-8")] = (mode, sha)
    return result

def secret_fields(value):
    if isinstance(value, dict):
        return sum(
            int(bool(v) and isinstance(v, str) and bool(SECRET_FIELDS.fullmatch(k))) +
            secret_fields(v) for k, v in value.items())
    if isinstance(value, list):
        return sum(secret_fields(x) for x in value)
    return 0

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--main", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--tree", required=True)
    p.add_argument("--report", type=Path, required=True)
    a = p.parse_args()
    before, incoming, merged = (entries(ref) for ref in (a.main, a.source, a.tree))
    added = set(merged) - set(before)
    removed = set(before) - set(merged)
    modified = {k for k in set(merged) & set(before) if merged[k] != before[k]}
    unexpected = sorted(k for k in added | modified | removed
                        if k != "docs/gotchas.md" and not k.startswith(ALLOWED))
    source_mismatch = sorted(k for k in added | modified
                             if merged[k] != incoming.get(k))
    groups = collections.defaultdict(set)
    missing = []
    for name in sorted(added):
        if not name.startswith("notes/") or not name.endswith("/publication.json"):
            continue
        topic, lang, platform, _ = name.rsplit("/", 3)
        groups[topic].add((lang, platform))
        slot = "/".join((topic, lang, platform))
        for suffix in ("content.json", "note.html", "review.md", "png/manifest.json"):
            if slot + "/" + suffix not in merged:
                missing.append(slot + "/" + suffix)
        if slot + "/png/card-01.png" not in merged:
            missing.append(slot + "/png/card-01.png")
    incomplete = sorted(k for k, v in groups.items() if v != SLOTS)
    audit_paths = sorted(k for k in added if k.startswith("scripts/audit/"))
    audit_findings = collections.Counter()
    call_ids = set()
    for name in audit_paths:
        try:
            path = Path(name)
            if path.is_symlink() or path.suffix != ".json" or not path.is_file():
                audit_findings["unexpected_file"] += 1
                continue
            raw = path.read_text(encoding="utf-8")
            doc = json.loads(raw)
            if not isinstance(doc, dict):
                audit_findings["non_object"] += 1
                continue
            for label, pattern in PATTERNS.items():
                if pattern.search(raw):
                    audit_findings[label] += 1
            audit_findings["sensitive_field"] += secret_fields(doc)
            parts = path.parts
            if len(parts) != 5 or doc.get("topic_id") != parts[2] or doc.get("fingerprint") != parts[3]:
                audit_findings["identity_mismatch"] += 1
            cid = doc.get("call_id")
            if not isinstance(cid, str) or not cid:
                audit_findings["missing_call_id"] += 1
            elif cid in call_ids:
                audit_findings["duplicate_call_id"] += 1
            else:
                call_ids.add(cid)
        except (OSError, UnicodeError, ValueError):
            audit_findings["unreadable_json"] += 1
    # Walk source-only reachable objects rather than trusting the current tree:
    # an edited/deleted audit blob can still become reachable through a merge.
    history = {}
    for line in git("rev-list", "--objects", "--filter=object:type=blob",
                    a.source, "^" + a.main, "--", "scripts/audit").splitlines():
        oid, sep, name = line.partition(b" ")
        if not sep:
            audit_findings["historical_missing_path"] += 1
            continue
        path = name.decode("utf-8")
        if not path.startswith("scripts/audit/") or not path.endswith(".json"):
            audit_findings["historical_unexpected_path"] += 1
        history[oid.decode("ascii")] = path
    current_blobs = {incoming[k][1] for k in audit_paths}
    historical_only = set(history) - current_blobs
    if not current_blobs <= set(history):
        audit_findings["historical_inventory_mismatch"] += len(current_blobs - set(history))
    for oid in sorted(historical_only):
        try:
            raw = git("cat-file", "blob", oid).decode("utf-8")
            for label, pattern in PATTERNS.items():
                if pattern.search(raw):
                    audit_findings["historical_" + label] += 1
            doc = json.loads(raw)
            if not isinstance(doc, dict):
                audit_findings["historical_non_object"] += 1
            else:
                audit_findings["historical_sensitive_field"] += secret_fields(doc)
        except (UnicodeError, ValueError, subprocess.CalledProcessError):
            audit_findings["historical_unreadable_json"] += 1
    report = {
        "main": a.main, "source": a.source, "merge_tree": a.tree,
        "added": len(added), "modified": len(modified), "removed": len(removed),
        "new_topic_groups": len(groups), "new_publications": sum(map(len, groups.values())),
        "new_pngs": sum(k.endswith(".png") and k.startswith("notes/") for k in added),
        "unexpected_paths": unexpected, "source_mismatch_paths": source_mismatch,
        "missing_paths": missing, "incomplete_groups": incomplete,
        "incoming_audit_files": len(audit_paths),
        "unique_source_only_audit_blobs": len(history),
        "historical_only_audit_blobs": len(historical_only),
        "audit_findings_counts_only": {k: n for k, n in audit_findings.items() if n},
        "limitations": ["pattern-based audit scan only, not a comprehensive repository-wide secret scan",
                        "path inventory only, not PNG decoding or mathematical validation",
                        "Pages size budget remains a separate deployment blocker"],
    }
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("unexpected_paths", "source_mismatch_paths", "missing_paths", "incomplete_groups")},
                     ensure_ascii=False))
    if (unexpected or source_mismatch or removed or missing or incomplete
            or len(groups) != 226 or sum(map(len, groups.values())) != 1356
            or report["new_pngs"] != 9114 or any(audit_findings.values())):
        raise SystemExit("Preflight found discrepancies; inspect the redacted report before integration.")
    print("Pinned merge inventory and reachable audit-history scan passed; NOT a deployment or release approval.")

if __name__ == "__main__":
    main()
