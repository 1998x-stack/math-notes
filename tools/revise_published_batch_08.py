#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S2-C05-001","PRI-G01-S2-C05-002"]
EVIDENCE = ["Original 46+38 vertical table aligned correctly but carry is only stated in prose; add a separate place-value carry annotation in a top row and specify the carry represents one ten. Verify 38+27=65, 46+38=84, 57+29=86, 54+46=100.","Original 52−27 table aligned but does not show regrouped place values. Add a row showing 4 tens and 12 ones above the unchanged original operands; clarify the row represents the same value. Restrict goal to two-digit minuends and subtrahends and retain inverse check."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        c[2]["formula"] = c[2]["formula"].replace("<mtable>","<mtable><mtr><mtd><mtext>　</mtext></mtd><mtd><mn>1</mn></mtd><mtd><mtext>　</mtext></mtd></mtr>",1)
        c[2]["lead"] = "数位对齐，十位上方的小1表示进来的1个十。" if zh else "Align places; the top 1 is the carried 1 ten."
        c[5]["takeaway"] = "每满10个十，再向百位进1。" if zh else "Regroup every 10 tens as 1 hundred."
    elif topic == IDS[1]:
        d["goal"] = "两个两位数相减，被减数不小于减数，能退位并验算。" if zh else "Subtract two-digit numbers with a nonnegative result, regroup and check."
        c[2]["formula"] = c[2]["formula"].replace("<mtable>","<mtable><mtr><mtd><mtext>　</mtext></mtd><mtd><mn>4</mn></mtd><mtd><mn>12</mn></mtd></mtr>",1)
        c[2]["lead"] = "上方的4个十和12个一，与52一样多。" if zh else "Top row: 4 tens and 12 ones still equal 52."
        c[4]["takeaway"] = "十位少了1个十：4−1−1=2。" if zh else "Tens lose 1 ten: 4−1−1=2."
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
