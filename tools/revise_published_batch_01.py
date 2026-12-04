#!/usr/bin/env python3
"""Second-pass revision of three already available Grade One decks.

Use the existing transactional six-edition renderer. Do not promote approval.
"""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine

IDS = ["PRI-G01-S1-C01-001", "PRI-G01-S1-C01-003", "PRI-G01-S1-C01-004"]
EVIDENCE = [
    "Original zh-CN/xiaohongshu cover PNG had a 525px inter-section gap per manifest. Replace the abstract sequence with ten counters, each paired with its number in two rows of five. This is a proposed composition repair; inspect the newly exported cover before claiming visual improvement.",
    "Original zh-CN/xiaohongshu card 02 PNG broke 第几 across lines. Use a shorter heading in both languages and retain the correct second-from-left/fourth-from-right example.",
    "Original zh-CN and en/xiaohongshu card 02 PNGs showed three apples and two pears correctly. Clarify one unmatched apple (not removed) and replace ambiguous English 'check left' with explicit unmatched-object language.",
]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        rows = []
        for start in (1, 6):
            cells = "".join(f"<mtd><munder><mtext>●</mtext><mn>{n}</mn></munder></mtd>" for n in range(start, start+5))
            rows.append("<mtr>" + cells + "</mtr>")
        c[0]["formula"] = '<math display="block"><mtable>' + "".join(rows) + "</mtable></math>"
        c[0]["takeaway"] = "每个点数一次，一共有10个点。" if zh else "Count each dot once: 10 dots in all."
    elif topic == IDS[1]:
        c[1]["title"] = "总数还是位置？" if zh else "Total or Position?"
        c[1]["blocks"][0]["text"] = "5个苹果排成一行：① ② ③ ④ ⑤。" if zh else "Five apples in a row: ① ② ③ ④ ⑤."
    elif topic == IDS[2]:
        c[1]["blocks"][0]["text"] = "有1个苹果没有配对，所以苹果多。" if zh else "One apple is unmatched, so there are more apples."
        c[1]["takeaway"] = "先一一配对，再看未配对的物体。" if zh else "Match, then look for unmatched objects."
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
