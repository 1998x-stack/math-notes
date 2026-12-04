#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S1-C02-001","PRI-G01-S1-C02-002","PRI-G01-S1-C02-003"]
EVIDENCE = ["Practice uses open circles that can render identically to filled circles (confirmed on subtraction comparison PNG); distinguish the two groups with circles and squares and explicitly explain the legend. Example 2+1=3 and practice 3+2=5 verified.","Actual Chinese card 03 renders the two groups as identical filled circles despite different MathML glyphs. Use squares in the second row, label the two groups and preserve column alignment; 5−2=3 and 8−5=3 independently checked.","Actual card 02 correctly separates five circles and three squares. Retain the graphic; make the answer check explicit with 9−3=6, and use a more idiomatic English lesson title."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        c[3]["blocks"][0]["math"] = engine.dots("●●●", "■■")
        c[3]["blocks"][0]["text"] = "圆和方表示两组气球，合起来数。" if zh else "Circles and squares show the two groups. Count together."
    elif topic == IDS[1]:
        c[2]["blocks"][0]["math"] = engine.dots("●"*5, "■"*2)
        c[2]["blocks"][0]["text"] = "圆是苹果，方是梨；配成2对，3个苹果未配对。" if zh else "Circles are apples, squares are pears; 2 pairs, 3 apples unmatched."
        c[4]["blocks"][0]["math"] = engine.dots("●"*8, "■"*5)
        c[4]["blocks"][0]["text"] = "圆代表红球，方代表蓝球；每列配一对。" if zh else "Circles are red balls, squares are blue balls; match each column."
    elif topic == IDS[2]:
        if not zh:
            d["title"] = "Mental maths within 10"
            c[0]["title"] = "Mental maths within 10"
        c[4]["blocks"][0]["text"] = "验算：9−3=6，找回原来的另一部分。" if zh else "Check: 9−3=6, recovering the other part."
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
