import json, math, sys, unittest, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from parameterized_figures import render, validate, SPECS
from build import build
NS={'s':'http://www.w3.org/2000/svg'}
CASES=json.loads((ROOT/'evals/parameterized-cases.json').read_text(encoding='utf-8'))


class ParameterizedFigures(unittest.TestCase):
    def test_all_families_and_build(self):
        self.assertEqual(set(SPECS),{v['kind'] for v in CASES})
        for spec in CASES:
            for language in ('zh-CN','en','en-GB'):
                with self.subTest(spec=spec,language=language):
                    svg=render(spec,'fig1',language)
                    self.assertEqual(svg,render(spec,'fig1',language))
                    root=ET.fromstring(svg)
                    self.assertTrue(root.get('aria-label'))
                    if language!='zh-CN':
                        self.assertNotRegex(svg,r'[\u3400-\u9fff]')
                    d={'title':'Diagram','series':'Math','stage':'high-school','language':language,'platform':'xiaohongshu','mode':'editorial','cards':[{'layout':'visual','title':'Diagram','figure_spec':spec,'caption':'Example'}]}
                    self.assertIn(svg,build(d))

    def test_invalid(self):
        for spec in [
            {'kind':'clock','hour':24,'minute':0},
            {'kind':'clock','hour':True,'minute':0},
            {'kind':'clock','hour':1,'minute':0,'svg':'<script/>'},
            {'kind':'fraction-circle','numerator':4,'denominator':3},
            {'kind':'ruler','start':15,'length':10},
            {'kind':'reciprocal-function','k':0},
            {'kind':'logarithmic-function','base':1},
            {'kind':'linear-function','m':float('nan'),'b':0},
            {'kind':'ellipse','a':2,'b':3},
            {'kind':'normal-interval','mu':0,'sigma':1,'z_low':2,'z_high':1},
            {'kind':'integral-area','a':2,'b':2},
            {'kind':'space-vector','x':0,'y':0,'z':0},
            {'kind':'probability-tree','p':1.1,'q_given_a':0,'q_given_not_a':0},
        ]:
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError): validate(spec)
        d={'title':'Diagram','series':'Math','cards':[{'layout':'visual','title':'Diagram','figure':'projection','figure_spec':CASES[0]}]}
        with self.assertRaises(ValueError):build(d)

    def test_boundaries_and_questions(self):
        import itertools
        from parameterized_figures import ticks
        for spec in CASES:
            if spec['kind'] in {'boxplot-eight','truncated-bar-pair'}:
                # These have coupled bounds; exercise valid and invalid combinations separately.
                continue
            rule=SPECS[spec['kind']]
            choices=[]
            for key,c in rule['properties'].items():
                if key=='kind' or key not in spec:continue
                vals=c.get('enum', [False,True] if c.get('type')=='boolean' else [c.get('minimum'),c.get('maximum')])
                choices.append((key,vals))
            accepted=0
            for values in itertools.product(*(v for _,v in choices)):
                candidate=dict(spec,**dict(zip((k for k,_ in choices),values)))
                try:validate(candidate)
                except ValueError:continue
                accepted+=1
                root=ET.fromstring(render(candidate,'edge','en'))
                self.assertNotRegex(ET.tostring(root,encoding='unicode'),r'(?i)(?:="| )[-+]?(?:nan|inf)(?:[ "])')
            self.assertGreaterEqual(accepted,1,spec)
        self.assertEqual(ticks(-2,2),[-2,-1,0,1,2])
        root=ET.fromstring(render({'kind':'number-line','start':3,'delta':4,'question':True},'test','en'))
        self.assertNotIn('7',[e.text for e in root.findall('.//s:text',NS)])
        for spec in [{'kind':'reciprocal-function','k':1e-12},{'kind':'parabola','a':1e-12}]:
            with self.assertRaises(ValueError):validate(spec)
        for spec,answer in [
            ({'kind':'number-line','start':3,'delta':4},'= 7'),
            ({'kind':'rmb','yuan':20,'count':3},'= ¥60'),
            ({'kind':'ruler','start':3,'length':7},'= 7 cm'),
            ({'kind':'fraction-circle','numerator':3,'denominator':8},'3/8'),
            ({'kind':'area-grid','rows':3,'columns':4},'= 12'),
            ({'kind':'planting','intervals':5,'spacing':2,'ends':'both'},'Trees: 6'),
            ({'kind':'inscribed-angle','central_degrees':80},'40°'),
        ]:
            shown=render(spec,'test','en'); hidden=render(dict(spec,question=True),'test','en')
            self.assertIn(answer,shown); self.assertNotIn(answer,hidden); self.assertIn('?',hidden)
            with self.assertRaises(ValueError):validate(dict(spec,question=1))

    def test_grouped_bar_chart(self):
        spec=next(x for x in CASES if x['kind']=='grouped-bar-chart')
        for lang in ('zh-CN','en'):
            svg=render(dict(spec,question=True),'bar',lang)
            root=ET.fromstring(svg)
            bars=root.findall('.//s:g[@data-series]/s:rect',NS)
            self.assertEqual(len(bars),4)
            for b,v in zip(bars,(8,6,4,10)):
                self.assertAlmostEqual(float(b.get('height')),270*v/12,places=3)
                self.assertAlmostEqual(float(b.get('y'))+float(b.get('height')),365,places=3)
            self.assertTrue(all(float(a.get('x'))+float(a.get('width'))<float(b.get('x')) for a,b in zip(bars,bars[1:])))
            self.assertEqual([t.text for t in root.findall('.//s:g[@data-series]/s:text',NS)],['A','B','A','B'])
            self.assertIn('Reading' if lang=='en' else '阅读',svg)
            shown=ET.fromstring(render(spec,'bar',lang))
            self.assertEqual([t.text for t in shown.findall('.//s:g[@data-series]/s:text',NS)],['A','8','B','6','A','4','B','10'])
        for patch in ({'a1':13},{'tick_step':5},{'tick_step':12},{'a1':True},{'categories':'<svg>'},{'question':1}):
            with self.assertRaises(ValueError):validate(dict(spec,**patch))

    def test_computed_statistics(self):
        from parameterized_figures import boxplot_summary
        box=next(x for x in CASES if x['kind']=='boxplot-eight')
        self.assertEqual(boxplot_summary(box),{'five':[2,4.5,8,11,15],'iqr':6.5,'whiskers':[2,15],'outliers':[]})
        out=dict(box,v8=100,whiskers='tukey-1.5-iqr')
        self.assertEqual(boxplot_summary(out)['whiskers'],[2,12])
        self.assertEqual(boxplot_summary(out)['outliers'],[100])
        self.assertEqual(boxplot_summary(dict(box,**{f'v{i}':4 for i in range(1,9)}))['iqr'],0)
        self.assertEqual(boxplot_summary(dict(box,v1=15,v8=2)),boxplot_summary(box))
        cut=next(x for x in CASES if x['kind']=='truncated-bar-pair')
        svg=ET.fromstring(render(cut,'cut','en'))
        bars=svg.findall('.//s:g[@data-panel]/s:rect',NS)
        self.assertEqual(len(bars),4)
        h=[float(b.get('height')) for b in bars]
        self.assertAlmostEqual(h[1]/h[0],100/90,places=4)
        self.assertAlmostEqual(h[3]/h[2],2,places=4)
        self.assertTrue(all(abs(float(b.get('height'))+float(b.get('y'))-340)<.002 for b in bars))
        for patch in ({'baseline':90},{'y_max':95},{'right_step':9},{'left_step':100},{'a':True},{'a':100}):
            with self.assertRaises(ValueError):validate(dict(cut,**patch))

    def test_geometry_and_probability(self):
        root=ET.fromstring(render({'kind':'clock','hour':10,'minute':37},'test'))
        hands={e.get('data-hand'):float(e.get('data-angle')) for e in root.findall('.//s:line',NS) if e.get('data-hand')}
        self.assertEqual(hands,{'hour':318.5,'minute':222.0})
        svg=render({'kind':'fraction-circle','numerator':3,'denominator':8},'test')
        self.assertEqual(svg.count('fill="var(--accent)" stroke="var(--ink)"'),3)
        self.assertEqual(svg.count('fill="var(--surface)" stroke="var(--ink)"'),5)
        self.assertIn('0.6827',render({'kind':'normal-interval','mu':10,'sigma':2,'z_low':-1,'z_high':1},'test'))
        self.assertIn('0.28',render({'kind':'probability-tree','p':.4,'q_given_a':.7,'q_given_not_a':.2},'test'))
        self.assertIn('A = 3',render({'kind':'integral-area','a':-1,'b':2},'test'))


if __name__=='__main__':
    unittest.main()
