#!/usr/bin/env python3
"""Explicit editorial repair of the first nine existing Grade One topics.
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
IDS=["PRI-G01-"+s for s in ("S1-C01-001","S1-C01-003","S1-C01-004","S1-C02-001","S1-C02-002","S1-C02-003","S1-C02-004","S1-C02-005","S1-C03-001")]
EVIDENCE=[
"Count each object once; the last count gives the total only after all objects have been counted. Five dots match numerals 1–5; practice has eight dots.",
"Direction matters: the second object from the left in a row of five is fourth from the right. Queue feedback: four children, Fang second from the front.",
"Pair before comparing; the open end faces the larger number. Four circles and four squares match exactly; the practice does not display the equality sign.",
"Join disjoint parts; 2+1=3, 3+2=5. Both sides of the equals sign have the same value; count on 4, 5.",
"Remove 2 from 5 to leave 3; match 5 to 2 to find 3 unmatched rather than removed. 6−2=4 and 8−5=3.",
"5 and 3 make 8; 9 splits into 4 and 5. 6+3=9; inverse check 9−3=6. Distinct circles and squares distinguish the parts.",
"Concrete counters first: 5+0=5, 0+5=5, 5−0=5, 5−5=0. No premature algebraic variables.",
"Left-to-right applies to addition/subtraction chains without brackets. 2+3−1=4, 2+3+1=6, 5−2−1=2, 5+2−3=4.",
"A cuboid has 6 flat faces, 3 visible in the chosen projection. Opposite faces have the same shape and size; the net is not a simultaneous view of the solid."
]
def dots(*rows):
    width=max(map(len,rows))
    return '<math display="block"><mtable>'+''.join('<mtr>'+''.join('<mtd><mtext>'+x+'</mtext></mtd>' for x in list(row)+['　']*(width-len(row)))+'</mtr>' for row in rows)+'</mtable></math>'
def eq(*tokens):
    return '<math display="block"><mrow>'+''.join(('<mn>'+x+'</mn>') if x.isdigit() else ('<mo>'+x+'</mo>') for x in tokens)+'</mrow></math>'
def revise(topic,deck,lang):
    d=copy.deepcopy(deck); c=d["cards"]; n=IDS.index(topic)
    def s(i,k,zh,en): c[i][k]=zh if lang=="zh-CN" else en
    def b(i,j,zh,en): c[i]["blocks"][j]["text"]=zh if lang=="zh-CN" else en
    def m(i,j,*rows): c[i]["blocks"][j]["math"]=dots(*rows)
    def f(i,name,zh,en):
        c[i]["figure"]=name; s(i,"caption",zh,en)
    if n==0:
        c[1]["formula"]='<math><mrow>'+''.join(f'<munder><mtext>●</mtext><mn>{i}</mn></munder>' for i in range(1,6))+'</mrow></math>'
        s(2,"takeaway","全部数完，最后一个数就是总数。","After counting every object, the last number is the total.")
        s(5,"lead","全部数完，最后一个数就是总数。","After counting every object, the last number is the total.")
        c[3]["layout"]="concept"
        c[3]["formula"]=dots("●●●","●●●")
    elif n==1:
        b(1,1,"②从左数第2，从右数第4。","② is 2nd from the left, 4th from the right.")
        s(1,"takeaway","问第几，要先说从哪边数。","For a position, first say where counting starts.")
        b(2,0,"从前到后：小云、小方、小华、小安、小乐。共几人？小华从前数第几个？","Front to back: Yun, Fang, Hua, An, Le. How many? What place is Hua from the front?")
        b(3,0,"从前到后：小云、小方、小安、小乐。从前数，第2个是谁？共几人？","Front to back: Yun, Fang, An, Le. Who is 2nd from the front? How many?")
    elif n==2:
        b(2,0,"开口朝大数，尖头朝小数。","The open end faces the larger number; the point faces the smaller.")
        c[3]["formula"]=dots("●"*4,"■"*4)
        m(4,0,"●"*4,"■"*4)
    elif n==3:
        b(1,0,"两部分合起来求总数；= 两边一样多。","Join parts to find the total; both sides of = have the same value.")
        m(2,0,"●"*2); m(2,1,"●")
        m(3,0,"●"*3,"○"*2)
        s(3,"takeaway","先合起来数，再列式。","Count them together, then write a number sentence.")
        s(4,"takeaway","先合并，再从头数或接着数。","Join, then count all or count on.")
    elif n==4:
        m(1,0,"●●⊗●⊗")
        b(1,0,"划掉的圆片不再计入剩下的数量。","Crossed-out counters are no longer counted in the remainder.")
        m(2,0,"●"*5,"○"*2)
        b(2,0,"配成2对，另有3个苹果没配对；不是拿走。","Make 2 pairs; 3 apples are unmatched, not removed.")
        m(4,0,"●"*8,"○"*5)
        b(4,0,"每列配一对，看哪组有剩余。","Match one pair per column; look for unmatched balls.")
        s(5,"takeaway","去掉求剩余；比较求相差。","Take away to find the remainder; compare to find the difference.")
    elif n==5:
        m(1,0,"●"*5+"■"*3); m(2,0,"●"*4+"■"*5)
        s(2,"takeaway","总数是9，已知拿走4，找另一部分5。","The whole is 9; the removed part is 4; find the other part, 5.")
        c[2]["formula"]=eq("9","−","4","=","5")
        m(3,0,"●"*6+"■"*3)
    elif n==6:
        s(0,"lead","5个圆片，添0个？","5 counters; add 0?")
        s(1,"lead","5个圆片，再添0个，还是5个。","5 counters, add 0 counters, still 5 counters.")
        c[1]["formula"]=eq("5","+","0","=","5")
        b(1,0,"反过来，0+5=5。","Reverse the parts: 0+5=5.")
        b(1,1,"●●●●● 没有增加。","●●●●● None added.")
        s(2,"lead","5个圆片，拿走0个，还剩5个。","5 counters, take away 0, still 5 counters.")
        c[2]["formula"]=eq("5","−","0","=","5")
        b(2,1,"●●●●● 没有拿走。","●●●●● None removed.")
        s(3,"lead","盘子里有5个圆片，全部拿走。","There are 5 counters on the plate; take them all away.")
        c[3]["formula"]=eq("5","−","5","=","0")
        b(3,1,"⊗⊗⊗⊗⊗ 全部拿走。","⊗⊗⊗⊗⊗ All removed.")
        c[5]["formula"]='<math display="block"><mtable><mtr><mtd><mrow><mn>7</mn><mo>+</mo><mn>0</mn><mo>=</mo><mn>7</mn></mrow></mtd></mtr><mtr><mtd><mrow><mn>7</mn><mo>−</mo><mn>0</mn><mo>=</mo><mn>7</mn></mrow></mtd></mtr><mtr><mtd><mrow><mn>7</mn><mo>−</mo><mn>7</mn><mo>=</mo><mn>0</mn></mrow></mtd></mtr></mtable></math>'
    elif n==7:
        s(0,"lead","只有加减、无括号：从左往右。","Only add/sub, no brackets: left to right.")
        b(2,1,"5−2−1=2。先算5−2=3，再算3−1=2。","5−2−1=2. First 5−2=3, then 3−1=2.")
        s(5,"lead","只有加减、无括号：从左往右。","Only add/sub, no brackets: left to right.")
    elif n==8:
        c[1]["layout"]="visual"
        f(1,"cuboid","图中可见3个面。","3 faces are visible.")
        s(1,"lead","长方体一共有6个平面。","A cuboid has 6 flat faces.")
        s(1,"takeaway","相对的面形状、大小相同。","Opposite faces match in shape and size.")
        c[1].pop("blocks",None)
        c[2]["layout"]="visual"
        f(2,"cuboid-net","展开图，不是同时可见的面。","A net, not faces seen all at once.")
        s(2,"lead","展开后数6个面。","Count the 6 unfolded faces.")
        c[2].pop("blocks",None)
        s(2,"takeaway","展开图帮助找相对面。","Use the net to find opposite faces.")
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
