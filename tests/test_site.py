import hashlib, json, re, sys, unittest, zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load, views, group, note_dir, variant_id
from scaffold import scaffold
from build_site import read_cards, key, unit_id
SITE=ROOT/"_site"
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in {"href","src"} and v:self.links.append(v)
class TestLibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load();cls.stats=json.loads((SITE/"data/stats.json").read_text(encoding="utf-8"))
    def test_auto_publication_matches_complete_assets(self):
        expected={}
        for path in (ROOT/"notes").rglob("publication.json"):
            record=json.loads(path.read_text(encoding="utf-8"))
            if all((path.parent/name).is_file() for name in ("content.json","note.html","png/manifest.json")):
                expected[(record["topic_id"],record["variant"])]=record["status"]
        actual={(v["topic_id"],v["variant"]):v["status"] for v in json.loads((SITE/"data/publication-status.json").read_text(encoding="utf-8")) if v["available"]}
        self.assertEqual(actual,expected)
        self.assertEqual(self.stats["published_variants"],len(expected))
        self.assertEqual(self.stats["published_topics"],len({topic for topic,_ in expected}))
        self.assertEqual(self.stats["auto_available_variants"],sum(s!="published" for s in expected.values()))
        self.assertEqual(self.stats["editorial_published_variants"],sum(s=="published" for s in expected.values()))
        for (topic,variant),state in expected.items():
            route=SITE/"downloads"/topic/variant
            for name in ("note.html","card-01.png","images.zip"):
                self.assertTrue((route/name).is_file(),(topic,variant,name))
            page=(SITE/"topics"/topic/"index.html").read_text(encoding="utf-8")
            self.assertIn("downloads/"+topic+"/"+variant+"/note.html",page)
            if state!="published":self.assertIn("自动上线 / 审核未完成",page)
    def test_production_status_and_all_live_routes(self):
        from pages_provenance import production_routes
        statuses=json.loads((SITE/"data/publication-status.json").read_text(encoding="utf-8"))
        production=json.loads((SITE/"data/production-status.json").read_text(encoding="utf-8"))
        routes=production_routes(statuses,self.stats)
        self.assertEqual(sum(p.endswith("/note.html") for p in routes),self.stats["published_variants"])
        self.assertEqual(sum(p.endswith("/images.zip") for p in routes),self.stats["published_variants"])
        self.assertEqual(sum(p.endswith(".png") for p in routes),self.stats["published_images"])
        self.assertTrue(all((SITE/p).is_file() for p in routes))
        self.assertEqual(production["blocked_topics"],len(production["blocked"]))
        self.assertEqual(production["produced_topics"],self.stats["published_topics"])
        self.assertEqual(production["automated_asset_validated_variants"],self.stats["published_variants"])
        self.assertEqual(production["editorial_approved_variants"],self.stats["editorial_published_variants"])
        raw=json.loads((ROOT/"data/production-blocked.json").read_text(encoding="utf-8"))
        self.assertEqual(production["snapshot_blocked_topics"],len(raw["blocked"]))
        self.assertEqual(production["asset_complete_snapshot_topics"],len(raw["blocked"])-len(production["blocked"]))
        self.assertFalse(production["is_live_queue"])
        self.assertIn("0 不代表本地队列无 BLOCKED",(SITE/"dashboard/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("error",production)
    def test_catalog(self):
        views(self.rows)
        self.assertEqual(len(self.rows),len({r["id"] for r in self.rows}))
        report=json.loads((ROOT/"data/review-report.json").read_text(encoding="utf-8"))
        self.assertEqual(len(self.rows),report["record_count"])
        self.assertEqual(scaffold(self.rows),len(self.rows)*6)
        self.assertEqual(variant_id("wechat","en-GB"),"wechat-en")
        self.assertEqual(self.stats["topics"],len(self.rows))
    def test_pages(self):
        self.assertEqual(len(list((SITE/"topics").glob("*/index.html"))),len(self.rows))
        self.assertEqual(len(list((SITE/"units").glob("*/index.html"))),len({key(r) for r in self.rows}))
        for path in ["index.html","catalog/index.html","dashboard/index.html","examples/index.html","404.html"]:
            self.assertTrue((SITE/path).is_file(),path)
        for d,g in {(r["domain"],group(r)) for r in self.rows}:
            self.assertTrue((SITE/"domains"/d/g/"index.html").is_file(),(d,g))
        self.assertEqual(self.stats["domain_grade_groups"],len({(r["domain"],group(r)) for r in self.rows}))
        for r in self.rows:
            p=SITE/"topics"/r["id"]/"index.html"
            self.assertTrue(p.is_file())
            self.assertIn(r["id"],p.read_text(encoding="utf-8"))
    def test_internal_links(self):
        failures=[]
        for p in SITE.rglob("*.html"):
            if p.name=="note.html":continue
            parser=Links();parser.feed(p.read_text(encoding="utf-8"))
            for v in parser.links:
                url=urlsplit(v)
                if url.scheme or url.netloc or not url.path:continue
                target=(p.parent/unquote(url.path)).resolve()
                if not target.is_relative_to(SITE.resolve()) or not target.exists():
                    failures.append((str(p.relative_to(SITE)),v))
        self.assertFalse(failures,failures[:20])
    def test_png_zip(self):
        demo=production=0
        for p in (SITE/"downloads").rglob("manifest.json"):
            m=json.loads(p.read_text(encoding="utf-8"))
            names=read_cards(p.parent,m)
            with zipfile.ZipFile(p.parent/"images.zip") as z:
                self.assertEqual(z.namelist(),names)
                for n in names:self.assertEqual(z.read(n),(p.parent/n).read_bytes())
            if p.relative_to(SITE).parts[1]=="demo":demo+=len(names)
            else:production+=len(names)
        self.assertEqual(demo,self.stats["demo_images"])
        self.assertEqual(production,self.stats["published_images"])
    def test_download_guard(self):
        import tempfile, shutil
        source=SITE/"downloads/demo/primary-fractions"
        with tempfile.TemporaryDirectory() as tmp:
            dst=Path(tmp)/"bad";shutil.copytree(source,dst)
            m=json.loads((dst/"manifest.json").read_text())
            (dst/"card-01.png").write_bytes(b"not PNG")
            with self.assertRaises(ValueError):read_cards(dst,m)
    def test_corrupt_png_with_matching_manifest_rejected(self):
        import tempfile, shutil
        source=SITE/"downloads/demo/primary-fractions"
        with tempfile.TemporaryDirectory() as tmp:
            dst=Path(tmp)/"bad";shutil.copytree(source,dst)
            m=json.loads((dst/"manifest.json").read_text(encoding="utf-8"))
            p=dst/"card-01.png"
            p.write_bytes(p.read_bytes()[:24])
            m["files"][0]["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
            with self.assertRaises(ValueError):read_cards(dst,m)

    def test_reader_assets_preserve_mathml(self):
        html=(SITE/"downloads/demo/primary-fractions/note.html").read_text(encoding="utf-8")
        raw=(ROOT/".pi/skills/math-note-design/examples/rendered/primary-fractions.html").read_text(encoding="utf-8")
        self.assertIn("note-reader.js",html)
        self.assertIn("note-reader.css",html)
        self.assertIn("data-reader-back=",html)
        self.assertIn("data-reader-zip=",html)
        self.assertEqual(html.count('<article class="card '),raw.count('<article class="card '))
        self.assertEqual(html.count("<math"),raw.count("<math"))
        self.assertTrue((SITE/"assets/note-reader.js").is_file())
        self.assertTrue((SITE/"assets/note-reader.css").is_file())
        self.assertIn('data-reader-back="../../../examples/index.html"',html)
    def test_minimal_home_and_corner_dashboards(self):
        html=(SITE/"index.html").read_text(encoding="utf-8")
        self.assertEqual(html.count('class="home-choice '),2)
        for dest in ['catalog/index.html','stages/primary/index.html',
                     'stages/junior/index.html','stages/senior/index.html',
                     'a-level/index.html','grades/primary/olympiad/index.html',
                     'stages/cross-level/index.html']:
            self.assertIn('href="'+dest+'"',html)
        self.assertIn('class="corner-entry corner-example"',html)
        self.assertIn('class="corner-entry corner-dashboard"',html)
        self.assertIn('target="_blank"',html)
        self.assertNotIn('KNOWLEDGE DOMAINS',html)
        examples=(SITE/"examples/index.html").read_text(encoding="utf-8")
        self.assertIn("示例看板",examples)
        self.assertIn("示例卡片",examples)
    def test_statistics(self):
        s=self.stats
        self.assertEqual(sum(x["total"] for x in s["by_stage"].values()),s["topics"])
        self.assertEqual(sum(x["total"] for x in s["by_domain"].values()),s["topics"])
        self.assertIs(type(s["published_topics"]),int)
        self.assertLessEqual(s["published_topics"],s["published_variants"])
        self.assertEqual(s["published_topics"],sum(x["published"] for x in s["by_stage"].values()))
        self.assertEqual(s["planned_variant_slots"],len(self.rows)*6)
        outlines=[r for r in self.rows if r["source"].get("description_origin")=="editorial_outline"]
        self.assertGreaterEqual(len(outlines),106)
        self.assertTrue(all(r["description"] and r["source"]["original_description"] is None for r in outlines))
        self.assertEqual(s["editorial_outlines"],len(outlines))
        self.assertEqual(s["missing_descriptions"],sum(not r["description"] for r in self.rows))
        self.assertEqual(sum(s["published_by_language"].values()),s["published_variants"])
        self.assertEqual(sum(s["published_by_platform"].values()),s["published_variants"])
if __name__=="__main__":unittest.main()
