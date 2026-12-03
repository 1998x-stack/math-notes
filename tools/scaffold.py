#!/usr/bin/env python3
"""Create or verify six real Git-tracked edition placeholders per catalog ID."""
import argparse
from catalog import ROOT,load,note_dir,LANGUAGE_SLOTS,PLATFORM_SLOTS,require
TEXT="""# 知识点笔记工作区

本目录为知识点 ID 对应的占位。尚未创作，不代表已经发布。

默认从 zh-CN/xiaohongshu/ 开始；其他语言及平台版本按需生成。每个版本存放 content.json、note.html、review.md、publication.json 和 png/manifest.json、card-*.png。遵循根目录 AGENTS.md 与 .pi/skills/math-note-design/SKILL.md。不要手工伪造 PNG、审核清单或完成状态。
"""
def scaffold(rows,write=False):
    count=0
    for r in rows:
        p=note_dir(r)
        if write:
            p.mkdir(parents=True,exist_ok=True)
            if not (p/"README.md").exists():(p/"README.md").write_text(TEXT,encoding="utf-8")
        require((p/"README.md").is_file(),f"missing topic scaffold: {p}")
        for l in LANGUAGE_SLOTS:
            for platform in PLATFORM_SLOTS:
                v=p/l/platform
                if write:
                    v.mkdir(parents=True,exist_ok=True)
                    if not (v/".gitkeep").exists() and not (v/"publication.json").exists():(v/".gitkeep").touch()
                require(v.is_dir() and ((v/".gitkeep").is_file() or (v/"publication.json").is_file()),f"missing slot: {v}")
                count+=1
    return count
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--write",action="store_true");a=p.parse_args()
    rows=load();print(f"{len(rows)} topic workspaces / {scaffold(rows,a.write)} edition slots")
