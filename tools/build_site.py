#!/usr/bin/env python3
"""Build an offline, data-driven GitHub Pages library; no remote fonts or CDN."""
from __future__ import annotations
import argparse, hashlib, html, json, os, re, shutil, struct, zipfile
from collections import defaultdict, Counter
from pathlib import Path
from datetime import date
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape
from PIL import Image
from site_markup import render_description, render_formula
from validate_schema import publication_errors
from catalog import ROOT, DATA, TAX, load, views, group, require, note_dir, language_slot, variant_id, LANGUAGE_SLOTS, PLATFORM_SLOTS
SKILL = ROOT / ".pi/skills/math-note-design"
STAGES = TAX["stages"]
DOMAINS = TAX["domains"]
KIND = {"curriculum":"正式课程","olympiad":"奥数拓展","a_level":"A-Level","exploration":"数学探索","supplement":"课程补充"}
PLATFORM = {"xiaohongshu":"小红书","douyin":"抖音","wechat":"微信"}
SITE_URL = "https://1998x-stack.github.io/math-notes/"
def esc(x): return html.escape(str(x if x is not None else ""), quote=True)
def jsread(path): return json.loads(path.read_text(encoding="utf-8"))
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def grade(r): return r["grade_label"] or STAGES[r["stage"]]
def key(r): return (group(r),r["term"],r["chapter"],r["unit"])
def unit_id(k): return hashlib.sha256(json.dumps(k,ensure_ascii=False).encode()).hexdigest()[:16]
def route_topic(r): return "topics/"+r["id"]+"/index.html"
def route_grade(g): return "grades/"+g+"/index.html"
def route_unit(k): return "units/"+unit_id(k)+"/index.html"
def route_domain(d): return "domains/"+d+"/index.html"
def route_domain_grade(d,g): return "domains/"+d+"/"+g+"/index.html"
def group_title(g,rr):
    track=g.split("/")[-1]
    if track=="olympiad":return "小学奥数"
    if track=="a-level":return "Cambridge A-Level 9709"
    if track=="exploration":return STAGES[rr[0]["stage"]]+" · 独立探索"
    if track=="supplement":return STAGES[rr[0]["stage"]]+" · 课程补充"
    return grade(rr[0])
def relative(page,target): return os.path.relpath(target,Path(page).parent.as_posix()).replace(os.sep,"/")
def link(page,target,label,cls=""):
    return f'<a class="{esc(cls)}" href="{esc(relative(page,target))}">{esc(label)}</a>'
def pct(a,b): return round(100*a/b,1) if b else 0
def read_cards(folder, manifest):
    require(manifest.get("status")=="PASS",f"{folder}: export manifest not PASS")
    pages=manifest.get("pages",[]); files=manifest.get("files",[])
    require(pages and len(files)==len(pages) and all(not p.get("errors") for p in pages),f"{folder}: export errors/count mismatch")
    require(type(manifest.get("width")) is int and type(manifest.get("height")) is int,f"{folder}: dimensions missing")
    names=[]
    for i,f in enumerate(files,1):
        name=f"card-{i:02d}.png"
        require(f.get("name")==name and pages[i-1].get("page")==i,f"{folder}: page order")
        p=folder/name
        require(p.is_file() and not p.is_symlink(),f"{folder}: missing {name}")
        b=p.read_bytes()
        require(b.startswith(b"\x89PNG\r\n\x1a\n") and b[12:16]==b"IHDR",f"{p}: PNG header")
        require(struct.unpack(">II",b[16:24])==(manifest["width"],manifest["height"]),f"{p}: size mismatch")
        require(sha(p)==f.get("sha256"),f"{p}: hash mismatch")
        try:
            with Image.open(p) as im:
                require(im.format=="PNG" and im.size==(manifest["width"],manifest["height"]),f"{p}: invalid decoded PNG")
                im.load()
        except (OSError,SyntaxError,ValueError) as e:
            raise ValueError(f"{p}: corrupt or undecodable PNG") from e
        names.append(name)
    require({p.name for p in folder.glob("*.png")}==set(names),f"{folder}: stale or unexpected PNG")
    return names
def copy_reading_figures(html_file, original, target):
    """Validate local illustrations separately from the ordered card export."""
    folder = html_file.parent / "figures"
    refs = re.findall(r'<img\b[^>]*?\bsrc="(figures/fig-[0-9]{2}\.png)"', original)
    require(len(refs) == len(re.findall(r"<img\b", original, re.I)), f"{html_file}: invalid image reference")
    require(not folder.is_symlink(), f"{folder}: linked figure directory")
    extra = html_file.with_name("illustrations.json")
    illustrations = []
    if extra.exists():
        require(not refs and not extra.is_symlink(), f"{extra}: ambiguous illustration source")
        illustrations = jsread(extra)
        require(isinstance(illustrations, list) and illustrations, f"{extra}: missing illustrations")
        for item in illustrations:
            require(re.fullmatch(r"fig-[0-9]{2}\.png", item["name"]) and item["alt"].strip(),
                    f"{extra}: invalid illustration")
            if "reading_only" in item:
                from repair_reading import validate_insert
                validate_insert(item["reading_only"], len(jsread(html_file.with_name("content.json"))["cards"]))
            refs.append("figures/" + item["name"])
        require(len(set(refs)) == len(refs), f"{extra}: duplicate illustration")
    expected = {Path(ref).name for ref in refs}
    actual = {p.name for p in folder.iterdir()} if folder.is_dir() else set()
    require(actual == expected, f"{folder}: stale or missing figure")
    for name in sorted(expected):
        src = folder / name
        require(src.is_file() and not src.is_symlink(), f"{src}: invalid figure")
        with Image.open(src) as im:
            require(im.format == "PNG", f"{src}: expected PNG")
            im.verify()
        with Image.open(src) as im:
            im.load()
        (target / "figures").mkdir(exist_ok=True)
        for item in illustrations:
            if item["name"] == name:
                require(sha(src) == item["sha256"], f"{src}: illustration hash mismatch")
        shutil.copyfile(src, target / "figures" / name)
    return illustrations


