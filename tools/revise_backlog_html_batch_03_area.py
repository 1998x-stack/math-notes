#!/usr/bin/env python3
"""Review five existing Grade Three geometry lessons, one topic at a time."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine

BASE = "69c60d2ce406d56aac4946983912cec02ac977e2"
IDS = ["PRI-G03-S2-C06-001", "PRI-G03-S2-C06-002", "PRI-G03-S2-C06-003",
       "PRI-G03-S2-C06-004", "PRI-G03-S2-C07-002"]
EVIDENCE = [
    "Area measures a planar region or a specified surface. Fair counting requires congruent unit squares covering the region without gaps or overlapping interiors. Cut-and-rearrange preserves area when all pieces are retained without overlap. A worked comparison demonstrates this distinction.",
    "Define each square unit by its side length. Use measurable paper/floor constructions instead of equating variable palm or tile sizes to exact units. Explicitly mark the diagram as not actual size; retain the computation and unit-selection task.",
    "Tie the grid's rows and columns to the multiplication factors consistently with the rendered SVG. Specify the square side in the worked example. Lengths must be positive, in the same unit; the formula is for rectangles, not arbitrary shapes.",
    "Changing units preserves the physical area; adjacent cm/dm/m area units differ by 100 because both dimensions have a factor of 10. The half-grid is explicitly a half, not a full 100-square picture. Add reverse conversion and a two-step conversion recap.",
    "Separate the perimeter of the rectangular boundary from the enclosed planar region. Require positive side lengths in the same unit for the formulas. Verify both counterexample directions: equal perimeter need not give equal area; equal area need not give equal perimeter."
]

def locate(topic):
    paths = list((ROOT / "notes/primary/g03").glob("*/" + topic))
    if topic not in IDS or len(paths) != 1:
        raise ValueError("expected one selected topic directory")
    return paths[0]

def unit(u):
    return f"<msup><mtext>{u}</mtext><mn>2</mn></msup>"

def equality(a,u,b,v):
    return f'<math display="block"><mn>{a}</mn>{unit(u)}<mo>=</mo><mn>{b}</mn>{unit(v)}</math>'

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    def tr(zh,en):
        return zh if lang == "zh-CN" else en
    def put(i,k,zh,en):
        c[i][k] = tr(zh,en)
    def block(i,j,zh,en):
        c[i]["blocks"][j]["text"] = tr(zh,en)
    def expect(purposes):
        if [x["purpose"] for x in c] != purposes.split():
            raise ValueError("unexpected original deck; review again")
    if topic == IDS[0]:
        expect("hook explain example practice answer recap")
        # Consolidate PR #46: distinguish area and perimeter; avoid the tiny cover grid label.
        c[0].pop("figure_spec", None)
        c[0].pop("figure", None)
        c[0].pop("caption", None)
        put(0,"lead","面积看面，周长看边。","Area measures the surface; perimeter measures the boundary.")
        put(1,"lead","平面图形或物体某个表面的大小，叫作面积。",
            "Area measures a flat region or a specified surface.")
        put(1,"takeaway","完全覆盖且有多余时，面积更大。",
            "Complete coverage with extra area shows which is larger.")
        # The diagram already labels the product. Keep a short title and no competing MathML row.
        c[2].pop("formula", None)
        put(2,"title","数单位格","Count squares")
        put(2,"lead","铺满不重叠：3行，每行4格。",
            "Cover without overlaps: 3 rows of 4.")
        put(2,"takeaway","3 × 4 = 12个面积单位。",
            "3 × 4 = 12 square units.")
        c.insert(3, dict(layout="concept",purpose="explain",
            title=tr("剪拼不改变面积","Rearrange, same area"),
            lead=tr("把长方形剪成两块，再拼成新图形。","Cut a rectangle into two pieces, then rearrange."),
            blocks=[dict(title=tr("条件","Condition"),
                         text=tr("所有小块都保留，不重叠、不留缝。",
                                 "Keep every piece; no overlaps or gaps.")),
                    dict(title=tr("结论","Result"),
                         text=tr("形状可能变了，但面积没有变。",
                                 "The shape may change, but its area does not."))],
            cue=tr("想一想","Think"),takeaway=tr("面积看面的大小，不看外形。",
                                               "Area measures size, not the outline.")))
        put(6,"lead","比较时统一面积单位；数格时铺满、不重叠、不留缝。",
            "Use the same area unit; cover without overlaps or gaps.")
        put(6,"takeaway","同样大的方格，才能公平比较。",
            "Equal unit squares make comparison fair.")
    elif topic == IDS[1]:
        expect("hook explain explain example practice answer recap")
        put(1,"caption","边长1 cm的示意图，不是实际大小。",
            "Side 1 cm; diagram not actual size.")
        put(2,"lead","在纸上画边长1 dm的正方形；在地面量出边长1 m的正方形。",
            "Draw a square of side 1 dm; mark a square of side 1 m on the floor.")
        put(2,"takeaway","分别用尺和卷尺，感受单位的实际大小。",
            "Use a ruler and tape to explore actual sizes.")
        block(3,0,"边长统一用厘米，面积就用cm²。",
              "Both lengths are in cm, so area is in cm².")
        block(5,0,"地面用m²更方便；小图形可用cm²。",
              "Use m² for the floor and cm² for small shapes.")
        block(6,1,"实际量一量，再找接近1 cm²、1 dm²、1 m²的面。",
              "Measure first; find surfaces near 1 cm², 1 dm², 1 m².")
    elif topic == IDS[2]:
        expect("hook explain example example practice answer")
        put(0,"takeaway","长方形面积 = 长 × 宽。",
            "Rectangle area = length × width.")
        # The preset SVG displays rows x columns; use the same factor order
        # in the adjacent MathML, then explicitly use commutativity.
        c[1]["formula"] = engine.eq("3","×","4","=","12")
        put(1,"takeaway","行数乘每行格数，或交换两个因数。",
            "Rows times squares per row, or swap the factors.")
        c[2]["formula"] = engine.eq("3","×","5","=","15")
        put(2,"lead","长5厘米，宽3厘米。也可交换因数。",
            "Length 5 cm, width 3 cm. The factors can swap.")
        put(3,"lead","正方形边长4厘米，长和宽相等。",
            "A square of side 4 cm has equal length and width.")
        c[5]["formula"] = engine.eq("4","×","6","=","24")
        put(5,"lead","4 × 6 = 24，所以面积是24平方厘米。",
            "4 × 6 = 24, so area is 24 square centimetres.")
        c.append(dict(layout="summary",purpose="recap",
            title=tr("用公式前先检查","Before using the formula"),
            blocks=[dict(title=tr("形状","Shape"),
                         text=tr("长乘宽用于长方形，正方形是特殊长方形。",
                                 "Length times width is for rectangles, including squares.")),
                    dict(title=tr("单位","Units"),
                         text=tr("边长为正；先统一长度单位。",
                                 "Positive side lengths; use the same length unit."))],
            cue=tr("自查","Check"),takeaway=tr("计算后写平方单位。",
                                              "Use square units for the area.")))
    elif topic == IDS[3]:
        expect("hook explain explain example practice answer")
        put(0,"takeaway","换单位，实际面积不变；数值随单位改变。",
            "The area stays the same; its numerical value changes.")
        put(1,"lead","边长1 dm = 10 cm；每行10格，共10行。",
            "Side 1 dm = 10 cm; 10 squares per row, 10 rows.")
        put(1,"takeaway","相邻这两种面积单位的进率是100。",
            "The conversion factor for these two units is 100.")
        c.insert(2,dict(layout="visual",purpose="explain",
            title=tr("只看正方形的一半","Half of the square"),
            lead=tr("把整个正方形分成上下两半，每半5行。",
                    "Split the square in half, with 5 rows in each half."),
            figure_spec=dict(kind="area-grid",rows=5,columns=10),
            caption=tr("上半部分：每格1 cm²。","Top half: each square is 1 cm²."),
            cue=tr("数单位格","Count squares"),
            takeaway=tr("上下相同：50 + 50 = 100格。","Equal halves: 50 + 50 = 100 squares.")))
        # The full three-term MathML chain exceeds the real phone card width.
        # Keep the short dimensional equality; existing lead/blocks explain the factor.
        c[4]["formula"] = equality(2,"dm",200,"cm")
        c[6]["formula"] = equality(3,"dm",300,"cm")
        put(6,"takeaway","cm²、dm²、m²相邻换算：大换小乘100。",
            "For cm², dm², m²: larger to next smaller, multiply by 100.")
        c += [
            dict(layout="concept",purpose="practice",question_id=topic+"-reverse",
                 title=tr("反向换算","Convert back"),
                 lead=tr("把600 cm²换成dm²。","Convert 600 cm² to dm²."),
                 formula=equality(600,"cm","?","dm").replace("<mn>?</mn>","<mo>?</mo>"),
                 cue=tr("独立试做","Try yourself"),
                 takeaway=tr("小单位换大单位，想想除以多少。",
                             "Smaller to larger: what should you divide by?")),
            dict(layout="concept",purpose="answer",answer_to=topic+"-reverse",
                 title=tr("答案：6 dm²","Answer: 6 dm²"),
                 formula=equality(600,"cm",6,"dm"),
                 lead=tr("600 ÷ 100 = 6。","600 ÷ 100 = 6."),
                 blocks=[dict(title=tr("跨两级","Two steps"),
                     text=tr("1 m² = 100 dm² = 10000 cm²。",
                             "1 m² = 100 dm² = 10000 cm²."))],
                 cue=tr("核对答案","Check answer"),
                 takeaway=tr("相邻大换小乘100，小换大除100。",
                             "Adjacent units: multiply by 100 or divide by 100."))
        ]
    elif topic == IDS[4]:
        expect("hook explain explain explain example practice answer")
        # Keep the geometric conditions while giving the diagram and formula enough room.
        put(1,"title","长方形周长","Perimeter")
        put(1,"lead","边长a、b均为正，单位相同。",
            "Sides a, b: positive, same unit.")
        put(1,"takeaway","四边长度之和。",
            "Sum of all four sides.")
        put(2,"lead","长方形内部的大小是面积S，用平方单位。",
            "Area S measures the inside of the rectangle; use square units.")
        put(2,"takeaway","长方形面积 = 长 × 宽。",
            "Rectangle area = length × width.")
        c.insert(4,dict(layout="concept",purpose="explain",
            title=tr("面积相同，周长不同","Same area, different perimeter"),
            lead=tr("两个长方形面积均为12 cm²。",
                    "Both rectangles have area 12 cm²."),
            blocks=[dict(title="3 cm × 4 cm",text=tr("周长14 cm。","Perimeter 14 cm.")),
                    dict(title="2 cm × 6 cm",text=tr("周长16 cm。","Perimeter 16 cm."))],
            cue=tr("看反例","Counterexample"),
            takeaway=tr("面积相同，也不能推出周长相同。",
                        "Equal area does not imply equal perimeter.")))
        put(7,"takeaway","周长20 cm；面积24 cm²。不能混用单位。",
            "Perimeter 20 cm; area 24 cm². Do not mix the units.")
    else:
        raise ValueError(topic)
    return d

def preflight(topic):
    import jsonschema
    from scripts.bundle import structural, mismatch_diagnostics
    schema = json.loads((engine.SKILL/"assets/content.schema.json").read_text())
    # Arithmetic and counterexamples independently checked.
    assert 3*4 == 12 and 2*5 == 10 and 3*3 == 9 and 4*4 == 16
    assert 3*5 == 15 and 4*6 == 24 and 5*10*2 == 100
    assert 10**2 == 100 and 100**2 == 10000 and 600//100 == 6
    assert 2*(5+3) == 2*(4+4) == 16 and 5*3 != 4*4
    assert 3*4 == 2*6 == 12 and 2*(3+4) == 14 and 2*(2+6) == 16
    decks = []
    with tempfile.TemporaryDirectory() as tmp:
        for lang in engine.LANGS:
            path = locate(topic)/lang/"xiaohongshu/content.json"
            original = subprocess.check_output(["git","show",BASE+":"+path.relative_to(ROOT).as_posix()],
                                               cwd=ROOT,text=True,encoding="utf-8")
            deck = revise(topic,json.loads(original),lang)
            jsonschema.Draft202012Validator(schema).validate(deck)
            target = Path(tmp)/f"{lang}.json"
            target.write_text(json.dumps(deck,ensure_ascii=False),encoding="utf-8")
            engine.run(sys.executable,engine.SKILL/"scripts/communication.py",target)
            decks.append(structural(deck))
    if decks[0] != decks[1]:
        raise ValueError(mismatch_diagnostics(*decks))
    print("PREFLIGHT PASS",topic,flush=True)

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--preflight":
        if sys.argv[2] not in IDS:
            raise SystemExit("not a selected topic")
        preflight(sys.argv[2])
    else:
        engine.IDS,engine.EVIDENCE,engine.revise,engine.locate = IDS,EVIDENCE,revise,locate
        engine.main()
