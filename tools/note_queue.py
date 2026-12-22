"""Make a reproducible per-topic review queue from a complete note_audit run."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

from catalog import ROOT, load, note_dir, variant_id


def worker(topic):
    return int(hashlib.sha256(topic.encode()).hexdigest(), 16) % 2


CONTENT = re.compile(r'<div class="content"[^>]*>(.*?)<footer\b[^>]*>', re.S)


def signals(text):
    """Compare visible teaching markup only. Ignore platform footers and CSS."""
    bodies = CONTENT.findall(text)
    maths = re.findall(r"<math.*?</math>", text, re.S)
    return bodies, [re.sub(r"<mtext.*?</mtext>", "", m, flags=re.S) for m in maths]


def collect(files):
    expected = set((ROOT / "notes").rglob("note.html"))
    topics = {r["id"]: r for r in load()}
    groups = defaultdict(dict)
    for file in files:
        for line in file.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            path = ROOT / item["path"]
            topic, lang, platform = path.parts[-4:-1]
            if path not in expected or path.parents[2] != note_dir(topics[topic]):
                raise ValueError(f"unexpected or repeated path {path}")
            expected.remove(path)
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != item["sha256"]:
                raise ValueError(f"stale audit {path}")
            groups[topic][lang, platform] = item["flags"], signals(raw.decode())
    if expected:
        raise ValueError(f"incomplete audit, missing {len(expected)} HTML files")
    return groups


def tasks(groups):
    for topic, group in sorted(groups.items()):
        reasons = defaultdict(list)
        for (lang, platform), (flags, (body, math)) in sorted(group.items()):
            slot = variant_id(platform, lang)
            for key, value in flags.items():
                if isinstance(value, dict):
                    value = list(map(int, value))
                reasons[key].append(slot + ("@" + ",".join(map(str, value)) if isinstance(value, list) else ""))
            if body != group[lang, "xiaohongshu"][1][0]:
                reasons["platform_text"].append(slot)
            if lang == "en" and math != group["zh-CN", platform][1][1]:
                reasons["mathml_pair"].append(slot)
        urgent = {"build_error", "layout", "feedback_order", "fragmented_lead", "placeholder"}
        review = {"platform_text", "mathml_pair", "plain_scripts", "missing_alt"}
        priority = 0 if urgent.intersection(reasons) else 1 if review.intersection(reasons) else 2
        yield dict(topic=topic, worker=worker(topic), priority=priority, issues=dict(reasons))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+")
    parser.add_argument("--worker", type=int, choices=(0, 1))
    args = parser.parse_args()
    queue = tasks(collect(args.reports))
    for item in sorted(queue, key=lambda t: (t["priority"], t["topic"])):
        if args.worker is None or args.worker == item["worker"]:
            print(json.dumps(item, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
