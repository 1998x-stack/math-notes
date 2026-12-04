"""Explicit recovery of abandoned build directories; never rerenders or deletes evidence."""
import os
import re
import uuid
from . import core


def recover(topic, language="zh-CN", platform="douyin"):
    with core.edition_lock(topic, language, platform):
        core.check_edition(topic, language, platform)
        result = {"promoted": [], "archived": [], "blocked": []}
        for profile in core.PROFILES:
            base = core.cache_base(topic, language, platform, profile)
            if not base.exists():
                continue
            for source in sorted(base.glob(".incomplete-*")):
                core.inside(source, core.STATE)
                receipt = source / "receipt.json"
                if receipt.is_file():
                    try:
                        record = core.read_json(receipt)
                        build = record.get("build_id", "")
                        core.require(bool(re.fullmatch(r"[0-9a-f]{64}", build)), "invalid staged build ID")
                        verified = core.receipt_status(receipt, staged_id=build,
                                     edition=(topic["id"], language, platform, profile))
                        core.require(verified["status"] == "reusable", "staged receipt failed integrity")
                        target = core.inside(base / build, core.STATE)
                        core.require(not target.exists(), "destination already exists; retain both")
                        os.rename(source, target)
                        core.fsync_dir(base)
                        result["promoted"].append(build)
                    except (core.Blocked, OSError, ValueError, TypeError, AttributeError) as e:
                        result["blocked"].append({"path": source.name, "reason": str(e)[:300]})
                else:
                    target = core.inside(core.STATE / "failures" / topic["id"] / ("interrupted-" + uuid.uuid4().hex), core.STATE)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    os.rename(source, target)
                    core.fsync_dir(base)
                    core.fsync_dir(target.parent)
                    result["archived"].append(str(target.relative_to(core.ROOT)))
        return result
