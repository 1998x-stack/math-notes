"""Manim subprocess adapter with immutable, content-addressed local outputs."""
from __future__ import annotations

import ast
import datetime
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import uuid
from fractions import Fraction
from pathlib import Path

from . import core, runtime


def tool_version(command: list[str]) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=25, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise core.Blocked("required tool unavailable: " + " ".join(command[:3])) from e
    core.require(result.returncode == 0 and (result.stdout or result.stderr).strip(),
                 "tool version probe failed: " + " ".join(command[:3]))
    return (result.stdout or result.stderr).strip().splitlines()[0][:160]


def scene_contract(folder: Path, scene_class: str) -> None:
    core.require(bool(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", scene_class)),
                 "explicit valid Scene class required")
    scene_file = core.inside(folder / "scene.py")
    core.require(scene_file.is_file(), "scene.py missing; no placeholder scenes are generated")
    try:
        tree = ast.parse(scene_file.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeError) as e:
        raise core.Blocked("scene.py is not parseable Python") from e
    classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]
    core.require(scene_class in classes, "requested Scene class not found in scene.py: " + scene_class)
    # Use the exact Skill audit; the local lightweight AST gate is not a proof.
    auditor = core.SKILL / "scripts/audit_scene.py"
    if auditor.is_file():
        findings = runpy.run_path(str(auditor))["audit_source"](scene_file.read_text(encoding="utf-8"))
        errors = [f for f in findings if f["level"] == "ERROR"]
        core.require(not errors, "Skill AST gate failed: " + str(errors)[:600])
        return findings
    return []


def media_probe(video: Path, profile: dict) -> dict:
    ffprobe = shutil.which("ffprobe")
    core.require(bool(ffprobe), "ffprobe required; cannot claim media pass")
    command = [ffprobe, "-v", "error", "-show_entries",
               "format=duration:stream=codec_type,width,height,avg_frame_rate", "-of", "json", str(video)]
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=90, check=False)
        core.require(p.returncode == 0, "ffprobe failed to parse rendered media")
        data = json.loads(p.stdout)
        streams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
        core.require(len(streams) == 1, "expected exactly one video stream")
        s = streams[0]
        core.require(s.get("width") == profile["width"] and s.get("height") == profile["height"],
                     "actual media dimensions differ from requested portrait profile")
        duration = float(data.get("format", {}).get("duration", "0"))
        core.require(0 < duration < 24 * 3600, "invalid nonpositive or unreasonably long duration")
        fps = float(Fraction(s.get("avg_frame_rate", "0/1")))
        core.require(abs(fps - profile["fps"]) < 0.1, "rendered FPS differs from profile")
        return {
            "width": s["width"], "height": s["height"],
            "duration_seconds": duration, "fps": fps,
            "audio_stream_count": sum(x.get("codec_type") == "audio" for x in data.get("streams", []))
        }
    except (OSError, subprocess.TimeoutExpired, ValueError, ZeroDivisionError, KeyError, TypeError) as e:
        raise core.Blocked("ffprobe could not verify output") from e