def package(out, route, folder, html_file, metadata):
    manifest=jsread(folder/"manifest.json"); names=read_cards(folder,manifest)
    target=out/route
    target.mkdir(parents=True,exist_ok=True)
    # Instrument only the website copy; do not change source Skill HTML/MathML/SVG.
    original=html_file.read_text(encoding="utf-8")
    require("</head>" in original and "<body" in original and 'class="deck"' in original and 'class="card ' in original,
            f"{html_file}: expected Skill HTML card document")
    revised = '<meta name="reading-edition" content="revised">' in original
    illustrations = []
    if metadata.get("status") != "demo":
        illustrations = copy_reading_figures(html_file, original, target)
    reader_page=route+"/note.html"
    back=("examples/index.html" if metadata.get("status")=="demo" else
          "topics/"+metadata["topic_id"]+"/index.html" if metadata.get("topic_id") else "index.html")
    reader_assets=(
        '<link rel="stylesheet" href="'+esc(relative(reader_page,"assets/note-reader.css"))+'">'
        '<script defer src="'+esc(relative(reader_page,"assets/note-reader.js"))+'"></script>'
    )
    readable=original.replace("</head>",reader_assets+"</head>",1)
    readable=readable.replace("<body",'<body data-reader-back="'+esc(relative(reader_page,back))+
                              '" data-reader-zip="'+esc(relative(reader_page,route+"/images.zip"))+'"',1)
    (target/"note.html").write_text(readable,encoding="utf-8")
    shutil.copyfile(folder/"manifest.json",target/"manifest.json")
    for name in names: shutil.copyfile(folder/name,target/name)
    with zipfile.ZipFile(target/"images.zip","w",compression=zipfile.ZIP_DEFLATED) as z:
        for name in names:
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,(target/name).read_bytes())
    return {**metadata,"illustrations":illustrations,"revised":revised,"route":route,"files":names,"width":manifest["width"],"height":manifest["height"]}
def publications(out, byid):
    published=defaultdict(list); work=Counter(); variants=[]
    seen=set()
    for path in sorted((ROOT/"notes").rglob("publication.json")):
        require(not path.is_symlink(),f"{path}: symlink")
        x=jsread(path); folder=path.parent; rid=x.get("topic_id"); variant=x.get("variant")
        schema_errors=publication_errors(x)
        require(not schema_errors,f"{path}: publication schema: "+"; ".join(schema_errors))
        require(x.get("schema_version")==1 and rid in byid and isinstance(variant,str),f"{path}: identity mismatch")
        require(x.get("platform") in PLATFORM and x.get("language") in {"zh-CN","en","en-GB"} and isinstance(x.get("title"),str) and x["title"].strip(),f"{path}: profile")
        slot=language_slot(x["language"])
        require(folder==note_dir(byid[rid])/slot/x["platform"] and variant==variant_id(x["platform"],x["language"]),f"{path}: canonical path / variant mismatch")
        require((rid,variant) not in seen,f"{path}: duplicate variant");seen.add((rid,variant))
        state=x.get("status");require(state in {"draft","reviewing","published"},f"{path}: status")
        work[state]+=1
        variants.append({"topic_id":rid,"variant":variant,"status":state,"available":False})
        # Website availability is independent of editorial approval. Never mutate source manifests.
        required=("content.json","note.html","png/manifest.json")
        complete=all((folder/name).is_file() for name in required)
        if state!="published" and not complete:
            continue
        require(complete,f"{path}: missing skill deliverables")
        for name in required:
            p=folder/name
            require(p.resolve().is_relative_to(folder.resolve()) and not p.is_symlink(),f"{p}: unsafe deliverable")
        if state=="published":
            review=x.get("review",{})
            require(review.get("math")==review.get("visual")=="pass" and isinstance(review.get("evidence"),str),f"{path}: review evidence")
            evidence=folder/review["evidence"]
            require(evidence.resolve().is_relative_to(folder.resolve()) and evidence.is_file() and evidence.stat().st_size>0,f"{path}: review evidence missing")
            require(x.get("skill_version"),f"{path}: skill version missing")
            date.fromisoformat(x["published_at"])
        content=jsread(folder/"content.json");require(isinstance(content,dict),f"{path}: content JSON")
        require(content.get("platform","xiaohongshu")==x["platform"] and content.get("language","zh-CN")==x["language"],f"{path}: content platform/language mismatch")
        require(f'data-platform="{x["platform"]}"' in (folder/"note.html").read_text(encoding="utf-8") and f'data-language="{x["language"]}"' in (folder/"note.html").read_text(encoding="utf-8"),f"{path}: HTML platform/language mismatch")
        route="downloads/"+rid+"/"+variant
        asset=package(out,route,folder/"png",folder/"note.html",x)
        published[rid].append(asset)
        variants[-1]["available"]=True
        variants[-1]["files"]=asset["files"]
        variants[-1]["automated_asset_validation"]="pass"
        work["auto_available" if state!="published" else "editorial_published"]+=1
    return published,work,variants
def production_status(rows,pub):
    """Only report BLOCKED from a committed snapshot, never infer from missing files."""
    path=DATA/"production-blocked.json"
    snapshot=jsread(path)
    require(snapshot.get("schema_version")==1 and isinstance(snapshot.get("blocked"),list),"invalid production status snapshot")
    ids={r["id"] for r in rows}; seen=set(); blocked=[]
    for entry in snapshot["blocked"]:
        rid=entry["topic_id"]
        require(rid in ids and rid not in seen,"invalid/duplicate blocked topic "+rid)
        seen.add(rid)
        if len(pub.get(rid,[]))<len(LANGUAGE_SLOTS)*len(PLATFORM_SLOTS):
            blocked.append(entry)
    return {"source":snapshot["source"],"blocked":blocked,
            "blocked_topics":len(blocked),
            "snapshot_blocked_topics":len(snapshot["blocked"]),
            "asset_complete_snapshot_topics":len(snapshot["blocked"])-len(blocked),
            "is_live_queue":False,
            "produced_topics":len(pub),
            "complete_topics":sum(len(v)==len(LANGUAGE_SLOTS)*len(PLATFORM_SLOTS) for v in pub.values()),
            "automated_asset_validated_variants":sum(len(v) for v in pub.values()),
            "editorial_approved_variants":sum(a["status"]=="published" for v in pub.values() for a in v)}
