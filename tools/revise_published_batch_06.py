#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S2-C02-001","PRI-G01-S2-C02-002","PRI-G01-S2-C02-003","PRI-G01-S2-C02-004"]
EVIDENCE = ["Original card 05 correctly shows ten bundles of ten sticks but only the final state. Clarify 99+1=100 with the formula and avoid overloading the figure.","Original card 04 is text-only despite a place-value comparison. Add MathML expansions 23=20+3 and 32=30+2 to the relevant blocks.","Original diagonal card shows two comma-separated lists, not spatial diagonals. Replace with compact directional rows preserving numerical directions and boundary convention.","Original card 02 shows correctly aligned digits. Make the range 10–99 explicit in the goal, distinguishing 100 from two-digit numbers."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        c[4]["lead"] = "99+1=100，满十再换成一百。" if zh else "99+1=100: regroup to make a hundred."
    elif topic == IDS[1]:
        c[3]["blocks"][0]["math"] = engine.eq("23","=","20","+","3")
        c[3]["blocks"][1]["math"] = engine.eq("32","=","30","+","2")
        c[3]["blocks"][0]["text"] = "十位的2表示20。" if zh else "The tens digit 2 means 20."
        c[3]["blocks"][1]["text"] = "个位的2表示2。" if zh else "The ones digit 2 means 2."
    elif topic == IDS[2]:
        from tools.revise_primary_next_twelve import grid
        c[3]["lead"] = "看两条斜线，注意每次移动方向。" if zh else "Follow each diagonal; check the direction."
        # Use two short directional rows rather than a seven-column chart.
        c[3]["formula"] = '<math display="block"><mtable><mtr><mtd><mn>12</mn><mo>↘</mo><mn>23</mn><mo>↘</mo><mn>34</mn></mtd></mtr><mtr><mtd><mn>20</mn><mo>↙</mo><mn>29</mn><mo>↙</mo><mn>38</mn></mtd></mtr></mtable></math>'
        for block in c[3]["blocks"]:
            block.pop("math",None)
    elif topic == IDS[3]:
        d["goal"] = "比较10到99的两位数：先比十位，十位相同再比个位。" if zh else "Compare two-digit numbers from 10 to 99: tens first, then ones if tens match."
        c[0]["lead"] = "只比较10到99的两位数。" if zh else "Compare two-digit numbers from 10 to 99."
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
