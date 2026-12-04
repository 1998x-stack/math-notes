"""Standalone video commands: does not load or mutate the Notes queue."""
from __future__ import annotations
import argparse
import json
import sys
import signal
import subprocess
from . import core


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    plan = sub.add_parser("plan", help="read-only inventory, one topic or bounded catalog scan")
    plan.add_argument("--topic")
    plan.add_argument("--limit", type=int, default=25)
    sub.add_parser("status", help="summarize existing video editions").add_argument("--topic", required=True)
    sub.add_parser("verify", help="verify existing immutable build receipts").add_argument("--topic", required=True)
    recovery = sub.add_parser("recover", help="explicitly archive interrupted builds or promote sealed ones")
    recovery.add_argument("topic")
    create = sub.add_parser("scaffold", help="create one safe draft, never regenerate old work")
    create.add_argument("topic")
    run = sub.add_parser("render", help="render one explicitly authored Scene, never auto-publish")
    run.add_argument("topic")
    run.add_argument("--profile", choices=tuple(core.PROFILES), default="preview")
    run.add_argument("--scene-class", required=True)
    run.add_argument("--timeout", type=int, default=1800)
    for sp in (plan, sub.choices["status"], sub.choices["verify"], create, run, recovery):
        sp.add_argument("--language", choices=core.LANGUAGES, default="zh-CN")
        sp.add_argument("--platform", choices=core.PLATFORMS, default="douyin")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.cmd == "plan":
            core.require(args.limit > 0 and args.limit <= 10000, "limit must be 1..10000")
            if args.topic:
                topics = [core.find_topic(args.topic)]
            else:
                topics = core.catalog_module().load()[:args.limit]
            value = [core.status(t, args.language, args.platform) for t in topics]
        else:
            topic = core.find_topic(args.topic)
            if args.cmd == "scaffold":
                value = core.scaffold(topic, args.language, args.platform)
            elif args.cmd == "status":
                value = core.status(topic, args.language, args.platform)
            elif args.cmd == "verify":
                value = core.verify(topic, args.language, args.platform)
            elif args.cmd == "recover":
                from .recovery import recover
                value = recover(topic, args.language, args.platform)
                print(json.dumps(value, ensure_ascii=False, indent=2))
                return 2 if value["blocked"] else 0
            elif args.cmd == "render":
                from .render import render
                value = render(topic, args.language, args.platform, args.profile,
                               args.scene_class, args.timeout)
            else:
                raise AssertionError(args.cmd)
        print(json.dumps(value, ensure_ascii=False, indent=2))
        return 0
    except KeyboardInterrupt:
        print(json.dumps({"status": "interrupted", "reason": "interrupted; retained recoverable evidence"}), file=sys.stderr)
        return 130
    except (core.Blocked, ValueError, OSError, subprocess.SubprocessError) as e:
        print(json.dumps({"status": "blocked", "reason": str(e)[:700]}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    def stop(_signum, _frame):
        raise KeyboardInterrupt("SIGTERM")
    signal.signal(signal.SIGTERM, stop)
    sys.exit(main())
