"""Explicit claim conflict fixtures; not a comprehensive bilingual proof."""
import unittest
from scripts.semantic_parity import conflicts

class SemanticParityTests(unittest.TestCase):
    def deck(self,a,b,field="lead"):
        return {"zh-CN":{"cards":[{field:a}]},"en":{"cards":[{field:b}]}}
    def test_opposite_claims(self):
        for a,b,code in [
            ("5 大于 3","5 is less than 3","SEMANTIC_COMPARISON"),
            ("增加 20%","Decrease by 20%","SEMANTIC_PERCENT_CHANGE"),
            ("至少 3 个","At most 3","SEMANTIC_BOUND"),
            ("长度是 5 cm","Length is 5 m","SEMANTIC_LENGTH_UNIT"),
        ]:
            with self.subTest(code=code):
                self.assertIn(code,[x["code"] for x in conflicts(self.deck(a,b))])
    def test_matched_and_unknown(self):
        for a,b in [("5 大于 3","5 is greater than 3"),("长度 5 厘米","Length 5 cm"),("面积 5 cm²","Area 5 m²"),("至少 3 个","3 or more"),("增加 20%","Do not decrease by 20%")]:
            self.assertEqual(conflicts(self.deck(a,b)),[])
    def test_mathml_unit(self):
        a="<math><mn>5</mn><mtext>厘米</mtext></math>"
        b="<math><mn>5</mn><mtext>m</mtext></math>"
        self.assertEqual(conflicts(self.deck(a,b,"formula"))[0]["code"],"SEMANTIC_MATHML_UNIT")
