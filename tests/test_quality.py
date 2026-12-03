"""Regression checks for the 2026-12-03 quality audit fixes."""
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from catalog import load,views
from site_markup import render_description, render_formula
SITE=ROOT/"_site"


class QualityRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load()
        cls.byid={r["id"]:r for r in cls.rows}

    def test_complex_root_principal_value_and_zero(self):
        r=self.byid["SEN-G11-S2-C13-004"]
        combined=r["description"]+" ".join(r["formulas"])
        self.assertIn("√(−1)=i",combined)
        self.assertIn("w=±i√a",combined)
        self.assertIn("z=0",combined)
        self.assertIn("只有一个不同的",combined)
        self.assertNotIn("√(-1) = ±i",combined)
        self.assertNotIn("√(−1)=±i",combined)
        self.assertEqual(1j*1j,-1)
        self.assertEqual((-1j)*(-1j),-1)

    def test_arg_division_probability_conditions(self):
        complex_geo=self.byid["SEN-G11-S2-C13-002"]
        complex_div=self.byid["SEN-G11-S2-C13-003"]
        frequency=self.byid["JUN-G08-S2-C23-004"]
        self.assertIn("z=0",complex_geo["description"])
        self.assertIn("a≠0",complex_geo["description"])
        self.assertIn("象限",complex_geo["description"])
        self.assertIn("c²+d²>0",complex_div["description"])
        self.assertIn("相互独立",frequency["description"])
        self.assertIn("有限次",frequency["description"])

    def test_derived_exports_match(self):
        views(self.rows)

    def test_owner_wechat_brand_and_docs(self):
        pi=json.loads((ROOT/".pi/skills/math-note-design/assets/profiles.json").read_text(encoding="utf-8"))
        claude=json.loads((ROOT/".claude/skills/math-note-design/assets/profiles.json").read_text(encoding="utf-8"))
        self.assertEqual(pi,claude)
        channel=pi["platforms"]["wechat"]
        self.assertEqual(channel["name"],"上海初高中数学直通车")
        self.assertEqual(channel["id"],"emptyandbetter")
        readme=(ROOT/"README.md").read_text(encoding="utf-8")
        agents=(ROOT/"AGENTS.md").read_text(encoding="utf-8")
        for document in (readme,agents):
            self.assertIn(channel["name"],document)
            self.assertIn(channel["id"],document)
            self.assertNotIn("WeChat with neutral project branding",document)
            self.assertNotIn("微信页脚使用中性 Math Notes",document)
        report=json.loads((ROOT/"data/review-report.json").read_text(encoding="utf-8"))
        self.assertEqual(len(self.rows),report["record_count"])
        self.assertIn(f'{len(self.rows)} 个知识点目录 × 6 槽位',readme)
        self.assertNotIn("740 个知识点目录 × 6",readme)

    def test_safe_editorial_rendering(self):
        sample="# Chapter\n\n- **Proof:** use x<2 and "+chr(96)+"a²"+chr(96)+"\n\n| Claim | Domain |\n| --- | --- |\n| a&b | x>0 |"
        out=render_description(sample)
        self.assertIn("<h3>Chapter</h3>",out)
        self.assertIn("<strong>Proof:</strong>",out)
        self.assertIn("<code>a²</code>",out)
        self.assertIn("<table>",out)
        self.assertIn("a&amp;b",out)
        evil=render_description("<script>alert(1)</script>")
        self.assertNotIn("<script>",evil)
        self.assertIn("&lt;script&gt;",evil)
        self.assertIn('role="math"',render_formula("x<y"))
        self.assertIn("x&lt;y",render_formula("x<y"))

    def test_a_level_routes_and_unchanged_topics(self):
        alevel=[r for r in self.rows if r["kind"]=="a_level"]
        self.assertGreaterEqual(len(alevel),180)
        self.assertTrue((SITE/"a-level/index.html").is_file())
        for code in ["p1","p2","p3","m1","s1","s2"]:
            file=SITE/f"a-level/{code}/index.html"
            self.assertTrue(file.is_file(),file)
            self.assertIn("A-Level",file.read_text(encoding="utf-8"))
        main=(SITE/"index.html").read_text(encoding="utf-8")
        self.assertIn("Cambridge A-Level",main)
        self.assertIn('href="a-level/index.html"',main)
        self.assertTrue((SITE/"topics/ALE-P3-C09-07/index.html").is_file())
        self.assertIn("A-Level 9709",(SITE/"topics/ALE-P3-C09-07/index.html").read_text(encoding="utf-8"))

    def test_metadata_and_sitemap(self):
        sitemap=SITE/"sitemap.xml"
        self.assertTrue(sitemap.is_file())
        root=ET.fromstring(sitemap.read_text(encoding="utf-8"))
        ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls=[node.text for node in root.findall("s:url/s:loc",ns)]
        self.assertIn("https://1998x-stack.github.io/math-notes/",urls)
        self.assertIn("https://1998x-stack.github.io/math-notes/a-level/p3/",urls)
        self.assertIn("https://1998x-stack.github.io/math-notes/topics/SEN-G11-S2-C13-004/",urls)
        self.assertEqual(len(urls),len(list(SITE.rglob("index.html"))))
        self.assertTrue((SITE/"robots.txt").is_file())
        for path in ["index.html","catalog/index.html","a-level/index.html","topics/ALE-P1-C01-01/index.html"]:
            data=(SITE/path).read_text(encoding="utf-8")
            self.assertIn('rel="canonical"',data)
            self.assertIn('property="og:title"',data)
            self.assertIn('property="og:url"',data)
            self.assertEqual(data.count("<h1>"),1)
        self.assertIn('name="robots" content="noindex"',(SITE/"404.html").read_text(encoding="utf-8"))

    def test_p1_contract_collapsed_and_math_state_localized(self):
        text=(SITE/"topics/ALE-P1-C01-01/index.html").read_text(encoding="utf-8")
        self.assertIn("<details",text)
        self.assertIn("展开教学核验提纲",text)
        self.assertIn("<table>",text)
        self.assertIn("数学内容待人工复核",text)
        self.assertNotIn("数学内容审核：not_reviewed",text)


if __name__=="__main__":
    unittest.main()
