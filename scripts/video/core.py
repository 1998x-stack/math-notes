"""Isolated video-edition sources and content-addressed build receipts.

No import of the Notes runner: its six-edition job fingerprints and SQLite queue
must remain unchanged when a new video Skill or pipeline is introduced.
"""
from __future__ import annotations

import contextlib
import fcntl
import hashlib
import stat
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "scripts" / "state" / "video-v1"
SKILL = ROOT / ".pi" / "skills" / "manim-video-production"
LANGUAGES = ("zh-CN", "en")
PLATFORMS = ("douyin", "xiaohongshu", "wechat")
PROFILES = {
    "preview": {"width": 270, "height": 480, "fps": 15},
    "final": {"width": 1080, "height": 1920, "fps": 30},
}
REQUIRED = ("input.json", "math-spec.json", "storyboard.md", "publication.json")
EXCLUDED = {"evidence", "preview", "render", "final", "builds", "__pycache__"}
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{1,100}$")


class Blocked(RuntimeError):
    """Existing assets or unverified state must not be overwritten."""


def require(ok: bool, message: str) -> None:
    if not ok:
        raise Blocked(message)


def canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    """Atomic, fsync-backed metadata write, never a media overwrite."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
        fsync_dir(path.parent)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def fsync_file(path: Path) -> None:
    with path.open("rb") as f:
        os.fsync(f.fileno())


@contextlib.contextmanager
def edition_lock(topic: dict, language: str, platform: str):
    require(bool(ID.fullmatch(topic["id"])), "invalid topic")
    require(language in LANGUAGES and platform in PLATFORMS, "invalid edition")
    folder = inside(STATE / "locks", STATE)
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{topic['id']}-{language}-{platform}.lock"
    with inside(folder / name, STATE).open("a") as f:
        try:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as e:
            raise Blocked("another process owns this video edition") from e
        try:
            yield f.fileno()
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def inside(path: Path, boundary: Path = None) -> Path:
    """Reject traversal or symlinked ancestors, including final artifact files."""
    boundary = boundary or ROOT
    path = Path(path).absolute()
    boundary = Path(boundary).absolute()
    require(".." not in path.parts and ".." not in boundary.parts, "path traversal")
    # A symlink above the boundary (e.g. scripts/state) must not escape the
    # repository merely because STATE itself is not a symlink.
    for ancestor in (boundary, *boundary.parents):
        require(not ancestor.is_symlink(), "symlink in boundary ancestry: " + str(ancestor))
    try:
        path.relative_to(boundary)
    except ValueError as e:
        raise Blocked("path escapes allowed root") from e
    p = path
    while True:
        if p.is_symlink():
            raise Blocked("symlink in managed path: " + str(p))
        if p == boundary:
            break
        p = p.parent
    return path


def catalog_module():
    # This is the same canonical catalog consumed by Notes, not a copied index.
    sys.path.insert(0, str(ROOT / "tools"))
    import catalog
    return catalog


def find_topic(topic_id: str):
    require(bool(ID.fullmatch(topic_id)), "invalid topic ID")
    topics = catalog_module().load()
    row = next((r for r in topics if r["id"] == topic_id), None)
    require(row is not None, "unknown topic ID: " + topic_id)
    return row


def assert_current(topic):
    require(digest(find_topic(topic["id"])) == digest(topic), "authoritative Topic changed; replan explicitly")


def video_dir(topic: dict, language: str = "zh-CN", platform: str = "douyin") -> Path:
    require(bool(ID.fullmatch(topic["id"])), "invalid topic ID")
    require(language in LANGUAGES and platform in PLATFORMS, "invalid video edition")
    rel = catalog_module().group(topic)
    return inside(ROOT / "videos" / rel / topic["id"] / language / platform)


def snapshot(topic: dict) -> dict:
    return {
        "schema_version": 1,
        "topic_id": topic["id"],
        "topic_sha256": digest(topic),
        "topic": {
            k: topic.get(k) for k in (
                "id", "title", "stage", "kind", "grade", "term", "unit",
                "domain", "description", "formulas", "prerequisite_ids",
                "source", "math_review_status", "classification_status"
            )
        },
        "authority": "data/topics/**/*.jsonl",
        "note_policy": "existing Math Notes remain untouched",
    }


def scaffold(topic: dict, language: str = "zh-CN", platform: str = "douyin") -> dict:
    """Create a new draft atomically under the same lock as rendering."""
    with edition_lock(topic, language, platform):
        assert_current(topic)
        return _scaffold(topic, language, platform)


def _scaffold(topic, language, platform):
    folder = video_dir(topic, language, platform)
    expected = snapshot(topic)
    if folder.exists():
        require(folder.is_dir(), "video path is not a directory")
        check_edition(topic, language, platform)
        return {"state": "reused", "path": str(folder.relative_to(ROOT))}
    require(not any(cache_base(topic, language, platform, p).exists() for p in PROFILES),
            "orphaned video cache; recover source explicitly, do not regenerate")
    folder.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=".video-draft-", dir=folder.parent))
    try:
        write_json(temp / "input.json", expected)
        write_json(temp / "math-spec.json", {
            "schema_version": 1, "topic_id": topic["id"], "review_status": "not_run",
            "claims": [], "assumptions": [], "domain": [],
            "counterexamples": [], "independent_tests": [],
            "note": "Fill with real proof and limitations; a template is not evidence.",
        })
        (temp / "storyboard.md").write_text(
            "# Storyboard (DRAFT — not reviewed)\n\n"
            "For every shot record shot_id, claim_id, learning_fact, objects, "
            "create/update/replace/remove lifecycle, text, duration, transition "
            "and preview checkpoint. Explicitly handle edge cases.\n",
            encoding="utf-8",
        )
        write_json(temp / "publication.json", {
            "schema_version": 1, "topic_id": topic["id"],
            "language": language, "platform": platform, "status": "draft",
            "scenes": [], "artifacts": [],
            "checks": {k: "not_run" for k in ("math", "render", "visual", "media")},
            "evidence": {}, "review_evidence": None, "published_at": None,
            "rights": {"status": "unknown", "source": None},
        })
        for name in ("evidence", "preview", "render", "final"):
            (temp / name).mkdir()
            (temp / name / ".gitkeep").write_text("", encoding="utf-8")
        require(not folder.exists(), "video edition appeared during scaffold; refusing overwrite")
        os.rename(temp, folder)
        fsync_dir(folder.parent)
    finally:
        if temp.exists():
            shutil.rmtree(temp)
    return {"state": "created", "path": str(folder.relative_to(ROOT))}


def check_edition(topic: dict, language: str, platform: str) -> Path:
    folder = video_dir(topic, language, platform)
    require(folder.is_dir(), "edition missing; run scaffold first")
    for name in REQUIRED:
        path = inside(folder / name)
        require(path.is_file(), "incomplete video edition: " + name)
    require(read_json(folder / "input.json") == snapshot(topic),
            "catalog/input snapshot changed; explicit source revision required")
    pub = read_json(folder / "publication.json")
    require(isinstance(pub, dict) and pub.get("schema_version") == 1
            and pub.get("status") in ("draft", "reviewing", "published"),
            "invalid publication schema/status")
    require(
        pub.get("topic_id") == topic["id"]
        and pub.get("language") == language and pub.get("platform") == platform,
        "publication identity mismatch"
    )
    from .publication import validate
    validate(folder, pub)
    return folder


def materials(folder: Path) -> dict:
    """Hash all author-owned sources; never treat output/review metadata as input."""
    out = {}
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder)
        if rel.parts[0] in EXCLUDED or "__pycache__" in rel.parts:
            continue
        if rel.as_posix() in ("publication.json", "review.md") or p.name == ".gitkeep" or p.suffix == ".pyc":
            continue
        inside(p)
        if p.is_file():
            require(stat.S_ISREG(p.stat().st_mode), "nonregular source file")
            out[rel.as_posix()] = sha(p)
        else:
            require(p.is_dir(), "nonregular source path")
    for required in ("input.json", "math-spec.json", "storyboard.md", "scene.py"):
        require(required in out, "missing video build source: " + required)
    return out


def skill_hash() -> str:
    require((SKILL / "SKILL.md").is_file(), "missing Manim skill")
    values = {}
    for p in sorted(SKILL.rglob("*")):
        if "__pycache__" in p.parts or p.suffix == ".pyc":
            continue
        inside(p)
        if p.is_file():
            values[str(p.relative_to(SKILL))] = sha(p)
    return digest(values)


def runner_hash() -> str:
    return digest({p.name: sha(p) for p in sorted(Path(__file__).parent.glob("*.py"))})


def receipt_status(receipt_path: Path, *, current=None, edition=None, staged_id=None) -> dict:
    """Never trust a cached 'done' flag without checking exact bytes."""
    try:
        inside(receipt_path, STATE)
        record = read_json(receipt_path)
        require(isinstance(record, dict), "invalid receipt object")
        if edition is not None:
            topic_id, language, platform, profile = edition
            require((record.get("topic_id"), record.get("language"), record.get("platform"),
                     record.get("profile")) == edition, "receipt belongs to another edition/profile")
        video = inside(receipt_path.parent / "video.mp4", STATE)
        expected_id = staged_id or receipt_path.parent.name
        require(bool(re.fullmatch(r"[0-9a-f]{64}", expected_id)), "invalid build directory ID")
        require(record.get("schema_version") == 1 and record.get("build_id") == expected_id,
                "invalid build receipt")
        require(video.is_file() and sha(video) == record.get("video_sha256"),
                "missing or mutated cached video")
        identity = record.get("identity", {})
        require(identity.get("materials") == record.get("materials")
                and digest(identity) == record["build_id"], "receipt identity does not match sources")
        prof = record.get("profile")
        require(prof in PROFILES and identity.get("profile") == PROFILES[prof],
                "receipt profile mismatch")
        evidence = record.get("ffprobe", {})
        require(evidence.get("width") == PROFILES[prof]["width"]
                and evidence.get("height") == PROFILES[prof]["height"]
                and evidence.get("duration_seconds", 0) > 0, "invalid media probe evidence")
        log = inside(receipt_path.parent / "render.log", STATE)
        require(log.is_file() and sha(log) == record.get("log_sha256"),
                "missing or mutated render log")
        if identity.get("schema_version") == 2:
            require(record.get("complete_decode") == "pass", "missing full decode evidence")
            checkpoint = record.get("checkpoints", {})
            require(checkpoint.get("status") in ("pass", "not_run"), "invalid checkpoint status")
            if checkpoint.get("status") == "pass":
                log_path = inside(receipt_path.parent / "scene_checkpoints.jsonl", STATE)
                require(log_path.is_file() and sha(log_path) == checkpoint.get("sha256"),
                        "missing or mutated runtime checkpoint evidence")
        if record.get("gates", {}).get("media") != "pass":
            return {"status": "blocked", "build_id": record["build_id"], "reason": "media gate not passed"}
        if current is not None and (record.get("materials") != current
                or identity.get("skill_sha256") != skill_hash()
                or identity.get("runner_sha256") != runner_hash()):
            return {"status": "stale", "build_id": record["build_id"]}
        return {"status": "reusable", "build_id": record["build_id"],
                "profile": record["profile"], "video": str(video.relative_to(ROOT)),
                "runtime_verified": False}
    except (OSError, ValueError, KeyError, TypeError, AttributeError, Blocked) as e:
        return {"status": "blocked", "reason": str(e)[:400], "build_id": receipt_path.parent.name}


def cache_base(topic: dict, language: str, platform: str, profile: str) -> Path:
    require(profile in PROFILES, "invalid render profile")
    require(bool(ID.fullmatch(topic["id"])), "invalid topic")
    require(language in LANGUAGES and platform in PLATFORMS, "invalid video edition")
    return inside(STATE / "cache" / topic["id"] / language / platform / profile, STATE)


def status(topic: dict, language: str = "zh-CN", platform: str = "douyin") -> dict:
    try:
        folder = video_dir(topic, language, platform)
        if not folder.exists():
            # An orphaned cache is not a new empty task.
            orphan = any(cache_base(topic, language, platform, p).exists() for p in PROFILES)
            return {"topic_id": topic["id"], "edition": f"{language}/{platform}",
                    "status": "blocked" if orphan else "missing",
                    **({"reason": "orphaned cache; recover source explicitly"} if orphan else {})}
        folder = check_edition(topic, language, platform)
        pub = read_json(folder / "publication.json")
        src = materials(folder) if (folder / "scene.py").is_file() else None
        builds = []
        for profile in PROFILES:
            base = cache_base(topic, language, platform, profile)
            if base.exists():
                for child in sorted(base.iterdir()):
                    inside(child, STATE)
                    if child.name.startswith(".incomplete-"):
                        builds.append({"status": "interrupted_or_active", "build_id": child.name})
                        continue
                    if not child.is_dir() or not re.fullmatch(r"[0-9a-f]{64}", child.name):
                        builds.append({"status": "blocked", "reason": "unknown cache entry", "build_id": child.name})
                        continue
                    builds.append(receipt_status(child / "receipt.json",
                        current=src if src is not None else {},
                        edition=(topic["id"], language, platform, profile)))
        return {"topic_id": topic["id"], "edition": f"{language}/{platform}",
                "status": pub["status"], "has_scene": src is not None, "builds": builds}
    except (Blocked, OSError, ValueError, KeyError, TypeError) as e:
        return {"topic_id": topic["id"], "edition": f"{language}/{platform}",
                "status": "blocked", "reason": str(e)[:400]}


def verify(topic: dict, language: str = "zh-CN", platform: str = "douyin") -> dict:
    result = status(topic, language, platform)
    require(result["status"] not in ("missing", "blocked"), "video edition missing or blocked")
    require(all(x["status"] not in ("blocked", "interrupted_or_active") for x in result["builds"]),
            "cached video integrity failure or incomplete build")
    if result["status"] == "published":
        # Static inventory cannot certify actual decodability of final media.
        from .render import media_probe
        from .runtime import decode_video
        folder = check_edition(topic, language, platform)
        pub = read_json(folder / "publication.json")
        final = next(a for a in pub["artifacts"] if a["role"] == "final")
        path = inside(folder / final["path"], folder)
        result["final_media"] = media_probe(path, PROFILES["final"])
        decode_video(path)
        require(sha(path) == final["sha256"], "final media changed during verify")
    return result
