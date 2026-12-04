#!/usr/bin/env python3
"""Scoped recent Grade Three editorial revision; all six editions rendered before installation."""
import copy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import revise_primary_first_nine as engine
IDS=["PRI-G03-S1-C04-001","PRI-G03-S1-C04-002","PRI-G03-S1-C03-001"]
EVIDENCE=[
"Two-digit division: avoid treating all places too small to give a quotient digit as requiring zero, since leading zeros are omitted. Specify that zero placeholders are required only after the quotient starts, and keep the remainder and divisor checks.",
"Three-digit division: qualify the trailing zero rule, distinguish combining the first two digits when the first is too small from regrouping a remainder, and state that the divisor is nonzero. Existing 480/4 and 560/4 calculations are correct.",
"Gregorian calendar: explicitly state the leap-year outcome for each divisibility branch and the common-year outcome otherwise. February wording uses the same conditions in both languages. Existing 2024 and 1900 calculations are correct."
]
def locate(topic):
    dirs=list((ROOT/"notes/primary/g03").glob("*/"+topic))
    if len(dirs)!=1:raise ValueError("expected exactly one Grade Three topic")
    return dirs[0]
def revise(topic,deck,lang):
    d=copy.deepcopy(deck);c=d["cards"];zh=lang=="zh-CN"
    def s(i,k,a,b):c[i][k]=a if zh else b
    def b(i,j,a,z):c[i]["blocks"][j]["text"]=a if zh else z
    if topic==IDS[0]:
        b(1,0,"商还没开始时，不写前导0。","Before the quotient starts, omit leading 0.")
        s(4,"takeaway","商开始后，不够商1的位写0；余数2小于4。","Once started, if too small for 1, write 0; remainder 2 is below 4.")
        b(5,1,"除数不为0；商开始后，不够商1的位写0；余数小于除数。","Divisor not 0; once started, if too small for 1, write 0; remainder below divisor.")
    elif topic==IDS[1]:
        d["goal"]="能按数位计算三位数除以一位数，需要占位时写0。" if zh else "Divide a three-digit number by a one-digit number by place value; write 0 when needed."
        b(1,1,"首位不够商就看前两位；余数并入下一位。","If first digit is too small, use first two; regroup remainders.")
        s(1,"takeaway","从高位除起；除数不能是0。","Start at highest place; divisor cannot be 0.")
    elif topic==IDS[2]:
        s(1,"takeaway","二月有28天或29天。","February has 28 or 29 days.")
        s(3,"lead","公历中，先看是不是整百年。","In the Gregorian calendar, check century years.")
        b(3,0,"能被4整除就是闰年。","Divisible by 4: leap year.")
        b(3,1,"能被400整除就是闰年。","Divisible by 400: leap year.")
        s(3,"takeaway","否则是平年；整百年看400，不看4。","Otherwise common year; centuries: check 400, not 4.")
    else:raise ValueError(topic)
    return d
if __name__=="__main__":
    engine.IDS=IDS;engine.EVIDENCE=EVIDENCE;engine.revise=revise;engine.locate=locate;engine.main()
