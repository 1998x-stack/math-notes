#!/usr/bin/env python3
"""Third-pass teaching revisions. Stage and render six editions via the existing engine."""
import copy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine

IDS = ["PRI-G03-S1-C02-001", "PRI-G03-S1-C02-003",
       "PRI-G03-S1-C03-001", "PRI-G03-S1-C04-001",
       "PRI-G03-S1-C04-002", "PRI-G02-S2-C06-002"]
EVIDENCE = [
    "Add a regrouping example 400×3=1200; twelve hundreds make one thousand and two hundreds.",
    "Display aligned multiplication digits and carries; 486×3=1458, write 4 in hundreds and carry 1 to thousands.",
    "Cover both century branches explicitly: 1900 is common and 2000 is leap; 2023 is common.",
    "Show aligned long division for 52÷4 and the complete inverse check for 42÷4=10 remainder 2.",
    "Distinguish internal and trailing quotient zeros, leading zeros, and the regrouped partial dividend; 408÷4=102, 128÷4=32.",
    "Use age-appropriate axis-free congruent shapes, corresponding segments and a fixed rotation centre; no coordinate transformation formula."
]

def locate(topic):
    grade = "g03" if topic.startswith("PRI-G03-") else "g02"
    dirs = list((ROOT/"notes/primary"/grade).glob("*/"+topic))
    if len(dirs) != 1:
        raise ValueError("expected one topic")
    return dirs[0]

def eq(*tokens):
    return engine.eq(*tokens)

def table(*rows):
    def cell(x):
        tag = "mn" if x.isdigit() else ("mo" if x in ("×", "−", "⟌", "―") else "mtext")
        return f"<mtd><{tag}>{x}</{tag}></mtd>"
    if len(set(map(len, rows))) != 1:
        raise ValueError("misaligned columns")
    return '<math display="block"><mtable>' + ''.join(
        '<mtr>'+''.join(map(cell, row))+'</mtr>' for row in rows
    ) + '</mtable></math>'

