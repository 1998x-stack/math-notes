#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S1-C04-002","PRI-G01-S1-C05-001","PRI-G01-S1-C05-002"]
EVIDENCE = ["Original arrow chain 10→11→12→13 is correct. Clarify that every arrow means add 1, not simply read left to right.","Original card 02 count verified: nine circles, six squares. First two rows contain ten counters; remaining row contains five. Explicitly explain the row boundary for each example.","Original addition table verified against all ordered one-digit pairs a+b>10 (36 pairs). The source deliberately excludes sums equal to 10; label that boundary and explain that ordered pairs include reversed addends."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        c[1]["lead"] = "每向右走一格，就加1。" if zh else "Each arrow to the right adds 1."
    elif topic == IDS[1]:
        c[1]["blocks"][0]["text"] = "圆点是原来的9；补1个方块凑10，再加5个。" if zh else "9 circles; add 1 square to make 10, then 5 more."
        c[2]["blocks"][0]["text"] = "圆点是原来的8；补2个方块凑10，再加3个。" if zh else "8 circles; add 2 squares to make 10, then 3 more."
        c[4]["blocks"][0]["text"] = "圆点是原来的7；补3个方块凑10，再加3个。" if zh else "7 circles; add 3 squares to make 10, then 3 more."
    elif topic == IDS[2]:
        c[0]["lead"] = "整理和大于10的进位加法，不含和等于10。" if zh else "List sums above 10, not sums equal to 10."
        c[7]["takeaway"] = "按第一个加数整理，交换加数的算式也保留。" if zh else "List by first addend; keep reversed pairs too."
        import xml.etree.ElementTree as ET
        seen = set()
        for card in c[1:5]:
            for block in card["blocks"]:
                rows = ET.fromstring(block["math"]).findall("./mtable/mtr")
                top, bottom = [[int(x.text) for x in row.findall("./mtd/mn")] for row in rows]
                first = bottom[0] - top[0]
                assert len(top) == len(bottom)
                for b, total in zip(top, bottom):
                    assert total == first + b and (first,b) not in seen
                    seen.add((first,b))
        assert seen == {(a,b) for a in range(10) for b in range(10) if a+b>10}
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
