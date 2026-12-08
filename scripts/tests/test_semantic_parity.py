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

    def test_measurement_v2_advisory_scope(self):
        from scripts.semantic_parity import measurement_advisories
        for a,b in [("面积 5 平方厘米","Area 5 m²"),("体积 3 cm³","Volume 3 dm³"),("时间 5 分钟","Time 5 hours"),("质量 5 千克","Mass 5 g")]:
            with self.subTest(a=a,b=b):
                report=measurement_advisories(self.deck(a,b))
                self.assertEqual(len(report),1)
                self.assertFalse(report[0]["blocking"])
        for a,b in [("面积 5 平方厘米","Area 5 cm²"),("1 米","100 cm"),("速度 5 m/s","Speed 5 km/h"),("速度 5 m / s","Speed 5 km / h"),("3 cm²","3 cm^2"),("5 分钟","5 minutes")]:
            self.assertEqual(measurement_advisories(self.deck(a,b)),[],(a,b))
    def test_compound_v1_not_partially_matched(self):
        self.assertEqual(conflicts(self.deck("速度 5 m / s","Speed 5 km / h")),[])

    def test_solution_count_and_symbolic_claim_advisories(self):
        from scripts.semantic_parity import claim_advisories
        for a,b in [("有且仅有一个解","No solution"),("无解","Exactly one solution"),("有无限多个解","Has exactly one solution")]:
            self.assertEqual(claim_advisories(self.deck(a,b))[0]["code"],"SEMANTIC_SOLUTION_COUNT")
        for a,b in [("有唯一解","Has a unique solution"),("是否有唯一解？","No solution"),("无解","Does not have exactly one solution"),("若无解","No solution")]:
            self.assertEqual(claim_advisories(self.deck(a,b)),[])
        b=self.deck("a","b")
        b["zh-CN"]["cards"][0]["symbolic_claim"]={"domain":{"kind":"interval","left_open":True}}
        b["en"]["cards"][0]["symbolic_claim"]={"domain":{"kind":"interval","left_open":False}}
        self.assertEqual(claim_advisories(b)[0]["differing_fields"],["domain"])