def render(topic: dict, language: str = "zh-CN", platform: str = "douyin",
           profile_name: str = "preview", scene_class: str = "Lesson",
           timeout: int = 1800) -> dict:
    core.require(profile_name in core.PROFILES, "unknown profile")
    core.require(type(timeout) is int and 60 <= timeout <= 14400, "timeout must be 60..14400")
    with core.edition_lock(topic, language, platform) as lock_fd:
        core.assert_current(topic)
        folder = core.check_edition(topic, language, platform)
        pub = core.read_json(folder / "publication.json")
        core.require(pub.get("status") != "published",
                     "published edition protected; stage an explicit revision instead")
        findings = scene_contract(folder, scene_class)
        sources = core.materials(folder)
        profile = core.PROFILES[profile_name]
        manim_version = tool_version([sys.executable, "-m", "manim", "--version"])
        environment = runtime.signature()
        identity = {
            "schema_version": 2, "materials": sources, "skill_sha256": core.skill_hash(),
            "runner_sha256": core.runner_hash(), "environment": environment,
            "edition": [topic["id"], language, platform, profile_name],
            "scene_class": scene_class, "profile": profile, "manim_version": manim_version,
            "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        }
        build_id = core.digest(identity)
        base = core.cache_base(topic, language, platform, profile_name)
        for p in core.PROFILES:
            existing_base = core.cache_base(topic, language, platform, p)
            core.require(not any(existing_base.glob(".incomplete-*")),
                         "unfinished render found; run explicit recover first")
        dest = core.inside(base / build_id, core.STATE)
        if dest.exists():
            receipt = dest / "receipt.json"
            core.require(receipt.is_file(), "existing build without receipt; never overwrite")
            audit = core.receipt_status(receipt, current=sources, edition=(topic["id"], language, platform, profile_name))
            core.require(audit.get("status") == "reusable", "existing build is stale/corrupt: " + str(audit))
            record = core.read_json(receipt)
            core.require(record.get("identity") == identity, "cached build identity differs")
            # A forged receipt/hash cannot substitute for a real media probe on reuse.
            real_probe = media_probe(dest / "video.mp4", profile)
            core.require(real_probe == record.get("ffprobe"),
                         "cached video probe differs from sealed receipt")
            core.assert_current(topic)
            core.require(core.materials(folder) == sources and core.skill_hash() == identity["skill_sha256"]
                         and core.runner_hash() == identity["runner_sha256"], "inputs changed during cache verification")
            return {"state": "reused", "build_id": build_id, "receipt": str(receipt.relative_to(core.ROOT))}
        base.mkdir(parents=True, exist_ok=True)
        temp = core.inside(Path(tempfile.mkdtemp(prefix=".incomplete-", dir=base)), core.STATE)
        try:
            media_dir = temp / "manim"
            # Render an isolated copy, not a moving checkout. This is not a security
            # sandbox: only trusted authored scenes are allowed.
            author = temp / "source"
            author.mkdir()
            for name, expected in sources.items():
                target = core.inside(author / name, temp)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(core.inside(folder / name), target)
                core.require(core.sha(target) == expected, "source changed during snapshot")
            config = temp / "render.cfg"
            config.write_text(runtime.CONFIG, encoding="utf-8")
            env = runtime.child_env(temp)
            command = [
                sys.executable, "-m", "manim", "render",
                "-r", f"{profile['width']},{profile['height']}", "--fps", str(profile["fps"]),
                "--media_dir", str(media_dir), "--config_file", str(config),
                "--renderer", "cairo", "--format", "mp4", "--disable_caching", "--seed", "42",
                "--output_file", "lesson",
                str(author / "scene.py"), scene_class,
            ]
            log = temp / "render.log"
            with log.open("wb") as out:
                try:
                    run = runtime.run_process(command, cwd=author, env=env, stdout=out, timeout=timeout, lock_fd=lock_fd)
                except (OSError, subprocess.TimeoutExpired) as e:
                    raise core.Blocked("Manim unavailable, crashed or exceeded timeout") from e
            core.require(run.returncode == 0, "Manim returned nonzero; inspect failure render.log")
            movies = [p for p in media_dir.rglob("lesson.mp4") if p.is_file()]
            core.require(len(movies) == 1, "expected exactly one Manim output lesson.mp4")
            movie = core.inside(movies[0], temp)
            core.require(movie.stat().st_size > 0, "empty video output")
            probe = media_probe(movie, profile)
            runtime.decode_video(movie, timeout=min(timeout, 600))
            checkpoints = runtime.checkpoints(temp / "scene_checkpoints.jsonl")
            core.require(core.materials(folder) == sources
                         and all(core.sha(author / name) == expected for name, expected in sources.items()),
                         "author input mutated while rendering; output rejected")
            core.require(core.skill_hash() == identity["skill_sha256"]
                         and core.runner_hash() == identity["runner_sha256"]
                         and runtime.signature() == environment,
                         "runtime or Skill changed while rendering; output rejected")
            core.assert_current(topic)
            core.require(core.check_edition(topic, language, platform) == folder
                         and core.read_json(folder / "publication.json")["status"] != "published",
                         "edition changed during render")
            media = temp / "video.mp4"
            shutil.move(str(movie), str(media))
            shutil.rmtree(media_dir)
            shutil.rmtree(author)
            shutil.rmtree(temp / "home")
            core.fsync_file(media)
            core.fsync_file(log)
            if (temp / "scene_checkpoints.jsonl").is_file():
                core.fsync_file(temp / "scene_checkpoints.jsonl")
            recorded = {
                "schema_version": 1, "topic_id": topic["id"],
                "language": language, "platform": platform,
                "build_id": build_id, "identity": identity,
                "materials": sources, "profile": profile_name,
                "video_sha256": core.sha(media), "log_sha256": core.sha(log),
                "ffprobe": probe, "ffprobe_version": tool_version(["ffprobe", "-version"]),
                "ast_findings": findings, "checkpoints": checkpoints,
                "complete_decode": "pass",
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "gates": {"syntax": "pass", "render": "pass", "media": "pass",
                          "math": "not_run", "visual": "not_run",
                          "audio": "not_run", "rights": "not_run"},
                "publication": "not_published",
            }
            core.write_json(temp / "receipt.json", recorded)
            core.require(not dest.exists(), "build appeared concurrently; refusing replacement")
            os.rename(temp, dest)
            core.fsync_dir(dest.parent)
            return {"state": "rendered", "build_id": build_id,
                    "receipt": str((dest / "receipt.json").relative_to(core.ROOT)),
                    "video": str((dest / "video.mp4").relative_to(core.ROOT)),
                    "ffprobe": probe}
        except BaseException as e:
            # Preserve diagnostic logs, but never declare completion on failure.
            if temp.exists() and not (temp / "receipt.json").is_file():
                failure_dir = core.inside(
                    core.STATE / "failures" / topic["id"] / uuid.uuid4().hex, core.STATE)
                failure_dir.parent.mkdir(parents=True, exist_ok=True)
                core.write_json(temp / "failure.json", {
                    "topic_id": topic["id"], "profile": profile_name,
                    "error_type": type(e).__name__, "error": str(e)[:500],
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                })
                os.rename(temp, failure_dir)
                core.fsync_dir(failure_dir.parent)
            raise
