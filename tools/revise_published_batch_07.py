#!/usr/bin/env python3
"""Scoped second-pass asset revision; preserve reviewing status."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
IDS = ["PRI-G01-S2-C03-001","PRI-G01-S2-C03-002","PRI-G01-S2-C03-003","PRI-G01-S2-C04-001","PRI-G01-S2-C04-002","PRI-G01-S2-C04-003"]
EVIDENCE = ["Original clock PNG at 3:30 shows correct hour and minute hand positions. Distinguish spaces from tick marks; 12 groups of 5 intervals give 60.","Original 12:00 practice shows two overlapping hands with distinct lengths; make the overlap explicit in answer, not disclose answer in practice.","Original 3:30 PNG shows correct halfway hour hand. Clarify halfway position on 8:30 example and retain 11:30 practice.","Original card 05 is sparse and uses multiplication before it is needed. Replace multiplication with repeated addition for 3 yuan and 4 jiao; preserve correct unit results.","Original card 03 lacks the actual conversion chain and has excessive whitespace. Add localized MathML chain with units; avoid implying conversion must proceed in two separate calculations.","Original carrying example correct (12+9=21 jiao). Clarify two alternative methods in concise prose and explicit same-unit inverse check."]

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    if topic == IDS[0]:
        c[2]["lead"] = "相邻两个数字之间有5小格，数的是间隔。" if zh else "Between adjacent numbers are 5 spaces, not tick marks."
        c[2]["takeaway"] = "12大格，每大格5小格，共60小格。" if zh else "12 large intervals, 5 each, 60 small intervals."
    elif topic == IDS[1]:
        c[4]["lead"] = "两根针都指12，长短针重合。" if zh else "Both hands point at 12 and overlap."
    elif topic == IDS[2]:
        c[2]["lead"] = "分针指6，时针在8与9正中间。" if zh else "Minute hand at 6; hour hand halfway between 8 and 9."
    elif topic == IDS[3]:
        c[4]["formula"] = engine.eq("10","+","10","+","10","=","30")
        c[5]["formula"] = engine.eq("10","+","10","+","10","+","10","=","40")
        c[4]["lead"] = "3个10角合起来。" if zh else "Join 3 groups of 10 jiao."
        c[5]["lead"] = "4个10分合起来。" if zh else "Join 4 groups of 10 fen."
    elif topic == IDS[4]:
        units = ("元","角","分") if zh else ("yuan","jiao","fen")
        c[2]["lead"] = "先看两次换算的关系。" if zh else "Connect the two unit conversions."
        c[2]["formula"] = '<math display="block"><mtable><mtr><mtd><mrow><mn>1</mn><mtext>'+units[0]+'</mtext><mo>=</mo><mn>10</mn><mtext>'+units[1]+'</mtext></mrow></mtd></mtr><mtr><mtd><mrow><mn>10</mn><mtext>'+units[1]+'</mtext><mo>=</mo><mn>100</mn><mtext>'+units[2]+'</mtext></mrow></mtd></mtr></mtable></math>'
    elif topic == IDS[5]:
        c[4]["blocks"][0]["text"] = "验算：7角+5角=12角。" if zh else "Check: 7 jiao + 5 jiao = 12 jiao."
        c[6]["takeaway"] = "每满10角换成1元。" if zh else "Regroup every 10 jiao as 1 yuan."
    else:
        raise ValueError(topic)
    return d

if __name__ == "__main__":
    engine.IDS = IDS
    engine.EVIDENCE = EVIDENCE
    engine.revise = revise
    engine.main()
