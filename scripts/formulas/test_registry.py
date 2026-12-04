import sys,tempfile,unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts/formulas'))
from compile_registry import numeric_ast,numeric_verdict,compile_registry,evaluate
from symbolic_checks import verify
class FormulaRegistryTests(unittest.TestCase):
    def test_exact_ast(self):
        self.assertEqual(numeric_verdict(numeric_ast('0.1 + 0.2 = 0.3'))['status'],'TRUE')
        self.assertEqual(numeric_verdict(numeric_ast('2.080 = 2.08 = 2.8'))['relations_true'],[True,False])
        self.assertEqual(numeric_verdict(numeric_ast('(2/3) ÷ (3/4) = 8/9'))['status'],'TRUE')
    def test_full_source_and_status(self):
        files,s=compile_registry()
        self.assertGreater(s['topics'],0)
        self.assertEqual(sum(s['statuses'].values()),s['entries'])
        self.assertGreater(s['statuses']['VERIFIED_SYMBOLIC'],0)
        self.assertEqual(sum(len(v.splitlines()) for k,v in files.items() if k.startswith('records/')),s['entries'])

    def test_reject_invalid_numeric_relations(self):
        for c in [
            {'kind':'numeric-relation','terms':[1,1,2],'relations':['eq']},
            {'kind':'numeric-relation','terms':[1,1],'relations':[]},
            {'kind':'numeric-relation','terms':[['add',1],1],'relations':['eq']},
            {'kind':'numeric-relation','terms':[True,1],'relations':['eq']},
        ]:
            with self.assertRaises(ValueError):numeric_verdict(c)
        with self.assertRaises(ValueError):numeric_ast('2/3 ÷ 3/4 = 8/9')
        huge=['pow',['pow',['pow',10,8],8],8]
        with self.assertRaises(ValueError):evaluate(huge)
    def test_new_symbolic_types(self):
        r={'kind':'real','exclude':[]}
        for claim in [
            {'kind':'derivative','variables':['x'],'domain':r,'lhs':['pow','x',2],'rhs':['mul',2,'x']},
            {'kind':'antiderivative','variables':['x'],'domain':r,'lhs':['mul',2,'x'],'rhs':['pow','x',2]},
            {'kind':'definite-integral','variables':['x'],'domain':{'kind':'interval','lower':0,'upper':1,'left_open':False,'right_open':False,'exclude':[]},'lhs':'x','rhs':['div',1,2]},
            {'kind':'equation-solutions','variables':['x'],'domain':r,'lhs':['pow','x',2],'rhs':4,'solutions':[-2,2]},
        ]:
            self.assertEqual(verify(claim)['status'],'PROVED')
    def test_generated_query(self):
        from query_registry import lookup
        import tempfile
        files,_=compile_registry()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            rel='primary/g01.jsonl'
            p=root/'data/topics'/rel;p.parent.mkdir(parents=True)
            p.write_bytes((ROOT/'data/topics'/rel).read_bytes())
            p=root/'data/formulas/records'/rel;p.parent.mkdir(parents=True)
            p.write_text(files['records/'+rel],encoding='utf-8')
            rows=lookup('PRI-G01-S1-C02-004',root,True,True)
            self.assertEqual(len(rows),3)
            data=p.read_text();p.write_text(data.replace('"rhs":"a"','"rhs":0',1),encoding='utf-8')
            with self.assertRaises(ValueError):lookup('PRI-G01-S1-C02-004',root,True)

    def test_assumption_registry(self):
        files,s=compile_registry()
        self.assertGreater(s['verified_by_kind']['inequality'],0)
        self.assertEqual(sum(s['semantic_candidates'].values()),s['entries'])
        rows=[json.loads(line) for line in files['records/primary/g05.jsonl'].splitlines()]
        row=next(x for x in rows if x['source']['topic_id']=='PRI-G05-S2-C04-001' and x['source']['index']==1)
        self.assertEqual(row['status'],'VERIFIED_SYMBOLIC')
        self.assertEqual(row['statements'][0]['assumptions'],[{'kind':'ne','lhs':'c','rhs':0}])
        self.assertTrue(row['semantic_triage']['review_required'])