def scene(rotation):
    # A non-symmetric triangle: preserve each corresponding distance.
    src = [(0,0),(3,0),(0,2)] if rotation else [(0,0),(2,0),(0,2)]
    dst = [(-y,x) for x,y in src] if rotation else [(x+4,y) for x,y in src]
    objects = []
    for prefix, pts, style in (("A",src,"accent"),("B",dst,"secondary")):
        for i,(x,y) in enumerate(pts):
            objects.append(dict(kind="point",id=prefix+str(i),x=x,y=y,style=style,label=False))
        objects.append(dict(kind="polygon",id=prefix+"P",points=[prefix+str(i) for i in range(3)],style=style))
    if rotation:
        objects.append(dict(kind="point",id="O",x=0,y=0,style="guide",label=False))
        objects.append(dict(kind="right-angle",id="R",points=["A1","O","B1"],style="guide"))
    else:
        for i in (1,2):
            objects.append(dict(kind="segment",id="S"+str(i),points=["A"+str(i),"B"+str(i)],style="guide"))
    return dict(bounds=[-3,4,-1,4] if rotation else [-1,7,-1,3],axes=False,objects=objects)

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    def tr(a,b): return a if zh else b
    def s(i,k,a,b): c[i][k] = tr(a,b)
    def b(i,j,a,z): c[i]["blocks"][j]["text"] = tr(a,z)
    def extra(title, lead, formula, label, body, cue, takeaway):
        return dict(layout="concept",purpose="explain",title=tr(*title),
                    lead=tr(*lead),formula=formula,
                    blocks=[dict(title=tr(*label),text=tr(*body))],
                    cue=tr(*cue),takeaway=tr(*takeaway))
    if topic == IDS[0]:
        if len(c)!=5: raise ValueError("unexpected base")
        c.insert(3,extra(("积跨到千位","Regroup into thousands"),
            ("400是4个百。","400 is 4 hundreds."),eq("400","×","3","=","1200"),
            ("按百计数","Count hundreds"),("4个百乘3是12个百，等于1个千和2个百。","4 hundreds times 3 is 12 hundreds: 1 thousand and 2 hundreds."),
            ("还原位值","Regroup"),("积不一定还是三位数。","The product can have four digits.")))
    elif topic == IDS[1]:
        if len(c)!=7: raise ValueError("unexpected base")
        # Keep the existing worked example. DOM export found a block overflow
        # when the full-height table and two explanatory blocks shared one card.
        b(4,0,"6×3=18，写8进1；8×3+1=25，写5进2；4×3+2=14，百位写4、千位写1。",
          "6×3=18, write 8 carry 1; 8×3+1=25, write 5 carry 2; 4×3+2=14, write 4 in hundreds and 1 in thousands.")
        c.insert(3,dict(layout="concept",purpose="explain",
            title=tr("竖式：249×4","Column form: 249×4"),
            lead=tr("数位对齐，进位数写在下一位上方。","Align places; write carries above the next place."),
            formula=table((" "," ","1","3"," "),
                (" "," ","2","4","9"),("×"," "," "," ","4"),
                (" "," ","―","―","―"),(" "," ","9","9","6")),
            cue=tr("看进位","Carries"),takeaway=tr("十位进1到百位，个位进3到十位。","Carry 1 to hundreds and 3 to tens.")))
    elif topic == IDS[2]:
        if len(c)!=7: raise ValueError("unexpected base")
        c.insert(5,extra(("两种平年与闰年","Other calendar cases"),
            ("2023不是整百年，不能被4整除。","2023 is not a century year and is not divisible by 4."),
            eq("2000","÷","400","=","5"),("整百年正例","Century example"),
            ("2023年是平年；2000年能被400整除，是闰年，二月29天。","2023 is common; 2000 is divisible by 400 and is leap, with 29 days in February."),
            ("对照规则","Compare"),("整百年能被400整除才是闰年。","A century year is leap only if divisible by 400.")))
    elif topic == IDS[3]:
        if len(c)!=6: raise ValueError("unexpected base")
        s(2,"takeaway","余数小于4；验算4×13=52。","Remainder below 4; check 4×13=52.")
        s(4,"takeaway","验算4×10+2=42，且0≤2<4。","Check 4×10+2=42 and 0≤2<4.")
        b(5,1,"除数不能为0；商开始后，当前部分不够商时，这一位写0；余数非负且小于除数。",
          "Divisor cannot be 0; after the quotient starts, write 0 when the current partial dividend is too small; remainder is nonnegative and below the divisor.")
        # A separate card avoids mixing a tall array with two prose blocks.
        c.insert(3,dict(layout="concept",purpose="explain",
            title=tr("竖式：52÷4","Long division: 52÷4"),
            lead=tr("商的十位和个位对齐。","Align the quotient digits."),
            formula=table((" "," ","1","3"),("4","⟌","5","2"),
                (" "," ","4"," "),(" "," ","―"," "),(" "," ","1","2"),
                (" "," ","1","2"),(" "," ","―","―"),(" "," "," ","0")),
            cue=tr("看余数","Remainder"),takeaway=tr("余数是0，商是13。","Remainder 0, quotient 13.")))
    elif topic == IDS[4]:
        if len(c)!=6: raise ValueError("unexpected base")
        s(0,"lead","从高位除起；商开始后，要写需要占位的0。","Start at the highest place; write the needed 0 placeholders after the quotient starts.")
        s(1,"title","首位不够商：128÷4","First digit too small: 128÷4")
        c[1]["formula"]=eq("128","÷","4","=","32")
        b(1,0,"百位1不够商，就看12个十；12÷4=3，商3写在十位；8÷4=2。",
          "1 hundred is too small; use 12 tens. 12÷4=3, put 3 in tens; 8÷4=2.")
        b(1,1,"首位不够时不写前导0；商开始后，每一位都要写。","Omit the leading 0; after the quotient starts, write every remaining place.")
        s(3,"takeaway","商开始后，当前部分不够商时就写0。","After the quotient starts, write 0 when the current partial dividend is too small.")
        c.insert(4,extra(("商中间也会有0","0 inside the quotient"),
            ("408÷4：按百、十、个位计算。","408÷4: work through hundreds, tens and ones."),
            eq("408","÷","4","=","102"),("按位算","By place"),
            ("4÷4=1；0÷4=0；8÷4=2。十位的0不能省略。","4÷4=1; 0÷4=0; 8÷4=2. Do not omit the 0 in the tens place."),
            ("看占位","Keep the zero"),("当前部分包含上一位的余数。","The current partial dividend includes the previous remainder.")))
    elif topic == IDS[5]:
        if len(c)!=6: raise ValueError("unexpected base")
        for i,rot in ((1,False),(2,True)):
            if c[i].get("figure_spec",{}).get("kind")!="geometry-transform":
                raise ValueError("unexpected figure")
            del c[i]["figure_spec"]
            c[i]["figure_scene"]=scene(rot)
            # The SVG fills a visual card: keep the explanation in lead/takeaway,
            # not in a competing prose block (English overflowed on mobile).
            c[i].pop("blocks",None)
        s(1,"takeaway","对应点向同一方向移动相同距离，形状、大小、朝向不变。","Corresponding points move equally in the same direction; shape, size and orientation stay unchanged.")
        s(2,"takeaway","以两个三角形的共同顶点为固定中心旋转，形状、大小不变。","Rotate about the triangles' shared vertex as the fixed centre; shape and size stay unchanged.")
    else: raise ValueError(topic)
    return d

def preflight_all():
    """Check every planned deck before any expensive export or branch mutation."""
    import json
    import jsonschema
    from scripts.bundle import structural, mismatch_diagnostics
    schema = json.loads((ROOT/".pi/skills/math-note-design/assets/content.schema.json").read_text(encoding="utf-8"))
    for topic in IDS:
        decks = {}
        for lang in ("zh-CN", "en"):
            source = locate(topic)/lang/"xiaohongshu/content.json"
            decks[lang] = revise(topic, json.loads(source.read_text(encoding="utf-8")), lang)
            jsonschema.Draft202012Validator(schema).validate(decks[lang])
        left, right = (structural(decks[lang]) for lang in ("zh-CN", "en"))
        if left != right:
            raise ValueError(f"{topic}: " + json.dumps(mismatch_diagnostics(left, right), ensure_ascii=False))
        print(f"PRE-FLIGHT PASS: {topic}", flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["--preflight-all"]:
        preflight_all()
    else:
        engine.IDS,engine.EVIDENCE,engine.revise,engine.locate = IDS,EVIDENCE,revise,locate
        engine.main()
