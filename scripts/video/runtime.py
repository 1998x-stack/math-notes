"""Controlled execution and conservative environment identity for local trusted scenes.

Not a sandbox: use a separate container without credentials for untrusted code.
"""
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import shutil
import signal
import subprocess
import sys
from pathlib import Path

from . import core

CONFIG = "[CLI]\nframe_width = 9\nframe_height = 16\nbackground_color = #1a1a2e\n"


def _tool(name, args):
    path = shutil.which(name)
    if not path:
        return {"status": "missing"}
    result = subprocess.run([path, *args], capture_output=True, timeout=30, check=False)
    core.require(result.returncode == 0, "environment probe failed: " + name)
    return {"path": str(Path(path).resolve()), "binary_sha256": core.sha(Path(path).resolve()),
            "output_sha256": hashlib.sha256(result.stdout + result.stderr).hexdigest()}


def signature():
    # Version inventory is conservative, not proof that arbitrary installed code
    # or external assets are reproducible. Authors must keep dependencies local.
    packages = sorted((d.metadata.get("Name", ""), d.version) for d in importlib.metadata.distributions())
    fonts = []
    if shutil.which("fc-list"):
        result = subprocess.run(["fc-list", "--format", "%{file}\n"], capture_output=True,
                                text=True, check=True, timeout=30)
        for name in sorted(set(result.stdout.splitlines())):
            p = Path(name)
            if p.is_file():
                s = p.stat()
                fonts.append((str(p), s.st_size, s.st_mtime_ns))
    return {"system": platform.platform(), "machine": platform.machine(),
            "python": sys.version, "packages_sha256": core.digest(packages),
            "fonts_inventory_sha256": core.digest(fonts),
            "tools": {name: _tool(name, args) for name, args in (
                ("ffmpeg", ["-version"]), ("ffprobe", ["-version"]),
                ("latex", ["--version"]), ("dvisvgm", ["--version"]))},
            "config_sha256": core.digest(CONFIG), "seed": 42, "renderer": "cairo"}


def child_env(temp):
    home = temp / "home"
    home.mkdir()
    env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "SYSTEMROOT", "LD_LIBRARY_PATH",
                                     "DYLD_LIBRARY_PATH") if k in os.environ}
    env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / "config"),
               XDG_CACHE_HOME=str(home / "cache"), PYTHONNOUSERSITE="1",
               PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
               MANIM_PROBE_REPORT=str(temp / "scene_checkpoints.jsonl"),
               PYTHONPATH=str(core.SKILL / "scripts"))
    return env


def run_process(command, *, cwd, env, stdout, timeout, lock_fd=None):
    # Start an independent process group so timeout/interrupt cannot leave LaTeX
    # or encoder children writing into an abandoned build.
    process = subprocess.Popen(command, cwd=cwd, env=env, stdout=stdout,
                               stderr=subprocess.STDOUT, start_new_session=True,
                               pass_fds=() if lock_fd is None else (lock_fd,))
    try:
        return subprocess.CompletedProcess(command, process.wait(timeout=timeout))
    except BaseException:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        raise


def decode_video(path, timeout=600):
    exe = shutil.which("ffmpeg")
    core.require(bool(exe), "ffmpeg required for complete decode")
    with open(os.devnull, "wb") as sink:
        result = run_process([exe, "-nostdin", "-v", "error", "-xerror", "-i", str(path),
                              "-map", "0:v:0", "-map", "0:a?", "-f", "null", "-"],
                             cwd=path.parent, env=None, stdout=sink, timeout=timeout)
    core.require(result.returncode == 0, "video/audio decode failed")


def checkpoints(path):
    if not path.exists():
        return {"status": "not_run", "count": 0}
    core.require(path.is_file() and path.stat().st_size <= 32 * 1024 * 1024,
                 "invalid or excessive checkpoint evidence")
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        core.require(isinstance(row, dict) and row.get("status") == "pass"
                     and row.get("findings") == [] and isinstance(row.get("checkpoint"), str)
                     and bool(row["checkpoint"]) and isinstance(row.get("samples"), dict)
                     and bool(row["samples"]), "failed or malformed runtime checkpoint")
        for name, sample in row["samples"].items():
            bbox = sample.get("bbox") if isinstance(sample, dict) else None
            core.require(isinstance(bbox, list) and len(bbox) == 4
                         and all(type(x) in (int, float) and math.isfinite(x) for x in bbox)
                         and bbox[0] <= bbox[2] and bbox[1] <= bbox[3],
                         "malformed checkpoint bounds")
        rows.append(row)
    core.require(bool(rows), "empty runtime checkpoint log")
    labels = [row["checkpoint"] for row in rows]
    core.require(len(set(labels)) == len(labels), "duplicate checkpoint labels")
    return {"status": "pass", "count": len(rows), "labels": labels, "sha256": core.sha(path)}
