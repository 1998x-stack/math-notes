#!/usr/bin/env python3
"""Targeted follow-up to PR #54; isolated checkout, reviewing assets only."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine
from tools.catalog import load as catalog_load, note_dir
from scripts.bundle import structural, mismatch_diagnostics
from scripts.semantic_parity import conflicts

BASE = "c15289ca597bc3335d29f73b136ea98e9eaf3e53"
IDS = ["PRI-G03-S1-C06-001", "JUN-G08-S1-C19-004",
       "JUN-G06-S2-C05-010", "JUN-G06-S2-C06-008"]
EVIDENCE = [
    "A fraction bar also represents division; for elementary part-whole fractions a positive denominator counts equal parts of a specified whole. Preserve comparison examples and same-positive-numerator condition.",
    "A and B are distinct. P=M is immediate. For P≠M, forward implication follows from SAS with AM=BM, PM common and right angles. Converse uses SSS, then equal adjacent supplementary angles are right angles. This is a proof, not a diagram-based inference.",
    "Positive integer exponents cover positive, negative and zero bases; 0 raised to a positive integer is 0, and exponent 1 returns the base. For a≠0 and positive integer m, aᵐ/aᵐ=1 motivates a⁰=1; 0⁰ is not defined in this lesson.",
    "Retain existing single-equation scaling. Add a case requiring both equations scaled by nonzero factors: 2x+3y=13 and 3x−2y=0. Scaling by 2 and 3 respectively and adding gives 13x=26; x=2, y=3 verifies both original equations. Make substitution explicit in existing feedback.",
]

def locate(topic):
    rows = [t for t in catalog_load() if t["id"] == topic]
    if topic not in IDS or len(rows) != 1:
        raise ValueError("unexpected topic")
    return note_dir(rows[0])

def math(body):
    return '<math display="block">' + body + '</math>'

def system(rows):
    return math('<mo>{</mo><mtable>' + ''.join('<mtr><mtd>'+x+'</mtd></mtr>' for x in rows) + '</mtable>')

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    def tr(zh, en):
        return zh if lang == "zh-CN" else en
    def put(i, key, zh, en):
        c[i][key] = tr(zh, en)
    def block(zh_title, en_title, zh, en):
        return {"title":tr(zh_title,en_title), "text":tr(zh,en)}
    def card(title, purpose, lead, takeaway, blocks=None, formula=None):
        x = {"layout":"concept","purpose":purpose,"title":tr(*title),
             "lead":tr(*lead),"cue":tr("想一想","Think"),"takeaway":tr(*takeaway)}
        if blocks is not None: x["blocks"] = blocks
        if formula is not None: x["formula"] = formula
        return x
    if topic == IDS[0]:
        assert len(c) == 9
        put(1,"takeaway","分母是正整数，表示平均分的总份数。","The positive integer denominator counts equal parts.")
        c[1]["blocks"][0]["text"] = tr(
            "分数线也表示除法；分母4表示把整体平均分成4份。",
            "The fraction bar also means division; denominator 4 splits the whole into 4 equal parts.")
    elif topic == IDS[1]:
        assert len(c) == 7
        c.insert(3, card(("证明：连接中点","Proof: join the midpoint"),"explain",
            ("M为中点。P=M时显然成立；以下P≠M。","M is the midpoint. P=M is immediate; now P≠M."),
            ("性质用SAS，判定用SSS。","Use SAS forward and SSS for the converse."),
            [block("性质","Forward","AM=BM，PM公共，夹角均为直角；SAS全等，得PA=PB。",
                   "AM=BM, PM common, included angles right. SAS gives PA=PB."),
             block("判定","Converse","PA=PB，AM=BM，PM公共；SSS全等，相邻补角相等，故PM⊥AB。",
                   "PA=PB, AM=BM, PM common. SSS gives equal supplementary angles, so PM⊥AB.")]))
        put(4,"lead","AB的垂直平分线交AB于M；P在线上，PA=7，AM=3。","The bisector meets AB at M; P lies on it, PA=7 and AM=3.")
    elif topic == IDS[2]:
        assert len(c) == 6
        c[3]["blocks"][1]["text"] = tr(
            "a≠0，m为正整数时，aᵐ÷aᵐ=1，因此规定a⁰=1。",
            "For a≠0 and positive integer m, aᵐ÷aᵐ=1; set a⁰=1.")
        c.append(card(("底数与指数的边界","Base and exponent cases"),"recap",
            ("指数n为正整数时，先看底数。","For positive integer n, check the base."),
            ("零次幂要求底数非零。","Zero exponent requires a nonzero base."),
            [block("正、负、零","Positive, negative, zero","正底数的幂为正；负底数看奇偶；0ⁿ=0。",
                   "Positive base: positive power; negative base: check parity; 0ⁿ=0."),
             block("指数为1","Exponent 1","a¹=a；只有a≠0时才规定a⁰=1。",
                   "a¹=a; only for a≠0 do we set a⁰=1.")]))
    elif topic == IDS[3]:
        assert len(c) == 10
        c[8]["blocks"].insert(0,block("代回求y","Find y","3x+2y=12；代入x=2，得6+2y=12，所以y=3。",
                                      "3x+2y=12; insert x=2: 6+2y=12, so y=3."))
        eq1='<mn>2</mn><mi>x</mi><mo>+</mo><mn>3</mn><mi>y</mi><mo>=</mo><mn>13</mn>'
        eq2='<mn>3</mn><mi>x</mi><mo>−</mo><mn>2</mn><mi>y</mi><mo>=</mo><mn>0</mn>'
        c.insert(7,card(("两式都要变形","Scale both equations"),"example",
            ("y的系数为3和−2，先配成相反数。","The y-coefficients are 3 and −2; make them opposites."),
            ("上式乘2，下式乘3。","Multiply the first by 2 and the second by 3."),
            formula=system([eq1,eq2])))
        c.insert(8,card(("相加并检验","Add and check"),"explain",
            ("4x+6y=26；9x−6y=0。相加得13x=26。","4x+6y=26; 9x−6y=0. Add: 13x=26."),
            ("解为x=2，y=3。","Solution: x=2, y=3."),
            [block("代入","Substitute","x=2；4+3y=13，所以y=3。",
                   "x=2; 4+3y=13, so y=3."),
             block("验算","Check","4+9=13；6−6=0。",
                   "4+9=13; 6−6=0.")]))
    else:
        raise ValueError(topic)
    return d

def preflight(topic):
    import jsonschema
    decks = {}
    for lang in engine.LANGS:
        path = locate(topic)/lang/"xiaohongshu/content.json"
        original = subprocess.check_output(["git","show",BASE+":"+path.relative_to(ROOT).as_posix()],cwd=ROOT,text=True,encoding="utf-8")
        decks[lang] = revise(topic,json.loads(original),lang)
        jsonschema.Draft202012Validator(engine.load(engine.SKILL/"assets/content.schema.json")).validate(decks[lang])
    a,b=(structural(decks[lang]) for lang in engine.LANGS)
    if a != b: raise ValueError(mismatch_diagnostics(a,b))
    if conflicts(decks): raise ValueError("explicit semantic conflict")
    with tempfile.TemporaryDirectory() as tmp:
        for lang,deck in decks.items():
            path=Path(tmp)/(lang+".json")
            engine.dump(path,deck)
            engine.run(sys.executable,engine.SKILL/"scripts/communication.py",path)
    print("PREFLIGHT PASS",topic,flush=True)

if __name__ == "__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--preflight":
        preflight(sys.argv[2])
    else:
        engine.IDS,engine.EVIDENCE,engine.revise,engine.locate=IDS,EVIDENCE,revise,locate
        engine.main()
