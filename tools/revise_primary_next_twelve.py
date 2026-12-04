#!/usr/bin/env python3
"""Explicit editorial repair of the next twelve existing Grade One topics.
Run from a clean checkout, with the production controller stopped.
Default: render to temporary storage only. --apply installs all six editions
after successful validation; commit each topic separately.
"""
import argparse, copy, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/".pi/skills/math-note-design"
sys.path.insert(0,str(ROOT))
from scripts.bundle import structural, mismatch_diagnostics
LANGS=("zh-CN","en")
PLATFORMS=("xiaohongshu","douyin","wechat")
IDS=["PRI-G01-"+s for s in ["S1-C03-002","S1-C03-003","S1-C03-004","S1-C04-002","S1-C05-001","S2-C02-001","S2-C02-002","S2-C02-003","S2-C02-004","S2-C04-003","S2-C05-001","S2-C05-002"]]
EVIDENCE=["Cube: distinguish six congruent square faces from three visible projected faces; net shows six.","Cylinder: congruent circular bases project as ellipses; rolling is possible on curved side, perpendicular to axis; sliding/tipping possible.","Sphere: distinguish 3D solid and circular silhouette; rolling on level surface, not a guarantee of motion.","Counting order: one connected arrow chain, later numbers larger when counting upwards; equal numbers use =; point faces smaller, open side larger.","Make ten: 9+6=10+5=15; 8+5=10+3=13; 7+6=10+3=13. Counters use distinct circles and squares; the first two rows hold ten, the last row holds the remainder.","Counting: 19+1=20, 99+1=100; 58 through 62 are five successive numbers; 100 is three digits.","Place-value counters: 23=20+3, 32=30+2, 100=1 hundred, 45=40+5.","Hundred chart convention: 1–10 on first row; right +1, down +10, diagonals +11/+9 only if the actual adjacent cell exists; row-end multiples of ten have different tens digits.","Two-digit comparison only: compare tens then ones; 100 is outside two-digit scope; equal numbers require =.","Money: same-unit operations; 1 yuan 2 jiao minus 5 jiao equals 7 jiao, 1 yuan 5 jiao plus 6 jiao equals 2 yuan 1 jiao.","Carry: align tens and ones, write ones remainder, carry one ten; 38+27=65; 46+38=84; 57+29=86; 100 may require hundreds.","Borrow: regroup one ten as ten ones, not change total; 52−27=25; 43−18=25; require nonnegative difference for this lesson."]

def grid(rows):
    def cell(x):
        if str(x).isdigit(): return '<mn>'+str(x)+'</mn>'
        return '<mtext>'+str(x)+'</mtext>'
    return '<math display="block"><mtable>'+''.join('<mtr>'+''.join('<mtd>'+cell(x)+'</mtd>' for x in row)+'</mtr>' for row in rows)+'</mtable></math>'
