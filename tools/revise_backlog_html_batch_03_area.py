#!/usr/bin/env python3
"""Four individually authored area lessons; existing transactional renderer remains the authority."""
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine

IDS = [f"PRI-G03-S2-C06-{n:03d}" for n in range(1, 5)]
SOURCE = "https://github.com/1998x-stack/manim_math/blob/313f1c0b2265640651795ec4ea65b91886c6ffb3/files/grade3.json"
EVIDENCE = [
    "Distinguish surface from boundary length. Overlap comparison only settles containment; cut and rearrange without gaps, overlap or discarded material. Count equal square units covering a region exactly. Retain the original practice and answer.",
    "Define each square unit by its side, not by the displayed pixel size. Replace ambiguous floor-tile analogy with a marked square on the floor. Use a count of unit squares before introducing the next lesson's formula. Distinguish cm from cm squared.",
    "Show how rows of equal unit squares give the rectangle formula and square as a special case. Require positive dimensions in the same length unit. Supply symbolic formulas, exact examples, independent practice and an explicit recap.",
    "Distinguish the physical area (unchanged) from its numerical measure. Derive adjacent conversion factors from two length directions, practise both directions, and show a two-step conversion. Do not claim every area unit pair has factor 100."
]
BASE_PURPOSES = [
    ["hook","explain","example","practice","answer","recap"],
    ["hook","explain","explain","example","practice","answer","recap"],
    ["hook","explain","example","example","practice","answer"],
    ["hook","explain","explain","example","practice","answer"],
]
EXPECTED_PAGES = [7,7,7,9]

def locate(topic):
    paths = list((ROOT/"notes/primary/g03").glob("*/"+topic))
    if topic not in IDS or len(paths)!=1:
        raise ValueError("expected one selected topic")
    return paths[0]

def math(body):
    return '<math display="block">'+body+'</math>'

def u(unit):
    return f"<msup><mtext>{unit}</mtext><mn>2</mn></msup>"

def measure(n, unit):
    return f"<mn>{n}</mn>"+u(unit)

def mul(a,b,n,unit):
    return math(f"<mn>{a}</mn><mtext>{unit}</mtext><mo>×</mo><mn>{b}</mn><mtext>{unit}</mtext><mo>=</mo>"+measure(n,unit))

