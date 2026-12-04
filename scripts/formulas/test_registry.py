import sys,tempfile,unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts/formulas'))
from compile_registry import numeric_ast,numeric_verdict,compile_registry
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
