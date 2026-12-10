#!/usr/bin/env python3
"""Batch 03: targeted bilingual transfer practice for ten previously reviewing lessons.

Use the existing six-edition renderer. Never promote publication or review flags.
"""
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

BASE = "d5e7c62d0df4a32185babaa22304a5ea2bc9a5f9"
PATCHES = json.loads(r'''{"PRI-G01-S2-C06-001":{"q":["转过来还是正方形吗？","Is it still a square?"],"ql":["左图和右图都有4条等长边。哪个是正方形？","Both shapes have 4 equal sides. Which is a square?"],"qt":["还要检查角。","Check the corners too."],"a":["左图是正方形","The left shape is a square"],"al":["左图的角都是直角；右图的角不全是直角。","The left corners are all right angles; the right corners are not."],"at":["转动不改变形状。","Turning does not change the shape."],"e":"A rotated square remains a square. The comparison rhombus has equal sides but no right angles; exact coordinate polygons are used.","scene":true},"PRI-G01-S2-C06-003":{"q":["短边拼搭的新发现","Another short-edge join"],"ql":["两块沿短边拼，直角顶点对齐，放在拼缝两侧。外形是什么？","Match short edges and right-angle corners; pieces lie on either side of the join. What shape?"],"qt":["试着描外轮廓。","Trace the outside."],"a":["拼成大三角形","A larger triangle"],"al":["相接短边的直角端处，两条外边连成一条直线。","At the matched right-angle corners, the outer edges form a straight line."],"at":["同样的边，接法不同，外形可能不同。","The same edges can make different shapes."],"e":"Two congruent right isosceles triangles with aligned legs and coincident right-angle vertices on opposite sides form a larger right isosceles triangle. The reversed endpoint matching can form a parallelogram."},"PRI-G02-S1-C02-001":{"q":["每组不一样多","Unequal groups"],"ql":["有3组，分别是2、3、4个。能用2×3表示总数吗？","3 groups contain 2, 3, 4 items. Does 2×3 give the total?"],"qt":["先检查每组数量。","Check the group sizes."],"a":["先连加","Add the groups"],"al":["2×3表示3组，每组2个，不是原来的总数。","2×3 means 3 groups of 2 here, not the original total."],"at":["不能把不同加数直接写成同加数乘法。","Unequal addends are not repeated equal groups."],"e":"2+3+4=9, not 2×3=6. Interpret each factor in this convention; no claim that 9 has no multiplication representation.","formula":"<math display=\"block\"><mtable><mtr><mtd><mrow><mn>2</mn><mo>+</mo><mn>3</mn><mo>+</mo><mn>4</mn><mo>=</mo><mn>9</mn></mrow></mtd></mtr><mtr><mtd><mrow><mn>2</mn><mo>×</mo><mn>3</mn><mo>=</mo><mn>6</mn></mrow></mtd></mtr></mtable></math>"},"PRI-G02-S1-C04-003":{"q":["角的边界","Angle boundaries"],"ql":["0°、90°、180°中，有锐角或钝角吗？","Are any of 0°, 90°, 180° acute or obtuse?"],"qt":["端点不能算在范围内。","Check the endpoints."],"a":["都不是","None of them"],"al":["0°不是锐角；90°是直角；180°是平角。","0° is not acute; 90° is right; 180° is straight."],"at":["锐角和钝角都不包括这些端点。","Acute and obtuse exclude these endpoints."],"e":"The intervals are 0°<θ<90° and 90°<θ<180°. All three endpoints are excluded; do not classify 0° as a positive angle."},"PRI-G02-S1-C05-001":{"q":["面向南，再看地图","Face south"],"ql":["面向南时，左手指哪边？若地图上方是东，右边是哪边？","Facing south, which way is left? On a map with east up, which way is right?"],"qt":["身体方向与地图分开看。","Check body and map separately."],"a":["身体左东，地图右南","Body-left east; map-right south"],"al":["面向南，左手指东。地图上东时，右边是南。","Facing south, left is east. With east up, map-right is south."],"at":["地图先看方向标，身体先看朝向。","Use the map arrow or body heading first."],"e":"Facing south, body-left is east. A north-reference map rotated to east-up has south on the right. Map orientation differs from body orientation."},"PRI-G02-S2-C06-001":{"q":["圆能怎样对折？","How can a circle fold?"],"ql":["沿过圆心的直线对折，能重合吗？不过圆心的直线呢？","Fold on a line through the centre. What about a line missing the centre?"],"qt":["比较两边能否完全重合。","Check exact matching."],"a":["圆心是关键","The centre matters"],"al":["过圆心的每条直线都是对称轴；不过圆心的直线都不是。","Every line through the centre is an axis; a line missing it is not."],"at":["圆有无数条对称轴。","A circle has infinitely many symmetry lines."],"e":"Reflection about any line through the circle centre preserves the circle; a line missing its centre changes the centre and cannot preserve it."},"PRI-G03-S2-C04-001":{"q":["不只取一份","Take more than one share"],"ql":["12颗糖平均分成4份，取3份。取了多少颗？","Split 12 sweets into 4 equal groups. Take 3 groups. How many?"],"qt":["先求每份，再求几份。","Find one group, then several."],"a":["取了9颗糖","Take 9 sweets"],"al":["取了全部的3/4。","This is 3/4 of the whole."],"at":["求多份：每份数量乘所取份数。","Multiply one share by the number taken."],"e":"For 12 indivisible sweets grouped into 4 equal integer groups, 3/4 gives 3 groups of 3=9. Preserve divisibility condition.","formula":"<math display=\"block\"><mtable><mtr><mtd><mrow><mn>12</mn><mo>÷</mo><mn>4</mn><mo>=</mo><mn>3</mn></mrow></mtd></mtr><mtr><mtd><mrow><mn>3</mn><mo>×</mo><mn>3</mn><mo>=</mo><mn>9</mn></mrow></mtd></mtr></mtable></math>"},"PRI-G03-S2-C06-002":{"q":["没有铺满怎么办？","What if a square is missing?"],"ql":["边长3 cm的正方形，铺了8个不重叠的1 cm²小格。铺满了吗？","A 3 cm square holds 8 non-overlapping 1 cm² squares. Is it fully covered?"],"qt":["检查是否有空隙。","Check for gaps."],"a":["还少一格","One square is missing"],"al":["只铺8格还少1格，面积是9 cm²。","8 squares leave 1 missing. Area is 9 cm²."],"at":["数面积单位要铺满，不重叠。","Count a full cover without overlaps."],"e":"Assume 8 distinct aligned unit squares placed without overlap inside the 3 cm square; 9 unit squares cover it. An incomplete cover is not its total area.","formula":"<math display=\"block\"><mrow><mn>3</mn><mo>×</mo><mn>3</mn><mo>=</mo><mn>9</mn></mrow></math>"},"PRI-G03-S2-C06-003":{"q":["周长和面积一样吗？","Perimeter or area?"],"ql":["长5 cm、宽2 cm的长方形：围一圈多长？铺满有多大？","A rectangle is 5 cm by 2 cm. How far around? How much area?"],"qt":["先分清边线和表面。","Distinguish boundary and surface."],"a":["周长14 cm，面积10 cm²","14 cm around; 10 cm² area"],"al":["周长量边线，面积量表面。","Perimeter measures the boundary; area measures the surface."],"at":["周长用长度单位，面积用平方单位。","Perimeter uses length units; area uses square units."],"e":"For a rectangle 5 cm by 2 cm, perimeter 14 cm and area 10 cm². Distinguish boundary length and covered surface.","formula":"<math display=\"block\"><mtable><mtr><mtd><mrow><mo>(</mo><mn>5</mn><mo>+</mo><mn>2</mn><mo>)</mo><mo>×</mo><mn>2</mn><mo>=</mo><mn>14</mn><mtext> cm</mtext></mrow></mtd></mtr><mtr><mtd><mrow><mn>5</mn><mo>×</mo><mn>2</mn><mo>=</mo><mn>10</mn><mtext> cm²</mtext></mrow></mtd></mtr></mtable></math>"},"PRI-G03-S2-C06-004":{"q":["混合单位怎么换？","Mixed area units"],"ql":["2 dm² 35 cm²，一共是多少cm²？","Convert 2 dm² 35 cm² into cm²."],"qt":["先统一成同一种单位。","Use the same unit first."],"a":["235 cm²","235 cm²"],"al":["先把平方分米换成平方厘米，再相加。","Convert square decimetres to square centimetres, then add."],"at":["统一单位后再相加。","Convert to one unit before adding."],"e":"2 dm² 35 cm² = 200 cm² + 35 cm² = 235 cm², since 1 dm²=100 cm².","formula":"<math display=\"block\"><mtable><mtr><mtd><mrow><mn>2</mn><mtext> dm²</mtext><mo>=</mo><mn>200</mn><mtext> cm²</mtext></mrow></mtd></mtr><mtr><mtd><mrow><mn>200</mn><mo>+</mo><mn>35</mn><mo>=</mo><mn>235</mn><mtext> cm²</mtext></mrow></mtd></mtr></mtable></math>"}}''')
IDS = list(PATCHES)
EVIDENCE = [PATCHES[i]["e"] for i in IDS]

