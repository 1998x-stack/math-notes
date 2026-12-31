"""Resolve a historical editorial hash triple before adding a new asset binding."""

from __future__ import annotations

import re
from pathlib import Path

from .journal import digest, require
from .transaction import git

FILES = {
    "Content": "content.json",
    "HTML": "note.html",
    "PNG manifest": "png/manifest.json",
}
MARKER = "## Snowball asset binding"


def recorded(text: str) -> dict[str, str]:
    """Read the last complete snapshot, or no snapshot. Ambiguous evidence is an error."""
    block = text.rsplit(MARKER, 1)[-1]
    entries = re.findall(r"^- (Content|HTML|PNG manifest) SHA-256: (.*)$", block, re.M)
    if not entries and MARKER not in text:
        return {}
    require(
        len(entries) == 3
        and set(dict(entries)) == set(FILES)
        and all(re.fullmatch("[a-f0-9]{64}", v) for _, v in entries),
        "incomplete asset binding",
    )
    return dict(entries)


def assets(folder: Path) -> dict[str, str]:
    return {k: digest((folder / file).read_bytes()) for k, file in FILES.items()}


def lineage(root: Path, rel: str, stage: Path, base: str) -> dict:
    """Require all three old hashes at the same Git revision. No approximate matches."""
    history = {}
    for review in sorted(stage.glob("*/*/review.md")):
        old = recorded(review.read_text())
        if not old or old == assets(review.parent):
            continue
        slot = review.parent.relative_to(stage).as_posix()
        folder = f"{rel}/{slot}"
        commits = git(
            root,
            "log",
            "--format=%H",
            "-S",
            old["PNG manifest"],
            base,
            "--",
            folder + "/review.md",
        ).splitlines()
        for sha in commits:
            blob = git(root, "show", sha + ":" + folder + "/review.md", raw=True)
            if old["PNG manifest"].encode() not in blob:
                continue
            at_commit = {
                k: digest(git(root, "show", sha + ":" + folder + "/" + file, raw=True))
                for k, file in FILES.items()
            }
            if old == at_commit:
                history[slot] = dict(historical_commit=sha, previous=old)
                break
        require(slot in history, f"unresolved historical hashes for {slot}")
    return history


def bind(stage: Path, history: dict, op: str) -> list[str]:
    """Append after deterministic verification. Never rewrite a historical statement."""
    changed = []
    for review in sorted(stage.glob("*/*/review.md")):
        old = recorded(review.read_text())
        current = assets(review.parent)
        slot = review.parent.relative_to(stage).as_posix()
        if not old or old == current:
            continue
        previous = history[slot]
        require(old == previous["previous"], "stale hash evidence")
        with review.open("a") as f:
            f.write(f"\n\n{MARKER} · {op}\n\n")
            f.write(
                f"The preceding asset hashes identify historical revision `{previous['historical_commit']}`. "
                "The following digests identify this edition for the current review. "
                "Publication and human approval are unchanged.\n\n"
            )
            for key, value in current.items():
                f.write(f"- {key} SHA-256: {value}\n")
        require(
            recorded(review.read_text()) == assets(review.parent),
            "asset binding mismatch",
        )
        changed.append(slot + "/review.md")
    return changed
