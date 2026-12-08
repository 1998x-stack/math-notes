#!/usr/bin/env python3
"""Targeted, source-preserving revisions of four historically blocked topics."""
import copy,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import revise_primary_first_nine as engine
from scripts.semantic_parity import conflicts
BASE="dd321ced0068419f3823306a8fa2ec1c1e0fb5da"
IDS=["PRI-G02-S1-C02-001","PRI-G02-S1-C05-001","PRI-G02-S1-C04-003","PRI-G01-S2-C06-001"]
EVIDENCE=[
    "Historical math-review P1: explicitly introduce ×, its reading, the general factor × factor = product relation, the addend-first convention used here, and why exchanging factors preserves the product. Preserve the same examples and practice.",
    "Historical math-review P1: distinguish a person's left/right from a north-up map's left/right. Explicitly condition the map rule on north being up; do not generalize to rotated maps.",
    "Additional editorial issue in historical recovery: a comparison to the right angle alone does not define obtuse angles beyond 180°. State the strict intervals in a separate recap; retain concrete set-square comparisons and practice.",
    "Additional editorial issue in historical recovery: four equal sides alone do not identify a square, and four sides alone do not identify a rectangle. Use the familiar square corner of a sheet of paper, retain the recognition task and add a short shape comparison."
]
def locate(topic):
    found=list((ROOT/"notes/primary").glob("g*/*/"+topic))
    if topic not in IDS or len(found)!=1:raise ValueError("invalid topic directory")
    return found[0]

def revise(topic,deck,lang):
    d=copy.deepcopy(deck);c=d["cards"]
    def tr(a,b):return a if lang=="zh-CN" else b
    def put(i,k,a,b):c[i][k]=tr(a,b)
    def recap(title,blocks,cue,takeaway):
        return dict(layout="summary",purpose="recap",title=tr(*title),blocks=[dict(title=tr(*t),text=tr(*v)) for t,v in blocks],cue=tr(*cue),takeaway=tr(*takeaway))
    n=IDS.index(topic)
    if n==0:
        assert [x["purpose"] for x in c]==["hook","explain","example","practice","answer"]
        c.insert(2,dict(layout="concept",purpose="explain",title=tr("乘号和乘数","Times sign and factors"),
            lead=tr("×读作乘；相乘的数叫乘数，结果叫积。","Read × as times. The numbers are factors; the result is the product."),
            formula=tr('<math display="block"><mtext>乘数</mtext><mo>×</mo><mtext>乘数</mtext><mo>=</mo><mtext>积</mtext></math>','<math display="block"><mtext>factor</mtext><mo>×</mo><mtext>factor</mtext><mo>=</mo><mtext>product</mtext></math>'),
            cue=tr("记名称","Name the parts"),takeaway=tr("本例每组数在前，组数在后。","Here, write items per group first, then the number of groups.")))
        c.append(recap(("交换乘数","Swap factors"),[(("本例列式","Our notation"),("每组数在前，组数在后。","Items per group first, then groups.")),(("交换位置","Swap order"),("两个乘数交换位置，积不变。","Swap the two factors; the product stays the same."))],("再想一想","Check"),("相同加数连加可以用乘法。","Equal addends can be added using multiplication.")))
    elif n==1:
        assert [x["purpose"] for x in c]==["hook","explain","example","practice","answer"]
        c[0]["blocks"][0]["text"]=tr("上北的地图：上北、下南、左西、右东。","North-up map: north up, south down; west left, east right.")
        put(2,"lead","小明面向东；地图的左边是西。","Xiaoming faces east. Map-left is west.")
        c[2]["blocks"][0]["text"]=tr("身体前方东，后方西；左手北，右手南。","Body front: east; back: west; left hand: north; right hand: south.")
        put(2,"takeaway","身体左是北，地图左是西。","Body-left is north; map-left is west.")
    elif n==2:
        assert [x["purpose"] for x in c]==["hook","explain","example","practice","answer"]
        c[0]["blocks"][0]["text"]=tr("先和直角比较，再检查角的大小范围。","Compare with a right angle, then check the angle's range.")
        c.append(recap(("角的大小范围","Angle size ranges"),[(("锐角","Acute"),("大于0°，小于90°。","Greater than 0° and less than 90°.")),(("钝角","Obtuse"),("大于90°，小于180°。","Greater than 90° and less than 180°."))],("记条件","Check limits"),("90°是直角；180°是平角。","90° is a right angle; 180° is a straight angle.")))
    elif n==3:
        assert [x["purpose"] for x in c]==["hook","explain","example","practice","answer","action"]
        put(4,"takeaway","三角形3条边；圆没有角。长方形和正方形看下面的比较。","A triangle has 3 sides; a circle has no corners. Compare rectangles and squares below.")
        # Keep the existing final action card; insert a comparison just before it.
        c.insert(5,recap(("长方形和正方形","Rectangles and squares"),[(("长方形","Rectangle"),("有4条边，4个角都像纸的方角。","4 sides and 4 square corners.")),(("正方形","Square"),("4个角都像纸的方角，4条边一样长。","4 square corners and 4 equal sides."))],("看边和角","Check sides and corners"),("正方形也是一种特殊的长方形。","A square is a special rectangle.")))
    return d

def preflight(topic):
    import jsonschema
    from scripts.bundle import structural,mismatch_diagnostics
    decks={}
    with tempfile.TemporaryDirectory() as tmp:
        for lang in engine.LANGS:
            path=locate(topic)/lang/"xiaohongshu/content.json"
            raw=subprocess.check_output(["git","show",BASE+":"+path.relative_to(ROOT).as_posix()],cwd=ROOT,text=True,encoding="utf-8")
            d=revise(topic,json.loads(raw),lang)
            jsonschema.Draft202012Validator(engine.load(engine.SKILL/"assets/content.schema.json")).validate(d)
            out=Path(tmp)/f"{lang}.json";engine.dump(out,d)
            engine.run(sys.executable,engine.SKILL/"scripts/communication.py",out)
            decks[lang]=d
        a,b=(structural(decks[l]) for l in engine.LANGS)
        if a!=b:raise ValueError(mismatch_diagnostics(a,b))
        if conflicts(decks):raise ValueError("explicit semantic conflict")
    print("PREFLIGHT PASS",topic,flush=True)

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--preflight":preflight(sys.argv[2])
    else:
        engine.IDS,engine.EVIDENCE,engine.revise,engine.locate=IDS,EVIDENCE,revise,locate
        engine.main()