def revise(topic,deck,lang):
    d=copy.deepcopy(deck); c=d["cards"]; n=IDS.index(topic)
    def tr(zh,en): return zh if lang=="zh-CN" else en
    def s(i,k,zh,en): c[i][k]=tr(zh,en)
    def b(i,j,zh,en): c[i]["blocks"][j]["text"]=tr(zh,en)
    def visual(i,name,zh,en,keep=0):
        c[i]["layout"]="visual"; c[i]["figure"]=name
        c[i]["caption"]=tr(zh,en)
        c[i].pop("formula",None)
        if "blocks" in c[i]: c[i]["blocks"]=c[i]["blocks"][:keep]
        if not c[i].get("blocks"): c[i].pop("blocks",None)
    if n==0:
        visual(1,"cube","图中可见3个面，其余面被挡住。","3 faces are visible; the others are hidden.")
        s(1,"lead","正方体有6个同样大的正方形面。","A cube has 6 equal square faces.")
        visual(2,"cube-net","展开图显示全部6个面。","The net shows all 6 faces.")
        s(2,"lead","展开后逐个数面。","Unfold and count each face.")
        s(2,"takeaway","展开图不是立体中同时看见的面。","A net is not a simultaneous view of the solid.")
    elif n==1:
        visual(1,"cylinder","圆形底面在图中投影成椭圆。","Circular bases appear elliptical in this view.")
        s(1,"lead","上下2个底面是同样大的圆。","The 2 bases are equal circles.")
        s(3,"lead","把罐子横放，让曲面贴桌。","Lay the tin on its curved side.")
        b(3,0,"沿垂直于圆柱轴线的方向轻推。","Push gently across the cylinder's axis.")
        b(3,1,"可能滚动，也可能滑动。","It may roll or slide.")
        s(3,"takeaway","横放的圆柱可以向两侧滚动。","A cylinder on its side can roll sideways.")
        b(5,0,"曲面贴桌时，沿垂直于轴线的方向推，圆柱可以滚动。","On its curved side, a cylinder can roll when pushed across its axis.")
    elif n==2:
        visual(1,"sphere","圆形轮廓不是一个平面圆。","The circular outline is not a flat circle.")
        s(1,"lead","球是立体图形，表面是曲面。","A sphere is a solid with a curved surface.")
        s(1,"takeaway","从各个方向看，球的轮廓都是圆。","From every direction, the sphere has a circular outline.")
        s(3,"lead","哪种立体物体从各方向看轮廓都是圆？","Which solid has a circular outline from every direction?")
        b(3,0,"皮球（  ）  正方体积木（  ）","Ball (  )   Cube block (  )")
        b(4,1,"球没有平面和尖角；正方体有平面和尖角。","A sphere has no flat faces or corners; a cube has both.")
    elif n==3:
        c[1]["formula"]='<math><mrow><mn>10</mn><mo>→</mo><mn>11</mn><mo>→</mo><mn>12</mn><mo>→</mo><mn>13</mn></mrow></math>'
        s(1,"lead","从左到右，从小到大。","Left to right, smallest to greatest.")
        b(1,0,"按顺序读10、11、12、13。","Read in order: 10, 11, 12, 13.")
        s(2,"takeaway","开口朝大数，尖头朝小数。","Open end faces larger; point faces smaller.")
        s(4,"lead","17 □ 14；9 □ 12；13 □ 13。","17 □ 14; 9 □ 12; 13 □ 13.")
        s(5,"lead","17>14，9<12，13=13。","17>14, 9<12, 13=13.")
        c[5]["formula"]='<math><mrow><mn>17</mn><mo>&gt;</mo><mn>14</mn><mo>,</mo><mn>9</mn><mo>&lt;</mo><mn>12</mn><mo>,</mo><mn>13</mn><mo>=</mo><mn>13</mn></mrow></math>'
        b(5,1,"尖头朝小数；相等用=。","Point faces smaller; use = when equal.")
    elif n==4:
        for i,a,k,r in ((1,9,1,5),(2,8,2,3),(4,7,3,3)):
            c[i]["blocks"][0]["math"]=grid([["●"]*5,["●"]*(a-5)+["■"]*k,["■"]*r+["　"]*(5-r)])
            b(i,0,f"圆点是原来的{a}；方块先补{k}，再加{r}。",f"Circles: original {a}; squares: add {k}, then {r}.")
        s(3,"takeaway","先想7还差多少到10。","First ask how much 7 needs to reach 10.")
    elif n==5:
        s(0,"lead","一个一个数，也可以十个十个数。","Count by ones or by tens.")
        s(1,"lead","19再添1，把满十的个位换成1个十。","19 plus 1: regroup ten ones as 1 ten.")
        visual(4,"sticks-100","10捆，每捆10根，共100根。","10 bundles of 10 sticks make 100.")
        s(4,"lead","99再添1，满十再换一百。","99 plus 1: regroup to make a hundred.")
        s(4,"takeaway","10个一换1个十；10个十换1个百。","Exchange 10 ones for 1 ten; 10 tens for 1 hundred.")
    elif n==6:
        visual(1,"place-value-23","十位2，个位3。","Tens: 2; ones: 3.")
        s(1,"lead","两位数的十位在个位左边。","In a two-digit number, tens are left of ones.")
        visual(2,"sticks-23","2捆十根和3根，共23根。","2 bundles of ten and 3 loose sticks make 23.")
        s(2,"lead","数一数：2个十和3个一。","Count: 2 tens and 3 ones.")
        visual(4,"place-value-100","百位1，十位0，个位0。","Hundreds: 1; tens: 0; ones: 0.")
        s(4,"lead","10个十就是1个百。","10 tens make 1 hundred.")
        visual(6,"place-value-45","十位4，个位5。","Tens: 4; ones: 5.")
    elif n==7:
        s(0,"takeaway","向右加1，向下加10；先确认邻格存在。","Right adds 1, down adds 10; check the neighbouring cell exists.")
        c[1]["formula"]=grid([[18,19,20],[28,29,30],[38,39,40]])
        s(1,"lead","百数表从1开始，每行10格。","The chart starts at 1, with 10 cells per row.")
        c[1]["blocks"]=[{"title":tr("观察","Observe"),"text":tr("行末20的十位不同；19、29、39的个位相同。","At row end, 20 has different tens; 19, 29, 39 have the same ones.")}]
        s(1,"takeaway","同一行向右加1；同一列向下加10。","Within a row, right adds 1; down a column adds 10.")
        s(3,"takeaway","不能跨行接到另一边；只找真实相邻格。","Do not wrap across row ends; use actual neighbouring cells.")
    elif n==8:
        s(0,"lead","比较两位数：先十位，再个位。","For two-digit numbers: tens first, then ones.")
        c[1]["blocks"][0]["math"]=grid([[4,5],[3,8]])
        b(1,0,"左列是十位，4比3大；所以45更大。","Left column is tens; 4 exceeds 3, so 45 is greater.")
        s(3,"lead","63 □ 58；另比56 □ 56。","63 □ 58; also compare 56 □ 56.")
        c[3]["formula"]='<math><mrow><mn>63</mn><mo>□</mo><mn>58</mn><mo>,</mo><mn>56</mn><mo>□</mo><mn>56</mn></mrow></math>'
        c[4]["formula"]='<math><mrow><mn>63</mn><mo>&gt;</mo><mn>58</mn><mo>,</mo><mn>56</mn><mo>=</mo><mn>56</mn></mrow></math>'
        s(4,"takeaway","十位、个位都相同，就用等号。","If both digits match, use the equals sign.")
    elif n==9:
        d["title"]=tr("人民币简单加减","Simple RMB addition and subtraction")
        d["goal"]=tr("会统一元、角单位，计算简单的加减法。","Use common yuan or jiao units for simple addition and subtraction.")
        s(0,"title","人民币简单加减","Simple RMB sums")
        s(0,"lead","同单位直接算；不同单位先换成同一单位。","Calculate with matching units; convert first if they differ.")
        s(1,"title","同单位，直接算","Same unit: calculate")
        s(1,"takeaway","单位相同，数字可以直接加减。","With matching units, add or subtract the numbers.")
        card=copy.deepcopy(c[3])
        card.update(title=tr("例题：统一单位再减","Example: convert, then subtract"),lead=tr("1元2角减5角，先把1元2角换成12角。","1 yuan 2 jiao minus 5 jiao: convert 1 yuan 2 jiao to 12 jiao."),formula='<math><mrow><mn>12</mn><mtext>'+tr("角"," jiao")+'</mtext><mo>−</mo><mn>5</mn><mtext>'+tr("角"," jiao")+'</mtext><mo>=</mo><mn>7</mn><mtext>'+tr("角"," jiao")+'</mtext></mrow></math>',blocks=[{"title":tr("检查","Check"),"text":tr("7角加5角等于12角。","7 jiao plus 5 jiao equals 12 jiao.")}],cue=tr("先统一单位","Match units first"),takeaway=tr("减法也要先统一单位。","Subtraction also needs matching units."))
        c.insert(4,card)
    elif n==10:
        s(0,"lead","个位相加满十，向十位进1。","When ones total ten or more, carry 1 ten.")
        c[2]["layout"]="concept"
        c[2]["formula"]=grid([["　",4,6],["＋",3,8],["＝",8,4]])
        c[2]["blocks"]=[{"title":tr("计算","Calculate"),"text":tr("6+8=14，写4进1。4+3+1=8。","6+8=14: write 4, carry 1. 4+3+1=8.")}]
        s(2,"lead","相同数位对齐，个位写4，向十位进1。","Align the places; write 4 ones and carry 1 ten.")
        s(2,"takeaway","十位4+3+1=8；结果84。","Tens: 4+3+1=8; result 84.")
        s(5,"lead","对齐数位；若十位也满十，向百位进1。","Align places; if tens reach ten, carry 1 hundred.")
        b(5,0,"例：54+46=100，百位写1。","Example: 54+46=100; write 1 in hundreds.")
    elif n==11:
        d["goal"]=tr("在100以内被减数不小于减数时，能退位计算并验算。","For numbers up to 100, subtract a smaller or equal number using regrouping and check.")
        s(0,"lead","用52−27学退位：先对齐数位。","Use 52−27: align the places first.")
        b(1,0,"52是5个十和2个一；换成4个十和12个一，数值不变。","52 is 5 tens and 2 ones; regroup as 4 tens and 12 ones, same value.")
        c[2]["layout"]="concept"
        c[2]["formula"]=grid([["　",5,2],["−",2,7],["＝",2,5]])
        c[2]["blocks"]=[{"title":tr("计算","Calculate"),"text":tr("12−7=5；5−1−2=2。","12−7=5; 5−1−2=2.")}]
        s(2,"lead","个位12−7=5；十位退1后再减。","Ones: 12−7=5; subtract tens after regrouping 1.")
        s(2,"takeaway","52−27=25。","52−27=25.")
        s(5,"takeaway","本课只做被减数不小于减数的题；最后用加法验算。","Here the starting number is at least the subtracted number; check by addition.")
    return d
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def dump(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*a): subprocess.run([str(x) for x in a],cwd=ROOT,check=True)
def normalized(d): return {k:v for k,v in d.items() if k!="platform"}
def locate(topic):
    dirs=list((ROOT/"notes/primary/g01").glob("*/"+topic))
    if len(dirs)!=1: raise ValueError("Expected exactly one topic directory")
    return dirs[0]
