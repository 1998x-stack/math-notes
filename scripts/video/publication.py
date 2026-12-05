"""Fail-closed local publication verification. Never upgrades publication status."""
from pathlib import Path
import re
import ast
from . import core

GATES = ("math", "render", "visual", "media")


def relative_file(folder, name):
    core.require(isinstance(name, str) and name and "\\" not in name
                 and not Path(name).is_absolute() and all(p not in ("", ".", "..") for p in name.split("/")),
                 "unsafe publication path")
    path = core.inside(folder / name, folder)
    core.require(path.is_file() and path.stat().st_size > 0, "missing publication evidence or artifact: " + name)
    return path


def validate(folder, pub):
    core.require(isinstance(pub.get("checks"), dict) and set(pub["checks"]) == set(GATES)
                 and all(x in ("pass", "fail", "not_run", "blocked") for x in pub["checks"].values()),
                 "invalid publication gate states")
    core.require(isinstance(pub.get("scenes"), list) and isinstance(pub.get("artifacts"), list)
                 and isinstance(pub.get("evidence"), dict) and isinstance(pub.get("rights"), dict),
                 "invalid publication evidence structure")
    inputs = {}
    for scene in pub["scenes"]:
        core.require(isinstance(scene, dict) and isinstance(scene.get("class"), str)
                     and bool(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", scene["class"])),
                     "invalid publication Scene reference")
        name = scene.get("source")
        path = relative_file(folder, name)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        core.require(any(isinstance(n, ast.ClassDef) and n.name == scene["class"] for n in tree.body),
                     "publication Scene class not found")
        inputs[name] = core.sha(path)
    finals = []
    names = set()
    for asset in pub["artifacts"]:
        core.require(isinstance(asset, dict) and asset.get("role") in
                     ("preview", "raw", "final", "poster", "subtitle"), "invalid artifact reference")
        name = asset.get("path")
        path = relative_file(folder, name)
        core.require(name not in names and core.sha(path) == asset.get("sha256"),
                     "duplicate or changed publication artifact")
        names.add(name)
        if asset["role"] == "final":
            finals.append(name)
            inputs[name] = asset["sha256"]
    if pub.get("status") == "published":
        core.require(len(finals) == 1 and finals[0].endswith(".mp4") and bool(pub["scenes"])
                     and all(pub["checks"][g] == "pass" for g in GATES),
                     "published requires exactly one final video, Scene and all gates")
        core.require(pub["rights"].get("status") in ("owner", "licensed", "public-domain")
                     and isinstance(pub["rights"].get("source"), str)
                     and pub["rights"]["source"].strip(), "published requires known rights")
        from datetime import datetime
        try:
            when = datetime.fromisoformat(pub.get("published_at") or "")
            core.require(when.tzinfo is not None, "publication date must include timezone")
        except (ValueError, TypeError) as exc:
            raise core.Blocked("invalid publication date") from exc
        relative_file(folder, pub.get("review_evidence"))
        inputs.update(core.materials(folder))
    for gate in GATES:
        if pub["checks"][gate] != "pass":
            continue
        record = pub["evidence"].get(gate)
        core.require(isinstance(record, dict) and isinstance(record.get("inputs"), dict)
                     and bool(record["inputs"]) and isinstance(record.get("method"), str)
                     and record["method"].strip(), "missing gate evidence: " + gate)
        evidence = relative_file(folder, record.get("path"))
        core.require(core.sha(evidence) == record.get("sha256"), "changed gate evidence: " + gate)
        core.require(all(record["inputs"].get(k) == h for k, h in inputs.items()),
                     "gate evidence does not bind current inputs: " + gate)
        for name, expected in record["inputs"].items():
            core.require(core.sha(relative_file(folder, name)) == expected,
                         "stale evidence input: " + name)
