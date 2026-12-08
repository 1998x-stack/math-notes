#!/usr/bin/env python3
"""Four targeted pedagogical revisions. Reuse existing strict six-edition renderer.

Apply only in an isolated, stopped-controller checkout. The workflow pins the
original topic tree and commits each fully verified topic separately.
"""
import copy
import json
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import revise_primary_first_nine as engine

BASE="65bed43d5a613db20cf59caa987db59aa97de626"
IDS=["PRI-G03-S2-C04-001","PRI-G03-S2-C06-002","PRI-G03-S2-C06-003","PRI-G03-S2-C06-004"]
EVIDENCE=[
    "Distinguish whole, fraction and actual count. Counterexample: one half of four apples and one quarter of eight apples both equal two apples. Whole-number equal grouping requires a positive denominator and exact divisibility; this does not restrict fractions of continuous quantities. Recap: identify whole, split equally, select parts.",
    "Count a congruent 3 by 3 unit-square covering before introducing the multiplication shortcut. Each square represents 1 cm², no gaps or overlaps, diagram not actual size. Preserve unit selection and practice; count four rows of four squares to get 16 cm².",
    "Preserve grid-derived row and column reasoning. The length and width must be positive and measured in the same unit. The answer uses a dimensioned equality, and the final card distinguishes the rectangle and square symbolic formulas.",
    "Area is invariant under changing measurement unit. For the cm²/dm²/m² sequence, adjacent conversion multiplies or divides by 100; across two steps multiply or divide by 10000. Preserve both forward and reverse worked practice."
]
def locate(topic):
    found=list((ROOT/"notes/primary/g03").glob("*/"+topic))
    if topic not in IDS or len(found)!=1:raise ValueError("expected one selected topic")
    return found[0]

def math(body):return '<math display="block">'+body+'</math>'
def eq(a,b,c):return math(f'<mn>{a}</mn><mo>÷</mo><mn>{b}</mn><mo>=</mo><mn>{c}</mn>')
def area_eq(a,b,c):return math(f'<mn>{a}</mn><mtext>cm</mtext><mo>×</mo><mn>{b}</mn><mtext>cm</mtext><mo>=</mo><mn>{c}</mn><msup><mtext>cm</mtext><mn>2</mn></msup>')