def demos(out):
    # Reuse previously rendered skill examples as clearly labelled sample assets.
    rendered=SKILL/"examples/rendered"; results=[]
    for slug,title in [("primary-fractions","小学 · 分数入门"),("middle-school-angles","初中 · 角的关系"),("dot-product","高中 · 向量数量积"),("a-level-differentiation-en","A-Level · Differentiation")]:
        results.append(package(out,"downloads/demo/"+slug,rendered/slug,rendered/(slug+".html"),{"title":title,"variant":slug,"status":"demo","platform":None,"language":None}))
    return results
def page_shell(page,title,desc,body,section="",bread=""):
    # Two corner destinations open separately; the centered mark returns home.
    # Do not repeat the full site navigation on the minimal landing page.
    example_url=esc(relative(page,"examples/index.html"))
    dashboard_url=esc(relative(page,"dashboard/index.html"))
    home_url=esc(relative(page,"index.html"))
    canonical=SITE_URL+quote(page.removesuffix("index.html"),safe="/")
    robots='<meta name="robots" content="noindex">' if page=="404.html" else ""
    header=f'''<header class="site-header"><div class="header-inner header-compact">
      <a class="corner-entry corner-example" href="{example_url}" target="_blank" rel="noopener" aria-label="在新标签页打开示例看板" title="示例看板（新标签页）"><span class="entry-symbol" aria-hidden="true">▦</span><span>示例看板</span></a>
      <a class="brand brand-center" href="{home_url}" aria-label="Math Notes 首页"><span class="brand-mark">∑</span><span>Math Notes<small>数学知识图书馆</small></span></a>
      <a class="corner-entry corner-dashboard" href="{dashboard_url}" target="_blank" rel="noopener" aria-label="在新标签页打开数据仪表盘" title="数据仪表盘（新标签页）"><span>数据仪表盘</span><span class="entry-symbol" aria-hidden="true">◫</span></a>
    </div></header>'''
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{esc(desc[:180])}"><title>{esc(title)} · Math Notes</title><link rel="canonical" href="{esc(canonical)}"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)} · Math Notes"><meta property="og:description" content="{esc(desc[:180])}"><meta property="og:url" content="{esc(canonical)}">{robots}<link rel="stylesheet" href="{esc(relative(page,"assets/library.css"))}"><script defer src="{esc(relative(page,"assets/library.js"))}"></script></head>
<body class="site-page page-{esc(section or "standard")}"><a class="skip" href="#main">跳至内容</a>{header}<main id="main" class="wrap">{bread}{body}</main><footer class="site-footer"><div class="wrap footer-inner"><span>Math Notes · 数学知识图书馆</span><span>知识条目 ≠ 已发布笔记 · 来源可追溯 · <a href="https://github.com/1998x-stack/math-notes">开源仓库</a></span></div></footer></body></html>'''
def write(out,page,title,desc,body,section="",bread=""):
    p=out/page;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(page_shell(page,title,desc,body,section,bread),encoding="utf-8")
def breadcrumb(page,parts):
    return '<nav class="breadcrumbs" aria-label="面包屑">'+link(page,"index.html","首页")+"".join(" / "+(link(page,p,label) if p else esc(label)) for label,p in parts)+'</nav>'
def head(kicker,title,subtitle):
    return f'<section class="page-intro"><p class="eyebrow">{esc(kicker)}</p><h1>{esc(title)}</h1><p class="lede">{esc(subtitle)}</p></section>'
def metric(label,value,note=""):
    return f'<div class="metric"><span>{esc(label)}</span><strong>{esc(value)}</strong><small>{esc(note)}</small></div>'
def progress(done,total):
    return f'<div class="progress" role="progressbar" aria-label="笔记覆盖率" aria-valuenow="{pct(done,total)}" aria-valuemin="0" aria-valuemax="100"><span style="width:{pct(done,total)}%"></span></div>'
def item(page,r,pub):
    state="已发布" if r["id"] in pub else "待创作"
    search=" ".join([r["id"],r["title"],r.get("title_en") or "",r["unit"],grade(r),DOMAINS[r["domain"]],*r["aliases"],*r["related_terms"]])
    return f'<article class="topic-row" data-topic data-search="{esc(search.lower())}" data-stage="{esc("a-level" if r["kind"]=="a_level" else r["stage"])}" data-grade="{esc(group(r))}" data-domain="{esc(r["domain"])}" data-status="{esc("published" if r["id"] in pub else "pending")}"><div><span class="overline">{esc(grade(r))} · {esc(DOMAINS[r["domain"]])}</span><h3>{link(page,route_topic(r),r["title"])}</h3><p>{esc(r["unit"])} · <code>{esc(r["id"])}</code></p></div><span class="status {"ready" if r["id"] in pub else ""}">{state}</span></article>'
def topic_list(page,rows,pub):
    return '<div class="topic-list">'+''.join(item(page,r,pub) for r in rows)+'</div>'
def group_card(page,target,title,sub,rr,pub):
    n=len(rr);done=sum(r["id"] in pub for r in rr)
    return f'<article class="group-card"><p class="eyebrow">{esc(sub)}</p><h3>{link(page,target,title)}</h3><div class="card-numbers"><strong>{n}</strong><span>知识点 · {done} 已发布</span></div>{progress(done,n)}</article>'
def assets_gallery(page,asset):
    route=asset["route"]; name=asset["title"]
    download_prefix="-".join(route.split("/")[1:])
    gallery=[]
    for i,f in enumerate(asset["files"],1):
        target=route+"/"+f; href=esc(relative(page,target))
        gallery.append(f'<figure class="image-card"><a href="{href}" target="_blank" rel="noopener"><img loading="lazy" width="{asset["width"]}" height="{asset["height"]}" src="{href}" alt="{esc(name)} 第{i}页"></a><figcaption><span>第 {i:02d} 页</span><a href="{href}" download="{esc(download_prefix+chr(45)+f)}">下载 PNG ↓</a></figcaption></figure>')
    z=esc(relative(page,route+"/images.zip"))
    notice = "<p>HTML 为修订稿。以下 PNG 和 ZIP 为原版，内容可能不同。</p>" if asset.get("revised") else ""
    for image in asset.get("illustrations", []):
        url = esc(relative(page, route + "/figures/" + image["name"]))
        alt = esc(image["alt"])
        reading = image.get("reading_only")
        heading = esc(reading["title"]) if reading else "查看辅助图解"
        explanation = f'<p>{esc(reading["lead"])}</p>' if reading else ""
        notice += (f'<details><summary>{heading}</summary>{explanation}<figure><a href="{url}">'
                   f'<img loading="lazy" style="max-width:100%;height:auto" src="{url}" alt="{alt}">'
                   f'</a><figcaption>{alt}</figcaption></figure></details>')
    return f'<section class="deck" data-note-deck data-language="{esc(language_slot(asset["language"]) if asset.get("language") else "")}" data-platform="{esc(asset.get("platform") or "")}"><div class="section-head"><div><p class="eyebrow">{esc("Skill 既有示例 · 不计入发布统计" if asset["status"]=="demo" else PLATFORM.get(asset["platform"],"")+" · "+asset["language"]+(" · 自动上线 / 审核未完成" if asset["status"]!="published" else " · 已审核"))}</p><h2>{esc(name)}</h2><p>{len(gallery)} 张 · {asset["width"]} × {asset["height"]} PNG</p>{notice}</div><div class="actions">{link(page,route+"/note.html","阅读 HTML","secondary")}<a class="button" href="{z}" download="{esc(download_prefix+chr(45)+'images.zip')}">全部 PNG · ZIP ↓</a></div></div><div class="image-grid">{"".join(gallery)}</div></section>'
def variant_panel(page,assets):
    available={(language_slot(a["language"]),a["platform"]):a["status"] for a in assets}
    def choice(name,value,label,checked=False):
        return f'<label class="variant-choice"><input type="radio" name="{name}" value="{esc(value)}"'+(' checked' if checked else '')+f'><span>{esc(label)}</span></label>'
    languages="".join(choice("note-language",v,{"zh-CN":"中文","en":"英文"}[v],v=="zh-CN") for v in LANGUAGE_SLOTS)
    platforms="".join(choice("note-platform",p,PLATFORM[p],p=="xiaohongshu") for p in PLATFORM_SLOTS)
    cards="".join(f'<li data-slot-language="{esc(l)}" data-slot-platform="{esc(p)}"><span>{esc({"zh-CN":"中文","en":"英文"}[l])} · {esc(PLATFORM[p])}</span><span>{"已发布 · 已审核" if available.get((l,p))=="published" else "已发布 · 待审核" if (l,p) in available else "待制作"}</span></li>' for l in LANGUAGE_SLOTS for p in PLATFORM_SLOTS)
    return '<section class="paper variant-picker" data-variant-picker><p class="eyebrow">NOTE EDITIONS / 2 × 3</p><h2>浏览与下载版本</h2><fieldset><legend>语言</legend><div class="variant-choices">'+languages+'</div></fieldset><fieldset><legend>平台</legend><div class="variant-choices">'+platforms+'</div></fieldset><p class="muted">默认中文 · 小红书。切换语言或平台只显示所选的真实成品，未制作版本不会替换成其他版本。</p><ul class="variant-matrix">'+cards+'</ul><p data-variant-status aria-live="polite" class="muted">默认选择：中文 · 小红书</p><noscript>启用 JavaScript 可以筛选版本；下方所有已发布版本仍可直接浏览和下载。</noscript></section><div data-variant-results>'+''.join(assets_gallery(page,a) for a in assets)+'<section class="empty" data-variant-empty><h2>当前选择的版本尚未发布</h2><p>完整成品通过资产校验后自动上线；审核状态单独标注。请切换其他已发布版本（如有）。</p></section></div>'
def table_rows(page, groups, routes, pub):
    lines=[]
    for name,rr in groups.items():
        d=sum(r["id"] in pub for r in rr);n=len(rr)
        lines.append(f'<tr><th scope="row">{link(page,routes[name],name)}</th><td>{n}</td><td>{d}</td><td>{n-d}</td><td><div class="table-progress">{progress(d,n)}<span>{pct(d,n)}%</span></div></td></tr>')
    return '<div class="table-scroll"><table><thead><tr><th>分类</th><th>知识点</th><th>已发布</th><th>待创作</th><th>覆盖率</th></tr></thead><tbody>'+''.join(lines)+'</tbody></table></div>'
def filter_ui(grades):
    def options(items):return ''.join(f'<option value="{esc(k)}">{esc(v)}</option>' for k,v in items.items())
    return '<form class="filters" id="filters"><label>搜索<input id="q" type="search" placeholder="标题 / 关键词 / ID" autocomplete="off"></label><label>学段 / 体系<select id="stage"><option value="">全部</option>'+options({**STAGES,"a-level":"Cambridge A-Level 9709"})+'</select></label><label>年级 / 体系<select id="grade"><option value="">全部</option>'+options({g:STAGES[rr[0]["stage"]]+" / "+group_title(g,rr) for g,rr in grades.items()})+'</select></label><label>领域<select id="domain"><option value="">全部</option>'+options(DOMAINS)+'</select></label><label>笔记状态<select id="status"><option value="">全部</option><option value="published">已发布</option><option value="pending">待创作</option></select></label><button type="reset" class="secondary">重置</button></form><p class="muted" id="match-count" aria-live="polite"></p><noscript>搜索与筛选需要 JavaScript；所有知识点仍可浏览。</noscript>'
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,default=ROOT/"_site");a=parser.parse_args()
    out=a.out.resolve()
    require(out==ROOT/"_site" or (out.parent==ROOT and out.name.startswith("_site-")), "output must be _site or _site-* in repository root")
    rows=load();views(rows);byid={r["id"]:r for r in rows}
    if out.exists():shutil.rmtree(out)
    out.mkdir();(out/"assets").mkdir();(out/".nojekyll").touch()
    for name in ["library.css","library.js","note-reader.css","note-reader.js"]:shutil.copyfile(ROOT/"site"/name,out/"assets"/name)
    pub,work,variants=publications(out,byid);examples=demos(out)
    production=production_status(rows,pub)
    grades,domains,units,stages=defaultdict(list),defaultdict(list),defaultdict(list),defaultdict(list)
    for r in rows:
        grades[group(r)].append(r);domains[r["domain"]].append(r);units[key(r)].append(r);stages[r["stage"]].append(r)
    done=len(pub); variant_count=sum(len(x) for x in pub.values()); images=sum(len(a["files"]) for v in pub.values() for a in v)
    home="index.html"
    primary=[r for r in rows if r["stage"]=="primary"]
    junior=[r for r in rows if r["stage"]=="junior"]
    senior=[r for r in rows if r["stage"]=="senior" and r["kind"]!="a_level"]
    alevel=[r for r in rows if r["kind"]=="a_level"]
    olympiad=[r for r in rows if r["kind"]=="olympiad"]
    explorations=[r for r in rows if r["stage"]=="cross-level"]
    stage_links=[
        ("小学",str(len(primary))+" 个知识点","stages/primary/index.html","01"),
        ("初中",str(len(junior))+" 个知识点","stages/junior/index.html","02"),
        ("高中",str(len(senior))+" 个知识点","stages/senior/index.html","03"),
        ("A-Level",str(len(alevel))+" 个知识点","a-level/index.html","04"),
        ("小学奥数",str(len(olympiad))+" 个专题","grades/primary/olympiad/index.html","05"),
        ("跨学段探索",str(len(explorations))+" 个主题","stages/cross-level/index.html","06")
    ]
    stage_options=''.join(
        f'<a class="stage-option" href="{esc(relative(home,url))}"><span class="stage-index">{esc(number)}</span><span class="stage-caption"><strong>{esc(name)}</strong><small>{esc(count)}</small></span><span class="stage-arrow" aria-hidden="true">↗</span></a>'
        for name,count,url,number in stage_links)
    intro='<section class="home-intro"><p class="eyebrow">MATH NOTES / KNOWLEDGE LIBRARY</p><h1>数学，从这里<span>开始。</span></h1><p>不必一次学完所有内容。选择一个知识点，或从适合自己的年级进入。</p></section>'
    by_topic=f'<section class="home-choice home-choice-topic" aria-labelledby="home-topic-title"><div class="home-choice-head"><span class="eyebrow">01 / SEARCH BY TOPIC</span><span class="home-corner" aria-hidden="true">↗</span></div><h2 id="home-topic-title">按知识点探索</h2><p>查找概念、公式与专题，沿着知识关系逐步学习。</p><div class="home-choice-foot"><span>{len(rows)} 个知识点 · {len(domains)} 个数学领域</span>{link(home,"catalog/index.html","打开知识点目录 →","home-cta")}</div></section>'
    by_stage='<section class="home-choice home-choice-stage" aria-labelledby="home-stage-title"><div class="home-choice-head"><span class="eyebrow">02 / FOLLOW YOUR PATH</span><span class="home-corner" aria-hidden="true">↗</span></div><h2 id="home-stage-title">按学段与年级进入</h2><p>从小学、初中、高中到 Cambridge A-Level，也可选择奥数与数学探索。</p><div class="home-stage-options">'+stage_options+'</div></section>'
    write(out,home,"首页","从知识点或学段年级进入数学知识图书馆。",'<div class="home-landing">'+intro+'<div class="home-choices">'+by_topic+by_stage+'</div></div>',"home")
    page="catalog/index.html"

    write(out,page,"知识库","搜索全部知识点",head("CATALOG",f"知识库 / {len(rows)} 个知识点","按标题、关联词、领域、学段及发布状态筛选。知识点描述包含来源内容及明确标注的编辑提纲，尚需数学审核。")+filter_ui(grades)+topic_list(page,rows,pub),"catalog",breadcrumb(page,[("知识库",None)]))
    if alevel:
        module_names={"P1":"Pure Mathematics 1","P2":"Pure Mathematics 2","P3":"Pure Mathematics 3","M1":"Mechanics","S1":"Probability & Statistics 1","S2":"Probability & Statistics 2"}
        module_rows={code:[r for r in alevel if r["id"].startswith("ALE-"+code+"-")] for code in module_names}
        page="a-level/index.html"
        module_cards="".join(group_card(page,"a-level/"+code.lower()+"/index.html",label,"Cambridge 9709 / "+code,module_rows[code],pub) for code,label in module_names.items() if module_rows[code])
        write(out,page,"Cambridge A-Level 9709","Cambridge International Mathematics 9709 课程目录",head("CAMBRIDGE 9709","A-Level 数学",f"{len(alevel)} 个规划知识点 · P1 / P2 / P3 / Mechanics / Statistics 1 / 2；数学内容待人工复核。")+'<div class="grid three">'+module_cards+"</div>","a-level",breadcrumb(page,[("A-Level 9709",None)]))
        for code,label in module_names.items():
            matching=module_rows[code]
            if not matching:continue
            page="a-level/"+code.lower()+"/index.html"
            blocks="".join('<section class="section"><h2>'+link(page,route_unit(k),k[3])+'</h2>'+topic_list(page,part,pub)+"</section>" for k,part in units.items() if k[0]=="senior/a-level" and part[0]["id"].startswith("ALE-"+code+"-"))
            write(out,page,label+" · A-Level 9709",label+" knowledge-point outline",head("9709 / "+code,label,f"{len(matching)} 个规划知识点 · 非已完成或已审核笔记。")+blocks,"a-level",breadcrumb(page,[("A-Level 9709","a-level/index.html"),(label,None)]))
    for s,rr in stages.items():
        if s=="senior":rr=[r for r in rr if r["kind"]!="a_level"]
        page="stages/"+s+"/index.html"
        cards=''.join(group_card(page,route_grade(g),group_title(g,grows),g,grows,pub) for g,grows in grades.items() if grows[0]["stage"]==s and g!="senior/a-level")
        write(out,page,STAGES[s],STAGES[s]+"课程",head("LEARNING PATH",STAGES[s],f"{len(rr)} 个知识点 · 选择年级或拓展体系。")+'<div class="grid three">'+cards+'</div>',"catalog",breadcrumb(page,[(STAGES[s],None)]))
    for g,rr in grades.items():
        page=route_grade(g); cards=''.join(group_card(page,route_unit(k),k[3],f"{k[1] or '专题'} / {k[2] or '拓展'}",v,pub) for k,v in units.items() if k[0]==g)
        write(out,page,group_title(g,rr),"按教材专题浏览",head("CURRICULUM / "+g,group_title(g,rr),f'{len(rr)} 个知识点 · 从章节进入专题，再进入独立知识点。')+'<div class="grid three">'+cards+'</div>',"catalog",breadcrumb(page,[(("A-Level 9709" if g=="senior/a-level" else STAGES[rr[0]["stage"]]),("a-level/index.html" if g=="senior/a-level" else "stages/"+rr[0]["stage"]+"/index.html")),(group_title(g,rr),None)]))
    for d,rr in domains.items():
        page=route_domain(d)
        cards=''.join(group_card(page,route_domain_grade(d,g),group_title(g,v),STAGES[v[0]["stage"]], [r for r in v if r["domain"]==d],pub) for g,v in grades.items() if any(r["domain"]==d for r in v))
        grouped=defaultdict(list)
        for r in rr:grouped[key(r)].append(r)
        unitcards=''.join(group_card(page,route_unit(k),k[3],grade(v[0]),v,pub) for k,v in grouped.items())
        write(out,page,DOMAINS[d],"跨年级领域知识点",head("MATHEMATICAL DOMAIN / "+d,DOMAINS[d],f"{len(rr)} 个知识点 · 领域分类为初始建议，后续可持续校正。")+'<div class="grid three">'+cards+'</div><section class="section"><h2>相关专题</h2><div class="grid three">'+unitcards+'</div></section><section class="section"><h2>知识点清单</h2>'+topic_list(page,rr,pub)+'</section>',"catalog",breadcrumb(page,[(DOMAINS[d],None)]))
    for d,rr in domains.items():
        for g,v in grades.items():
            scoped=[r for r in v if r["domain"]==d]
            if not scoped:continue
            page=route_domain_grade(d,g)
            label=DOMAINS[d]+" · "+group_title(g,v)
            grouped=defaultdict(list)
            for r in scoped:grouped[key(r)].append(r)
            blocks=[]
            for k,items in grouped.items():
                blocks.append('<section class="section"><div class="section-head"><div><p class="eyebrow">TOPIC / '+esc(g)+'</p><h2>'+link(page,route_unit(k),k[3])+'</h2><p>本领域 '+str(len(items))+' 个知识点 · 点击专题名称查看完整课程专题</p></div></div>'+topic_list(page,items,pub)+'</section>')
            n=sum(r["id"] in pub for r in scoped)
            stats='<div class="metrics compact">'+metric("本领域知识点",len(scoped))+metric("已发布",n)+metric("待创作",len(scoped)-n)+'</div>'
            write(out,page,label,label+"知识路线",head("DOMAIN × CURRICULUM",label,"仅展示该领域在此年级或课程体系下的知识点，按原专题分组。")+stats+progress(n,len(scoped))+''.join(blocks),"catalog",breadcrumb(page,[(DOMAINS[d],route_domain(d)),(group_title(g,v),None)]))
    for k,rr in units.items():
        page=route_unit(k);g=k[0];r=rr[0];d=sum(x["id"] in pub for x in rr)
        cards='<div class="metrics compact">'+metric("知识点",len(rr))+metric("已发布",d)+metric("待创作",len(rr)-d)+'</div>'
        write(out,page,k[3],"专题知识点",head("CHAPTER / "+g,k[3],f"{grade(r)} · {r['term_label'] or '独立专题'} · 按课程顺序学习，实际依赖以知识点页为准。")+cards+progress(d,len(rr))+'<section class="section"><h2>专题知识路线</h2>'+topic_list(page,rr,pub)+'</section>',"catalog",breadcrumb(page,[("A-Level 9709" if r["kind"]=="a_level" else STAGES[r["stage"]],"a-level/index.html" if r["kind"]=="a_level" else "stages/"+r["stage"]+"/index.html"),(grade(r),route_grade(g)),(k[3],None)]))
    def related(page,ids):
        if not ids:return '<p class="muted">尚未建立关系；不代表没有前置要求。</p>'
        return '<ul class="related">'+''.join(f'<li>{link(page,route_topic(byid[rid]),byid[rid]["title"])}<small>{esc(grade(byid[rid]))} · {esc(rid)}</small></li>' for rid in ids)+'</ul>'
    for r in rows:
        rid=r["id"];page=route_topic(r);k=key(r);is_published=rid in pub
        source=r["source"]
        # Escape both source text and explicitly authored editorial outlines.
        origin_label="编辑提纲 · 原始详细描述缺失" if source.get("description_origin")=="editorial_outline" else ("编辑补充选题 · 课标参考" if source["kind"]=="editorial_syllabus_extension" else "原始来源资料")
        desc=r["description"] or "原始课程规划暂未提供详细描述；待逐个创作时补充、验证。"
        if r["kind"]=="a_level" and rid.startswith("ALE-P1-C01-") and desc.lstrip().startswith("#"):
            desc_html='<p class="muted">本条为数学核验与教学编辑提纲，不是已审核的课程讲义。</p><details class="editorial-details"><summary>展开教学核验提纲</summary><div class="source-text markdown">'+render_description(desc)+"</div></details>"
        else:
            desc_html='<div class="source-text markdown">'+render_description(desc)+"</div>"
        formula=''.join(f'<li>{render_formula(f)}</li>' for f in r["formulas"]) or '<li>暂无公式记录</li>'
        terms=''.join(f'<span class="tag">{esc(t)}</span>' for t in r["related_terms"]) or '<span class="muted">暂无原始关联词</span>'
        pending='<section class="empty"><p class="eyebrow">NOTES / PENDING</p><h2>笔记尚未发布</h2><p>此页是知识点资料与学习路线。完成独立数学验证、Skill 渲染、PNG 与视觉审核后，将自动出现下载入口。</p></section>'
        decks=variant_panel(page,pub.get(rid,[]))
        candidates=[x["id"] for x in r["prerequisite_candidates"] if x["id"] not in r["prerequisite_ids"]]
        status={"reviewed":"已审核","editorial_proposal":"编辑建议，待复核","unreviewed":"尚未审核"}[r["dependency_status"]]
        body=head("KNOWLEDGE POINT / "+rid,r["title"]," · ".join([grade(r),r["unit"],DOMAINS[r["domain"]],KIND[r["kind"]]]))+f'<div class="topic-layout"><div><section class="paper"><div class="section-head"><h2>核心知识</h2><span class="status {"ready" if is_published else ""}">{"已发布笔记" if is_published else "待创作"}</span></div><p class="muted">{esc(origin_label)} / {("数学内容已审核" if r["math_review_status"]=="reviewed" else "数学内容待人工复核")}</p>{desc_html}<h3>知识点公式（待数学审核）</h3><ul class="formulas">{formula}</ul><h3>关联词</h3><div class="tags">{terms}</div></section>{decks}</div><aside><section class="paper"><p class="eyebrow">LEARNING GRAPH</p><h2>学习关系</h2><p class="muted">{esc(status)}</p><h3>前置知识点</h3>{related(page,r["prerequisite_ids"])}<h3>后继知识点</h3>{related(page,r["successor_ids"])}<h3>待审核前置候选</h3>{related(page,candidates)}<h3>同名 / 相关条目</h3>{related(page,r["related_topic_ids"])}</section><section class="paper"><h2>出处与版本</h2><p class="source-path">{esc(source["path"])}</p><p><a href="{esc(source["url"])}" rel="noopener">查看来源 ↗</a></p><p><code>{esc(source["commit"][:12] if source["commit"] else "外部课标 · 非 Git 快照")}</code></p><p class="muted">{esc(source["kind"])} · {esc("编辑规划，待复核" if source["state"]=="planned" else "原始资料记录")}</p></section></aside></div>'
        write(out,page,r["title"]+" · "+("A-Level 9709" if r["kind"]=="a_level" else grade(r)),f"{r['title']} · {grade(r)} · 数学学习资料（待人工复核）",body,"catalog",breadcrumb(page,[("A-Level 9709" if r["kind"]=="a_level" else STAGES[r["stage"]],"a-level/index.html" if r["kind"]=="a_level" else "stages/"+r["stage"]+"/index.html"),(grade(r),route_grade(group(r))),(r["unit"],route_unit(k)),(r["title"],None)]))
    page="dashboard/index.html"
    stage_names={STAGES[s]:[r for r in rr if r["kind"]!="a_level"] for s,rr in stages.items()};stage_routes={STAGES[s]:"stages/"+s+"/index.html" for s in stages}
    if alevel:stage_names["A-Level 9709"]=alevel;stage_routes["A-Level 9709"]="a-level/index.html"
    domain_names={DOMAINS[d]:rr for d,rr in domains.items()};domain_routes={DOMAINS[d]:route_domain(d) for d in domains}
    grade_names={STAGES[rr[0]["stage"]]+" / "+group_title(g,rr)+" ("+g.split("/")[-1]+")":rr for g,rr in grades.items()};grade_routes={STAGES[rr[0]["stage"]]+" / "+group_title(g,rr)+" ("+g.split("/")[-1]+")":route_grade(g) for g,rr in grades.items()}
    edge_count=sum(len(r["prerequisite_ids"]) for r in rows);candidate_count=sum(len(r["prerequisite_candidates"]) for r in rows)
    metrics='<div class="metrics">'+metric("总知识点",len(rows))+metric("已生产知识点",production["produced_topics"])+metric("六版本齐全知识点",production["complete_topics"])+metric("自动资产校验通过版本",production["automated_asset_validated_variants"],"非数学或人工视觉审核")+metric("已登记 BLOCKED 知识点",production["blocked_topics"],"仓库快照，非实时本地队列")+metric("知识点覆盖率",str(pct(done,len(rows)))+"%",f"{done} / {len(rows)}")+metric("已发布版本",variant_count)+metric("已发布 PNG",images)+metric("规划版本槽位",len(rows)*6,f"{variant_count} 已发布 · {pct(variant_count,len(rows)*6)}%")+metric("草稿版本",work["draft"])+metric("审核中版本",work["reviewing"],"可能已经上线")+metric("自动上线待审核版本",work["auto_available"])+metric("正式审核通过版本",work["editorial_published"])+metric("无详细描述或提纲",sum(not r["description"] for r in rows))+metric("补写奥数提纲",sum(r["source"].get("description_origin")=="editorial_outline" for r in rows),"原始详细描述缺失")+metric("前置候选",candidate_count,f"另有 {edge_count} 条明确录入关系")+'</div>'
    blocked_html='<section class="section"><h2>已登记 BLOCKED 知识点</h2><p class="muted">来源：'+esc(production["source"])+'。本地队列尚未提交的状态不可见；六版本通过资产校验后自动从此列表移除；0 不代表本地队列无 BLOCKED，此处也不提供实时计数。</p>'+('<ul>'+''.join('<li>'+link(page,route_topic(byid[e["topic_id"]]),byid[e["topic_id"]]["title"])+': '+esc(e.get("reason","已登记阻塞"))+'</li>' for e in production["blocked"])+'</ul>' if production["blocked"] else '<p>当前快照无未解决的 BLOCKED 条目。</p>')+'</section>'
    body=head("PRODUCTION DASHBOARD","建设仪表盘","基于实际仓库数据与通过校验的发布清单生成；不收集访问量或下载量，也不把示例计入生产进度。")+metrics+blocked_html+'<section class="section"><h2>学段完成率</h2>'+table_rows(page,stage_names,stage_routes,pub)+'</section><section class="section"><h2>领域分布与完成率</h2>'+table_rows(page,domain_names,domain_routes,pub)+'</section><section class="section"><h2>年级与课程体系</h2>'+table_rows(page,grade_names,grade_routes,pub)+'</section><section class="section"><h2>数据出口</h2><p>CSV 与 JSONL 为知识点数据，不包含图片。</p><div class="actions">'+link(page,"data/knowledge_points.jsonl","全部 JSONL","button")+link(page,"data/knowledge_points.csv","全部 CSV","secondary")+link(page,"data/stats.json","机器可读统计","secondary")+'</div></section>'
    write(out,page,"仪表盘","实时构建时统计",body,"dashboard",breadcrumb(page,[("仪表盘",None)]))
    page="examples/index.html"
    examples_header=head("EXAMPLE DASHBOARD","示例看板","四套 Skill 实际渲染样例 · 支持左右翻页阅读、查看 HTML、逐张 PNG 与完整 ZIP；不计入正式发布进度。")
    examples_metrics='<div class="metrics compact">'+metric("设计样例",len(examples))+metric("示例卡片",sum(len(x["files"]) for x in examples))+metric("平台默认","小红书")+metric("线上可用笔记",variant_count)+'</div>'
    write(out,page,"示例看板","数学笔记设计样例、HTML 阅读与 PNG/ZIP 下载",examples_header+examples_metrics+''.join(assets_gallery(page,x) for x in examples),"examples",breadcrumb(page,[("示例看板",None)]))
    from catalog import jsonl,csv_text
    data=out/"data";data.mkdir()
    (data/"knowledge_points.jsonl").write_text(jsonl(rows),encoding="utf-8")
    (data/"knowledge_points.csv").write_bytes(csv_text(rows).encode("utf-8"))
    shutil.copytree(DATA/"views",data/"views")
    shutil.copytree(DATA/"topics",data/"by-grade-jsonl")
    shutil.copyfile(DATA/"taxonomy.json",data/"taxonomy.json")
    stats={"topics":len(rows),"published_topics":done,"published_variants":variant_count,"published_images":images,"planned_variant_slots":len(rows)*6,"editorial_outlines":sum(r["source"].get("description_origin")=="editorial_outline" for r in rows),"missing_descriptions":sum(not r["description"] for r in rows),"published_by_language":{l:sum(language_slot(a["language"])==l for v in pub.values() for a in v) for l in LANGUAGE_SLOTS},"published_by_platform":{p:sum(a["platform"]==p for v in pub.values() for a in v) for p in PLATFORM_SLOTS},"draft_variants":work["draft"],"reviewing_variants":work["reviewing"],"auto_available_variants":work["auto_available"],"editorial_published_variants":work["editorial_published"],"demo_decks":len(examples),"demo_images":sum(len(x["files"]) for x in examples),"units":len(units),"domains":len(domains),"grade_groups":len(grades),"domain_grade_groups":len({(r["domain"],group(r)) for r in rows}),"dependency_edges":edge_count,"prerequisite_candidates":candidate_count,"by_stage":{s:{"total":len(rr),"published":sum(r["id"] in pub for r in rr)} for s,rr in stages.items()},"by_domain":{d:{"total":len(rr),"published":sum(r["id"] in pub for r in rr)} for d,rr in domains.items()}}
    (data/"note-paths.json").write_text(json.dumps({r["id"]:note_dir(r).relative_to(ROOT).as_posix() for r in rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    stats.update({k:v for k,v in production.items() if k not in ("source","blocked")})
    (data/"production-status.json").write_text(json.dumps(production,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (data/"publication-status.json").write_text(json.dumps(variants,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (data/"stats.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    write(out,"404.html","页面未找到","返回数学知识库",head("404","这个页面还没有找到","请回到知识库，按标题或知识点 ID 搜索。")+link("404.html","catalog/index.html","返回知识库","button"))
    urls=[SITE_URL+quote(p.relative_to(out).as_posix().removesuffix("index.html"),safe="/") for p in sorted(out.rglob("index.html"))]
    sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join("<url><loc>"+xml_escape(u)+"</loc></url>" for u in urls)+"\n</urlset>\n"
    (out/"sitemap.xml").write_text(sitemap,encoding="utf-8")
    (out/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+SITE_URL+"sitemap.xml\n",encoding="utf-8")
    print(json.dumps(stats,ensure_ascii=False))
if __name__=="__main__":main()