def revise(topic, deck, lang):
    i=IDS.index(topic)
    if [c["purpose"] for c in deck["cards"]]!=BASE_PURPOSES[i]:
        raise ValueError("baseline changed; require new editorial review")
    d=copy.deepcopy(deck)
    d["source"]=SOURCE
    c=d["cards"]
    def tr(a,b): return a if lang=="zh-CN" else b
    def b(title_zh,title_en,text_zh,text_en):
        return dict(title=tr(title_zh,title_en),text=tr(text_zh,text_en))
    def set_(j, field, zh,en): c[j][field]=tr(zh,en)
    if i==0:
        c[0].pop("figure_spec")
        set_(0,"lead","面积看面，周长看边。","Area measures the surface; perimeter measures the boundary.")
        c[0]["blocks"]=[b("生活观察","Look around","比较书本封面与桌面的大小。","Compare a book cover with a desktop.")]
        c[1].pop("figure_spec")
        set_(1,"lead","物体表面或平面图形的大小叫面积。","Area measures the size of a surface or plane shape.")
        c[1]["blocks"]=[b("面积","Area","看图形内部有多大。","How much surface is covered?"),
                        b("周长","Perimeter","看图形一周有多长。","How long is the boundary?")]
        set_(1,"takeaway","面与边是不同的量。","Area and perimeter measure different things.")
        set_(2,"lead","用同样大的小方格恰好铺满：3行，每行4个。","Cover exactly with equal squares: 3 rows of 4.")
        set_(3,"takeaway","用同样大的方格数一数。","Count squares of the same size.")
        set_(4,"takeaway","没有空隙或重叠，面积是10个面积单位。","No gaps or overlaps: area is 10 square units.")
        c.insert(2,dict(layout="concept",purpose="explain",title=tr("怎样比较面积？","How to compare area"),
            blocks=[b("重叠","Overlay","若一个图形完全盖住另一个，且有多余，面积更大。","If one covers the other with some left over, it has larger area."),
                    b("剪拼","Cut and rearrange","不遗漏、不重叠地重拼，面积不变。","Keep every piece with no overlap; area stays the same.")],
            cue=tr("比较方法","Compare"),takeaway=tr("不能直接判断时，用相同单位测量。","If unsure, measure with equal units.")))
        set_(6,"lead","重叠、剪拼、数等大的方格，都可帮助比较面积。","Overlay, rearrange or count equal squares to compare.")
        set_(6,"takeaway","同样的面积单位；无空隙、不重叠。","Use the same square unit; no gaps or overlaps.")
    elif i==1:
        set_(0,"lead","认识1 cm²、1 dm²、1 m²。","Meet 1 cm², 1 dm² and 1 m².")
        c[0]["blocks"]=[b("单位选择","Choose a unit","指甲盖、杯垫、教室地面，适合不同的面积单位。","A fingernail, coaster and classroom floor suit different area units.")]
        set_(1,"caption","示意：边长1 cm，不是实际大小。","Sketch: side 1 cm, not actual size.")
        set_(2,"lead","边长1 dm或1 m的正方形，面积分别为1 dm²或1 m²。","Squares of side 1 dm or 1 m have area 1 dm² or 1 m².")
        set_(2,"takeaway","可找近似大小的杯垫，或在地面画出米尺长的正方形。","Find a similar-sized coaster or mark a metre-wide square on the floor.")
        c[3]["layout"]="visual"
        c[3]["figure_spec"]=dict(kind="area-grid",rows=3,columns=3)
        c[3].pop("blocks")
        set_(3,"lead","每行3个，共3行，每格1 cm²。","3 per row, 3 rows; each square is 1 cm².")
        set_(3,"takeaway","数到9个单位格，面积9 cm²。","Count 9 unit squares: area 9 cm².")
        set_(4,"lead","边长4 cm的正方形面积是多少？教室地面用哪个面积单位？","Find the area of a square of side 4 cm. Which unit suits the classroom floor?")
        set_(4,"takeaway","数单位格，再选合适的面积单位。","Count unit squares, then choose a suitable unit.")
        c[5]["blocks"]=[b("理由","Why","地面通常较大，选m²较方便。","The floor is large, so m² is convenient."),
                        b("纠错","Check","面积单位写cm²，长度单位写cm。","Area uses cm²; length uses cm.")]
        set_(5,"takeaway","单位的平方表示面积，不是长度。","Square units measure area, not length.")
    elif i==2:
        set_(0,"takeaway","先统一长度单位，再求面积。","Use one length unit before finding area.")
        set_(1,"lead","单位格边长1 cm，恰好铺满且不重叠。","Unit squares have side 1 cm; cover exactly without overlap.")
        c[1]["formula"]=mul(4,3,12,"cm")
        set_(1,"takeaway","每行个数乘行数，就是单位格总数。","Squares per row times rows gives the total.")
        c[2]["formula"]=mul(5,3,15,"cm")
        set_(2,"takeaway","长方形面积 = 长 × 宽。","Rectangle area = length × width.")
        set_(3,"lead","边长4 cm，长和宽相等。","Side 4 cm; length and width are equal.")
        c[3]["formula"]=mul(4,4,16,"cm")
        set_(3,"takeaway","正方形面积 = 边长 × 边长。","Square area = side × side.")
        c[5]["formula"]=mul(6,4,24,"cm")
        set_(5,"lead","长乘宽，面积写平方单位。","Multiply length by width; use square units.")
        c.append(dict(layout="summary",purpose="recap",title=tr("面积公式与条件","Area rules and conditions"),
            formula=math("<mtable><mtr><mtd><mi>S</mi><mo>=</mo><mi>a</mi><mo>×</mo><mi>b</mi></mtd></mtr><mtr><mtd><mi>S</mi><mo>=</mo><msup><mi>a</mi><mn>2</mn></msup></mtd></mtr></mtable>"),
            blocks=[b("公式顺序","Formula order","上式：长方形；下式：正方形。","Top: rectangle; bottom: square."),
                    b("使用条件","Conditions","长、宽均为正，长度单位一致。","Positive lengths in the same unit.")],
            cue=tr("记住","Remember"),takeaway=tr("面积用平方单位，周长用长度单位。","Area uses square units; perimeter uses length units.")))
    else:
        set_(0,"takeaway","同一块面，换单位不改变实际面积。","Changing units leaves the physical area unchanged.")
        set_(1,"lead","1 dm = 10 cm，每行10格，共10行。","1 dm = 10 cm; 10 squares per row, 10 rows.")
        c[1]["blocks"]=[b("二维计数","Count in two directions","10 × 10 = 100个1 cm²小格。","10 × 10 = 100 squares of 1 cm².")]
        set_(1,"takeaway","长度进率10，面积进率100。","Length factor 10, area factor 100.")
        set_(2,"lead","1 m = 10 dm，沿两个方向各分10份。","1 m = 10 dm; split into 10 parts along each direction.")
        set_(2,"takeaway","相邻的这两个面积单位相差100倍。","These neighbouring area units differ by a factor of 100.")
        set_(3,"takeaway","大单位换小单位，数值乘100。","Larger to smaller unit: multiply the number by 100.")
        set_(5,"takeaway","单位变小，数值变大，实际面积不变。","Smaller unit, larger number, same physical area.")
        c.extend([
            dict(layout="concept",purpose="practice",title=tr("反向练习","Reverse conversion"),
                formula=math(measure(400,"cm")+"<mo>=</mo><mo>?</mo>"+u("dm")),
                lead=tr("从平方厘米换成平方分米。","Convert square centimetres to square decimetres."),
                cue=tr("独立试做","Try it"),takeaway=tr("想一想该乘还是除。","Decide whether to multiply or divide."),question_id="area-convert-reverse"),
            dict(layout="concept",purpose="answer",title=tr("答案：4 dm²","Answer: 4 dm²"),
                formula=math(measure(400,"cm")+"<mo>=</mo><mn>4</mn>"+u("dm")),
                blocks=[b("计算","Calculate","400 ÷ 100 = 4。","400 ÷ 100 = 4.")],
                cue=tr("核对答案","Check"),takeaway=tr("小单位换大单位，数值除以100。","Smaller to larger unit: divide the number by 100."),answer_to="area-convert-reverse"),
            dict(layout="summary",purpose="recap",title=tr("换算方向与进率","Direction and factors"),
                formula=math(measure(1,"m")+"<mo>=</mo>"+measure(100,"dm")+"<mo>=</mo>"+measure(10000,"cm")),
                blocks=[b("相邻单位","Adjacent units","大到小乘100，小到大除以100。","Larger to smaller: multiply by 100; reverse: divide by 100."),
                        b("跨级换算","Two steps","跨两级，100 × 100 = 10000。","Two steps: 100 × 100 = 10000.")],
                cue=tr("总结","Recap"),takeaway=tr("先确定单位方向，再确定跨了几级。","Check direction, then count the unit steps."))])
    if len(c)!=EXPECTED_PAGES[i]:
        raise ValueError("page count")
    return d