def revise(topic,deck,lang):
    d=copy.deepcopy(deck); c=d["cards"]
    def tr(zh,en):return zh if lang=="zh-CN" else en
    def put(i,k,zh,en):c[i][k]=tr(zh,en)
    def expect(sequence):
        if [x["purpose"] for x in c]!=sequence.split():raise ValueError(topic+": unexpected baseline teaching sequence")
    if topic==IDS[0]:
        expect("hook explain explain example explain practice answer")
        c.insert(5,dict(layout="concept",purpose="explain",title=tr("整体不同，数量可相同","Different wholes, same count"),
            lead=tr("不同整体、不同分数，也可能得到相同数量。","Different wholes and fractions can give the same count."),
            blocks=[
                dict(title=tr("4个苹果的1/2","4 apples: 1/2"),text=tr("4个苹果取1/2，得到2个。","4 apples: take 1/2, get 2."),math=eq(4,2,2)),
                dict(title=tr("8个苹果的1/4","8 apples: 1/4"),text=tr("8个苹果取1/4，也得2个。","8 apples: take 1/4, also get 2."),math=eq(8,4,2))],
            cue=tr("看反例","Compare"),takeaway=tr("比较实际数量，不能只看分数。","Compare actual counts, not fractions alone.")))
        c.append(dict(layout="summary",purpose="recap",title=tr("求一份的三步","Three steps for one share"),
            blocks=[dict(title=tr("找整体、平均分","Find whole, split equally"),text=tr("明确整体，按正整数分母平均分。","Identify the whole; split by the positive integer denominator.")),
                    dict(title=tr("取一份","Take one share"),text=tr("数出一份；整物分组须能整除。","Count one share; intact objects require exact division."))],
            cue=tr("自查","Check"),takeaway=tr("分数描述整体与部分。","A fraction relates parts to a whole.")))
    elif topic==IDS[1]:
        expect("hook explain explain example practice answer recap")
        c[3]=dict(layout="visual",purpose="example",title=tr("先数面积单位","Count unit squares"),
            lead=tr("边长3 cm：每行3格，共3行。","Side 3 cm: 3 per row, 3 rows."),
            figure_spec=dict(kind="area-grid",rows=3,columns=3),
            caption=tr("每格1 cm²；图非实际大小。","Each square: 1 cm²; not actual size."),
            cue=tr("数小格","Count squares"),takeaway=tr("面积9 cm²；小格无空隙、无重叠。","Area 9 cm²; no gaps or overlaps."))
        c[4]["blocks"][0]["text"]=tr("每行4格，共4行，数小格。","4 squares per row, 4 rows; count squares.")
        c[5]["formula"]=math("<mn>4</mn><mo>+</mo><mn>4</mn><mo>+</mo><mn>4</mn><mo>+</mo><mn>4</mn><mo>=</mo><mn>16</mn>")
        c[5]["blocks"][1]["text"]=tr("16个1 cm²的小格。","16 squares of 1 cm² each.")
    elif topic==IDS[2]:
        expect("hook explain example example practice answer recap")
        c[5]["formula"]=area_eq(4,6,24)
        c.append(dict(layout="summary",purpose="recap",title=tr("两种面积公式","Two area formulas"),
            blocks=[dict(title=tr("长方形","Rectangle"),math=math("<mi>S</mi><mo>=</mo><mi>a</mi><mo>×</mo><mi>b</mi>"),text=tr("a是长，b是宽。","a is length, b is width.")),
                    dict(title=tr("正方形","Square"),math=math("<mi>S</mi><mo>=</mo><msup><mi>a</mi><mn>2</mn></msup>"),text=tr("a是边长。","a is side length."))],
            cue=tr("记公式","Recall"),takeaway=tr("边长为正且单位相同，结果用平方单位。","Positive lengths in the same unit; square units for area.")))
    elif topic==IDS[3]:
        expect("hook explain explain explain example practice answer practice answer")
        c[8].pop("blocks",None)
        c.append(dict(layout="summary",purpose="recap",title=tr("换算方向与进率","Direction and factor"),
            lead="cm² ↔ dm² ↔ m²",
            blocks=[dict(title=tr("相邻一级","One step"),text=tr("大换小×100；小换大÷100。","Larger to smaller ×100; smaller to larger ÷100.")),
                    dict(title=tr("跨两级","Two steps"),text=tr("大换小×10000；小换大÷10000。","Larger to smaller ×10000; smaller to larger ÷10000."))],
            cue=tr("核对方向","Check direction"),takeaway=tr("1 m² = 100 dm² = 10000 cm²。实际面积不变。","1 m² = 100 dm² = 10000 cm². Same physical area.")))
    else:raise ValueError(topic)
    return d

def preflight(topic):
    import jsonschema
    from scripts.bundle import structural,mismatch_diagnostics
    assert Fraction(4,2)==Fraction(8,4)==2
    assert 3*3==9 and 4*4==16 and 4*6==24
    assert 10**2==100 and 100**2==10000 and 600//100==6
    decks={}
    with tempfile.TemporaryDirectory() as temp:
        for lang in engine.LANGS:
            path=locate(topic)/lang/"xiaohongshu/content.json"
            baseline=subprocess.check_output(["git","show",BASE+":"+path.relative_to(ROOT).as_posix()],cwd=ROOT,text=True,encoding="utf-8")
            d=revise(topic,json.loads(baseline),lang)
            jsonschema.Draft202012Validator(engine.load(engine.SKILL/"assets/content.schema.json")).validate(d)
            target=Path(temp)/f"{lang}.json"
            engine.dump(target,d)
            engine.run(sys.executable,engine.SKILL/"scripts/communication.py",target)
            decks[lang]=d
        a,b=(structural(decks[l]) for l in engine.LANGS)
        if a!=b:raise ValueError(mismatch_diagnostics(a,b))
        # Semantic v1 is available only after PR #49 merges; main's existing
        # strict structural gate and independent arithmetic assertions are mandatory.
    print("PREFLIGHT PASS",topic,flush=True)

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--preflight":
        preflight(sys.argv[2])
    else:
        engine.IDS,engine.EVIDENCE,engine.revise,engine.locate=IDS,EVIDENCE,revise,locate
        engine.main()
