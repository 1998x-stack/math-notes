#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S1-C03-001","PRI-G01-S1-C03-002","PRI-G01-S1-C03-003","PRI-G01-S1-C03-004"]
EVIDENCE = ["Original card 02 shows 3 visible faces and correct hidden edges; clarify count of hidden faces and physical opposite pairs.","Original card 03 shows a valid six-square net but refers to unfolding a Rubik's cube; use a paper cube instead.","Original card 04 introduces perpendicular/axis terminology before it is necessary. Use direct instructions with a horizontal can and distinguish rolling from sliding.","Original English sphere label overlaps the leader; shared Skill preset requires separate repair. Preserve exact sphere geometry, clarify outline versus solid and horizontal rolling conditions. Do not claim label fixed."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        c[1]["caption"] = "图中可见3个面，还有3个面被挡住。" if zh else "3 faces are visible; 3 are hidden."
        c[4]["blocks"][0]["text"] = "相对的面不共用一条边。" if zh else "Opposite faces share no edge."
    elif topic == IDS[1]:
        c[2]["title"] = "例：展开正方体纸盒" if zh else "Example: unfold a cube box"
        c[2]["lead"] = "沿边剪开纸盒，逐个数面。" if zh else "Cut along edges of a paper box and count its faces."
    elif topic == IDS[2]:
        d["goal"] = "能说出圆柱有2个圆形底面和1个曲面侧面，并辨别滚动与滑动。" if zh else "Name the 2 circular bases and 1 curved side, and distinguish rolling from sliding."
        c[3]["blocks"][0]["text"] = "从罐子弯弯的侧面轻推，不推圆形底面。" if zh else "Push gently against the curved side, not a circular end."
        c[5]["blocks"][0]["text"] = "圆柱横放时，轻推弯弯的侧面，可以滚动。" if zh else "On its side, the cylinder can roll when pushed across its curved side."
    elif topic == IDS[3]:
        d["goal"] = "能区分球和圆，并说出球在平地上可以向不同方向滚动。" if zh else "Distinguish a sphere from a circle and explain that a ball can roll in different directions on flat ground."
        c[0]["blocks"][0]["text"] = "球从各方向看，轮廓都是圆。" if zh else "A ball has a circular outline from every direction."
        c[0]["takeaway"] = "圆是平面图形，球是立体图形。" if zh else "A circle is flat; a sphere is solid."
        c[2]["blocks"][0]["text"] = "向前轻推，球可以向前滚。" if zh else "Push forward; the ball can roll forward."
        c[2]["blocks"][1]["text"] = "向旁边轻推，球可以向旁边滚。" if zh else "Push sideways; the ball can roll sideways."
        c[4]["takeaway"] = "球的轮廓是圆；在平地上可向不同方向滚动。" if zh else "A ball has a circular outline and can roll in different directions on flat ground."
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