def locate(topic):
    rows = [t for t in catalog_load() if t["id"] == topic]
    if topic not in PATCHES or len(rows) != 1:
        raise ValueError("unexpected topic")
    return note_dir(rows[0])

def shape_scene():
    # Equal side lengths within each polygon. Left adjacent vectors
    # (1,1),(1,-1) have dot product 0; right (2,1),(2,-1) have dot product 3.
    objects = []
    for name, vertices in (
        ("square", [(1,2),(2,3),(3,2),(2,1)]),
        ("rhombus", [(5,2),(7,3),(9,2),(7,1)]),
    ):
        ids = []
        for n,(x,y) in enumerate(vertices):
            key = f"{name}{n}"
            objects.append({"kind":"point","id":key,"x":x,"y":y,"style":"guide","label":False})
            ids.append(key)
        objects.append({"kind":"polygon","id":name,"points":ids,"style":"accent"})
    return {"bounds":[0,10,0,4],"axes":False,"objects":objects}

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    cards = d["cards"]
    patch = PATCHES[topic]
    index = 0 if lang == "zh-CN" else 1
    def t(field):
        return patch[field][index]
    qid = "depth-q1"
    if any(c.get("question_id")==qid or c.get("answer_to")==qid for c in cards):
        raise ValueError("revision already applied")
    q = {"layout":"concept","purpose":"practice","title":t("q"),"lead":t("ql"),
         "cue":("独立试做" if index==0 else "Try it"),"takeaway":t("qt"),"question_id":qid}
    a = {"layout":"concept","purpose":"answer","title":t("a"),"lead":t("al"),
         "cue":("检查" if index==0 else "Check"),"takeaway":t("at"),"answer_to":qid}
    if patch.get("formula"):
        a["formula"] = patch["formula"]
    if patch.get("scene"):
        for card in (q,a):
            card["layout"]="visual"
            card["figure_scene"]=shape_scene()
    # Retain the original examples and existing question/answer pairs.
    # Insert before concluding recap/action, or after the final answer.
    insert = len(cards)
    while insert and cards[insert-1].get("purpose") in ("recap","action"):
        insert -= 1
    cards[insert:insert] = [q,a]
    if topic == "PRI-G02-S1-C04-003":
        # A larger-than-right angle alone is not sufficient for obtuse.
        cards[4]["blocks"][0]["text"] = ("比90°大，比180°小，所以是钝角。" if index==0
            else "Larger than 90° but smaller than 180°: obtuse.")
    return d

def preflight(topic):
    import jsonschema
    decks = {}
    for lang in engine.LANGS:
        path = locate(topic)/lang/"xiaohongshu/content.json"
        original = subprocess.check_output(["git","show",BASE+":"+path.relative_to(ROOT).as_posix()],cwd=ROOT,text=True,encoding="utf-8")
        decks[lang] = revise(topic,json.loads(original),lang)
        jsonschema.Draft202012Validator(engine.load(engine.SKILL/"assets/content.schema.json")).validate(decks[lang])
    a,b = (structural(decks[lang]) for lang in engine.LANGS)
    if a != b:
        raise ValueError(mismatch_diagnostics(a,b))
    if conflicts(decks):
        raise ValueError("explicit semantic conflict")
    with tempfile.TemporaryDirectory() as tmp:
        for lang,deck in decks.items():
            path = Path(tmp)/(lang+".json")
            engine.dump(path,deck)
            engine.run(sys.executable,engine.SKILL/"scripts/communication.py",path)
    print("PREFLIGHT PASS",topic,flush=True)

if __name__ == "__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--preflight":
        preflight(sys.argv[2])
    else:
        engine.IDS,engine.EVIDENCE,engine.revise,engine.locate=IDS,EVIDENCE,revise,locate
        engine.main()