def preflight():
    import jsonschema
    from scripts.bundle import structural,mismatch_diagnostics
    from tools.catalog import load
    schema=json.loads((engine.SKILL/"assets/content.schema.json").read_text())
    topics={r["id"]:r for r in load()}
    assert 3*4==12 and 2*5==10 and 3*3==9 and 4*4==16 and 5*3==15 and 6*4==24
    assert 10**2==100 and 100**2==10000 and 400//100==4
    for topic in IDS:
        assert topics[topic]["source"]["url"]==SOURCE
        decks=[]
        with tempfile.TemporaryDirectory() as tmp:
            for lang in engine.LANGS:
                p=locate(topic)/lang/"xiaohongshu/content.json"
                d=revise(topic,json.loads(p.read_text()),lang)
                jsonschema.Draft202012Validator(schema).validate(d)
                decks.append(structural(d))
                candidate=Path(tmp)/f"{lang}.json"
                candidate.write_text(json.dumps(d,ensure_ascii=False),encoding="utf-8")
                engine.run(sys.executable,engine.SKILL/"scripts/communication.py",candidate)
        if decks[0]!=decks[1]:
            raise ValueError(topic+": "+json.dumps(mismatch_diagnostics(*decks,limit=100),ensure_ascii=False))
        print("PREFLIGHT PASS",topic,flush=True)

if __name__=="__main__":
    if sys.argv[1:]==["--preflight"]:
        preflight()
    else:
        engine.IDS,engine.EVIDENCE,engine.revise,engine.locate=IDS,EVIDENCE,revise,locate
        engine.main()
