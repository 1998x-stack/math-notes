"""Regression tests for evidence-backed recovery drafts; no queue or note mutations."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.bundle import validate_bundle
from scripts.core import SKILL

CANDIDATES = Path(__file__).resolve().parents[1] / "recovery_candidates"
IDS = ("PRI-G01-S1-C04-001", "PRI-G01-S2-C04-001")
ROUTING = {"stage": "primary", "mode": "student-feed", "content_type": "notes"}

def load(topic):
    return json.loads((CANDIDATES / (topic + ".json")).read_text(encoding="utf-8"))

class RecoveryCandidateTests(unittest.TestCase):
    def test_bilingual_schema_and_communication(self):
        for topic in IDS:
            bundle = load(topic)
            with self.subTest(topic=topic):
                validate_bundle(bundle, {"routing": ROUTING})
                for language, deck in bundle.items():
                    with self.subTest(language=language), tempfile.TemporaryDirectory() as tmp:
                        source = Path(tmp) / "content.json"
                        source.write_text(json.dumps(deck, ensure_ascii=False), encoding="utf-8")
                        result = subprocess.run(
                            [sys.executable, str(SKILL / "scripts" / "communication.py"), str(source)],
                            capture_output=True, text=True, timeout=30, check=False,
                        )
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        self.assertEqual(json.loads(result.stdout)["status"], "PASS")

    def test_counting_scope_and_concrete_counts(self):
        for deck in load(IDS[0]).values():
            cards = deck["cards"]
            with self.subTest(language=deck["language"]):
                for index, expected in ((1, list(range(1, 21))), (2, list(range(20, 0, -1))),
                                        (3, list(range(2, 21, 2)))):
                    actual = [int(n.strip()) for b in cards[index]["blocks"] for n in b["text"].split(",")]
                    self.assertEqual(actual, expected)
                sticks = cards[4]["figure_scene"]["objects"]
                self.assertEqual(sum(o["kind"] == "segment" for o in sticks), 10)
                for index, expected in ((5, 1), (6, 5), (8, 8)):
                    objects = cards[index]["figure_scene"]["objects"]
                    self.assertEqual(sum(o["kind"] == "circle" and o["center"].startswith("B") for o in objects), 1)
                    self.assertEqual(sum(o["kind"] == "circle" and o["center"].startswith("D") for o in objects), expected)
                self.assertEqual(cards[7]["question_id"], cards[8]["answer_to"])

    def test_zero_ones_boundary_and_reverse_conversions(self):
        for lang, deck in load(IDS[0]).items():
            recap = deck["cards"][-1]
            self.assertEqual(recap["purpose"], "recap")
            self.assertEqual([b["title"] for b in recap["blocks"]], ["10", "20"])
            self.assertEqual([b["text"] for b in recap["blocks"]],
                             ["1个十，0个一。", "2个十，0个一。"] if lang == "zh-CN"
                             else ["1 ten and 0 ones.", "2 tens and 0 ones."])
        for lang, deck in load(IDS[1]).items():
            q, answer = deck["cards"][8:10]
            self.assertEqual(q["question_id"], answer["answer_to"])
            self.assertEqual(len(q["blocks"]), 1)
            self.assertEqual(len(answer["blocks"]), 1)
            self.assertEqual(answer["blocks"][0]["text"],
                             "20角 = 2元；30分 = 3角。" if lang == "zh-CN"
                             else "20 jiao = 2 yuan; 30 fen = 3 jiao.")

    def test_transfer_practice_and_feedback(self):
        for i, topic in enumerate(IDS):
            for lang, deck in load(topic).items():
                with self.subTest(topic=topic, language=lang):
                    q, answer = deck["cards"][-3:-1]
                    self.assertEqual(q["purpose"], "practice")
                    self.assertEqual(answer["purpose"], "answer")
                    self.assertEqual(q["question_id"], answer["answer_to"])
                    if i == 0:
                        self.assertEqual(answer["lead"], "15, 17, 19")
                        self.assertEqual([b-a for a,b in zip([15,17], [17,19])], [2,2])
                        self.assertEqual(deck["cards"][8]["caption"],
                                         "十位1颗，个位8颗。" if lang == "zh-CN" else
                                         "1 bead in the tens place, 8 in the ones place.")
                    else:
                        self.assertEqual(answer["lead"],
                                         "2元 = 20角；20角 + 3角 = 23角。" if lang == "zh-CN" else
                                         "2 yuan = 20 jiao; 20 jiao + 3 jiao = 23 jiao.")
                        self.assertEqual(2*10+3, 23)
                        self.assertEqual(divmod(23,10), (2,3))

    def test_rmb_scope_and_feedback(self):
        bundle = load(IDS[1])
        for lang, deck in bundle.items():
            with self.subTest(language=lang):
                cards = deck["cards"]
                example = cards[5]["takeaway"]
                feedback = " ".join(b["text"] for b in cards[7]["blocks"])
                self.assertIn("4角 = 40分" if lang == "zh-CN" else "4 jiao = 40 fen", example)
                for phrase in (("5元纸币", "1角硬币", "2元 = 20角", "3角 = 30分") if lang == "zh-CN"
                               else ("5 yuan note", "1 jiao coin", "2 yuan = 20 jiao", "3 jiao = 30 fen")):
                    self.assertIn(phrase, feedback)
                self.assertEqual(cards[6]["question_id"], cards[7]["answer_to"])

if __name__ == "__main__":
    unittest.main()
