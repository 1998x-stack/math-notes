"""A translated mtext may encode an exact number of objects."""

import sys
import unittest
from pathlib import Path
from xml.etree.ElementTree import ParseError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pi_repair as repair


class Counting(unittest.TestCase):
    def test_localized_count(self):
        decks = repair.originals("PRI-G01-S1-C01-001")
        repair.parity(decks)
        for (lang, _), deck in decks.items():
            if lang == "en":
                card = deck["cards"][4]
                self.assertIn("●" * 8, card["formula"])
                card["formula"] = card["formula"].replace("●" * 8, "●" * 7)
        with self.assertRaisesRegex(ValueError, "solid-dot"):
            repair.parity(decks)

    def test_groups_boundaries_and_localization(self):
        def groups(text):
            return repair.dot_groups(
                {
                    "cards": [
                        {"blocks": [{"math": f"<math><mtext>{text}</mtext></math>"}]}
                    ]
                }
            )

        self.assertEqual(groups("●"), [(1, 1, (1,))])
        self.assertEqual(groups("无"), [])
        self.assertEqual(groups("●和●●"), groups("● and ●●"))
        self.assertNotEqual(groups("● ●●"), groups("●● ●"))
        with self.assertRaises(ParseError):
            groups("<")
