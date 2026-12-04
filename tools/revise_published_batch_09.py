#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S1-C01-002","PRI-G01-S1-C01-005","PRI-G01-S1-C04-001"]
EVIDENCE = ["Original card 03 contains font-rendered digits, not handwriting boxes or stroke diagrams. Clarify that the learner copies into their own exercise book with teacher guidance; distinguish digits 0–9 from two-digit number 10.","Original 5 partition table correctly lists four ordered positive pairs. Explicitly show each pair sums to 5; distinguish the exercise restriction from allowing zero in general.","Original practice card shows 18 very small SVG dots in two groups of 10 and 8. Replace tiny scatter markers with countable MathML symbols without revealing total on practice; preserve question-answer pairing and add spatially grouped answer."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        d["title"] = "认识0–10" if zh else "Numbers 0–10"
        c[0]["title"] = "认识0–10" if zh else "Numbers 0–10"
        c[2]["lead"] = "在自己的练习格里临写0、1、2、3。" if zh else "Copy 0, 1, 2, 3 into your own writing boxes."
        c[2]["takeaway"] = "这里展示数字字形，笔顺跟老师学。" if zh else "These are digit shapes; learn strokes from your teacher."
        c[4]["takeaway"] = "0到9是数字；10由2个数字组成。" if zh else "0 to 9 are digits; 10 uses 2 digits."
    elif topic == IDS[1]:
        from tools.revise_primary_next_twelve import grid
        c[2]["formula"] = '<math display="block"><mtable>'+''.join('<mtr><mtd><mn>'+str(a)+'</mn><mo>+</mo><mn>'+str(5-a)+'</mn><mo>=</mo><mn>5</mn></mtd></mtr>' for a in range(1,5))+'</mtable></math>'
        c[2]["takeaway"] = "左边多1，右边少1，和始终是5。" if zh else "Left gains 1, right loses 1; total stays 5."
    elif topic == IDS[2]:
        c[6].pop("figure_scene")
        c[6]["layout"] = "concept"
        # Four short rows: left group 10 above, right group 8 below; no total on practice.
        c[6]["formula"] = engine.dots("●●●●●","●●●●●","","●●●●","●●●●")
        c[7]["lead"] = "上面10个，下面8个，合起来是18个。" if zh else "10 above, 8 below: 18 altogether."
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
