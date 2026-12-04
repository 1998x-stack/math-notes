#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S1-C02-004","PRI-G01-S1-C02-005"]
EVIDENCE = ["Original card 04 correctly shows five crossed-out counters, leaving zero. Clarify that a number minus itself is a separate operation from subtracting zero; avoid suggesting the learner must check for zero first. All three practice calculations independently verified.","Original English cover shows slash-heavy shorthand and large unused space. Use a concise title and a concrete MathML expression. Correct the instruction about three steps: three operands here require two operations. Verify 2+3−1=4, 2+3+1=6, 5−2−1=2 and 5+2−3=4."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        c[4]["lead"] = "先分辨是哪种运算，再计算。" if zh else "Identify the type of calculation, then work it out."
        c[5]["blocks"][0]["text"] = "加0、减0，数不变；一个数减去它本身得0。" if zh else "Adding 0 or subtracting 0 leaves the number unchanged; a number minus itself gives 0."
        c[5]["takeaway"] = "分清加0、减0和减去数本身。" if zh else "Distinguish adding 0, subtracting 0 and subtracting the number itself."
    elif topic == IDS[1]:
        c[0]["title"] = "连加、连减与混合" if zh else "Add and subtract"
        c[0]["lead"] = "只有加减、无括号：从左往右。" if zh else "Only + and −, no brackets: left to right."
        c[0]["blocks"][0]["text"] = "依次计算每一步。" if zh else "Work out each step in order."
        c[0]["formula"] = engine.eq("2", "+", "3", "−", "1")
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