def process(topic,apply):
    import jsonschema
    root=locate(topic)
    schema=load(SKILL/"assets/content.schema.json")
    pub_schema=load(ROOT/"schemas/publication.schema.json")
    decks={}
    for lang in LANGS:
        base=load(root/lang/"xiaohongshu/content.json")
        for platform in PLATFORMS:
            old=load(root/lang/platform/"content.json")
            pub=load(root/lang/platform/"publication.json")
            if normalized(old)!=normalized(base) or old["platform"]!=platform:
                raise ValueError(f"{topic}: historical platform drift")
            if pub["status"]!="reviewing" or any(pub["review"].get(k)!="pending" for k in ("math","visual")):
                raise ValueError(f"{topic}: refuse to overwrite approved or published assets")
        decks[lang]=revise(topic,base,lang)
        jsonschema.Draft202012Validator(schema).validate(decks[lang])
    a,b=(structural(decks[l]) for l in LANGS)
    if a!=b: raise ValueError(json.dumps(mismatch_diagnostics(a,b),ensure_ascii=False))
    with tempfile.TemporaryDirectory(prefix="math-review-") as tmp:
        staged=Path(tmp)/"staged"
        for lang in LANGS:
            for platform in PLATFORMS:
                old=root/lang/platform; dest=staged/lang/platform
                shutil.copytree(old,dest)
                d=copy.deepcopy(decks[lang]); d["platform"]=platform
                dump(dest/"content.json",d); shutil.rmtree(dest/"png")
                for name,args in [
                    ("communication.py",[dest/"content.json"]),
                    ("build.py",[dest/"content.json","--out",dest/"note.html"]),
                    ("export.py",[dest/"note.html","--out",dest/"png"])]:
                    try:
                        run(sys.executable,SKILL/"scripts"/name,*args)
                    except subprocess.CalledProcessError:
                        mf=dest/"png/manifest.json"
                        if mf.exists():
                            print("FAILED EXPORT:",topic,lang,platform,json.dumps(load(mf)["pages"],ensure_ascii=False),flush=True)
                        raise
                manifest=load(dest/"png/manifest.json")
                names=[f"card-{i:02d}.png" for i in range(1,len(d["cards"])+1)]
                if (manifest["status"]!="PASS" or len(manifest["pages"])!=len(names)
                    or [x["name"] for x in manifest["files"]]!=names
                    or {p.name for p in (dest/"png").glob("*.png")}!=set(names)
                    or any(sha(dest/"png"/x["name"])!=x["sha256"] for x in manifest["files"])):
                    raise ValueError("Invalid export manifest")
                pub=load(dest/"publication.json"); pub["title"]=d["title"]
                pub["review"]={"math":"pending","visual":"pending","evidence":"review.md"}
                pub.pop("published_at",None)
                jsonschema.Draft202012Validator(pub_schema).validate(pub)
                dump(dest/"publication.json",pub)
                (dest/"review.md").write_text(
                    f"# Editorial revision: {topic}\n\n{EVIDENCE[IDS.index(topic)]}\n\n"
                    f"Edition: {lang}/{platform}\n\n"
                    f"- Content SHA-256: {sha(dest/'content.json')}\n"
                    f"- HTML SHA-256: {sha(dest/'note.html')}\n"
                    f"- PNG manifest SHA-256: {sha(dest/'png/manifest.json')}\n"
                    f"- Prior review SHA-256: {sha(old/'review.md')} (historical only; available in Git)\n"
                    "- Schema, bilingual structure, communication and deterministic browser export: PASS.\n"
                    "- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.\n"
                    "- Human visual and cross-edition visual review: NOT_RUN.\n"
                    "- Publication remains reviewing; math and visual pending.\n",encoding="utf-8")
        for lang in LANGS:
            items=[normalized(load(staged/lang/p/"content.json")) for p in PLATFORMS]
            if not all(x==items[0] for x in items): raise ValueError("Platform drift")
        if apply:
            backup=Path(tmp)/"backup"; shutil.copytree(root,backup)
            try:
                for lang in LANGS:
                    for platform in PLATFORMS:
                        target=root/lang/platform
                        shutil.rmtree(target); shutil.copytree(staged/lang/platform,target)
            except BaseException:
                shutil.rmtree(root); shutil.copytree(backup,root); raise
        print(f"{topic}: six editions rendered; {'applied' if apply else 'dry-run'}",flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--topic",choices=IDS,required=True);p.add_argument("--apply",action="store_true")
    args=p.parse_args()
    if args.apply and subprocess.check_output(["git","status","--porcelain","--",str(locate(args.topic).relative_to(ROOT))],cwd=ROOT,text=True):
        raise SystemExit("Refusing dirty topic workspace")
    process(args.topic,args.apply)
if __name__=="__main__": main()
