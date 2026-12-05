#!/usr/bin/env python3
"""First backlog teaching pass: three topics, both languages, all platforms."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine

IDS = ["PRI-G03-S1-C02-002", "PRI-G03-S1-C05-002", "PRI-G03-S1-C06-002"]
EVIDENCE = [
    "Show the actual carry above the tens column; write the final hundreds digit in the product, not as another pending carry. Include a no-carry contrast.",
    "State that side lengths must be positive and measured in the same unit. For an inverse problem check that the known side is shorter than half the perimeter.",
    "Use equal parts of the same whole for the pictorial explanation; do not claim that the result-only circle depicts a crossing-out action. Add a linked subtraction practice."
]

def locate(topic):
    paths = list((ROOT / "notes/primary").glob("g03/*/" + topic))
    if len(paths) != 1:
        raise ValueError("expected one canonical topic directory")
    return paths[0]

def column(top, bottom, product, carry=None):
    def cell(value):
        if value.isdigit():
            tag = "mn"
        elif value in ("×", "―"):
            tag = "mo"
        else:
            tag = "mtext"
        return f"<mtd><{tag}>{value}</{tag}></mtd>"
    rows = []
    if carry is not None:
        rows.append((" ", " ", str(carry), " "))
    rows.extend([
        (" ", " ", *str(top)),
        ("×", " ", " ", str(bottom)),
        (" ", "―", "―", "―"),
        (" ", *str(product).rjust(3))
    ])
    return '<math display="block"><mtable>' + "".join(
        "<mtr>" + "".join(map(cell, row)) + "</mtr>" for row in rows
    ) + "</mtable></math>"

def frac(n, d):
    return f"<mfrac><mn>{n}</mn><mn>{d}</mn></mfrac>"

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    def tr(a, b):
        return a if zh else b
    if topic == IDS[0]:
        if len(c) != 6 or c[2]["purpose"] != "example" or c[4]["purpose"] != "answer":
            raise ValueError("unexpected multiplication baseline")
        c[2]["formula"] = column(28, 4, 112, 3)
        c[2]["blocks"][1]["text"] = tr(
            "2×4+3=11：十位写1，百位写1。",
            "2×4+3=11: write 1 in tens and 1 in hundreds.")
        c[2]["takeaway"] = tr("十位上方标进位3；28×4=112。",
                               "Mark carry 3 above tens; 28×4=112.")
        c[4]["formula"] = column(36, 4, 144, 2)
        c[4]["blocks"][1]["text"] = tr(
            "3×4+2=14：十位写4，百位写1。",
            "3×4+2=14: write 4 in tens and 1 in hundreds.")
        c[4]["takeaway"] = tr("十位上方标进位2；36×4=144。",
                               "Mark carry 2 above tens; 36×4=144.")
        c.insert(3, dict(layout="concept", purpose="explain",
            title=tr("对比：不进位的乘法", "Compare: no carrying"),
            formula=column(23, 3, 69),
            lead=tr("每一位的乘积都不足10。", "Each digit product is below 10."),
            blocks=[dict(title=tr("按位算", "By place"),
                text=tr("3×3=9，2×3=6，所以23×3=69。",
                        "3×3=9, 2×3=6, so 23×3=69."))],
            cue=tr("比较", "Compare"), takeaway=tr("不满10就不进位。", "No carry below 10.")))
    elif topic == IDS[1]:
        if len(c) != 8 or c[3]["purpose"] != "example":
            raise ValueError("unexpected rectangle baseline")
        c[2]["lead"] = tr("长宽均为正，先统一长度单位，再配成两组。",
                          "Both sides are positive; use the same length unit, then pair them.")
        c[3]["takeaway"] = tr("长是6厘米；已知边必须小于半周长。",
                              "Length is 6 cm; the known side must be less than half the perimeter.")
        c[7]["takeaway"] = tr("长是7厘米；回代后周长应与题意一致。",
                              "Length is 7 cm; the perimeter must match the question.")
    elif topic == IDS[2]:
        if len(c) != 6 or c[2]["purpose"] != "example":
            raise ValueError("unexpected fraction baseline")
        c[1]["lead"] = tr("同一整体等分，每份都是五分之一。",
                          "Split the same whole equally; each part is one fifth.")
        c[2]["lead"] = tr("从五分之四中减去五分之二。",
                          "Subtract two fifths from four fifths.")
        c[2]["caption"] = tr("剩余：2/5（图示结果）", "Remaining: 2/5 (result shown)")
        q = "<math display=\"block\">" + frac(5, 8) + "<mo>−</mo>" + frac(3, 8) + "<mo>=</mo><mtext>?</mtext></math>"
        a = "<math display=\"block\">" + frac(5, 8) + "<mo>−</mo>" + frac(3, 8) + "<mo>=</mo>" + frac(2, 8) + "</math>"
        c[5:5] = [
            dict(layout="concept", purpose="practice", question_id="q2",
                 title=tr("再试：5/8 − 3/8", "Try: 5/8 − 3/8"), formula=q,
                 blocks=[dict(title=tr("提示", "Hint"), text=tr("只减分子。", "Subtract the numerators only."))],
                 cue=tr("独立试做", "Try it yourself"), takeaway=tr("分母保持不变。", "Keep the denominator.")),
            dict(layout="derivation", purpose="answer", answer_to="q2",
                 title=tr("答案：2/8", "Answer: 2/8"), formula=a,
                 figure_spec=dict(kind="fraction-circle", numerator=2, denominator=8),
                 caption=tr("剩余：2/8", "Remaining: 2/8"),
                 cue=tr("核对答案", "Check the answer"),
                 takeaway=tr("分子5−3=2，分母仍是8。", "5−3=2; denominator stays 8."))
        ]
        c[-1]["blocks"][0]["text"] = tr("确认分母相同且不为零，再检查分母是否保持不变。",
                                        "Check that denominators match and are nonzero, then keep the denominator.")
    else:
        raise ValueError(topic)
    return d

def preflight():
    import jsonschema
    from scripts.bundle import structural, mismatch_diagnostics
    schema = json.loads((ROOT / ".pi/skills/math-note-design/assets/content.schema.json").read_text())
    for topic in IDS:
        decks = {}
        for lang in ("zh-CN", "en"):
            source = locate(topic) / lang / "xiaohongshu/content.json"
            decks[lang] = revise(topic, json.loads(source.read_text()), lang)
            jsonschema.Draft202012Validator(schema).validate(decks[lang])
        left, right = (structural(decks[l]) for l in ("zh-CN", "en"))
        if left != right:
            raise ValueError(topic + ": " + json.dumps(mismatch_diagnostics(left, right), ensure_ascii=False))
        print("PREFLIGHT PASS:", topic, flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["--preflight"]:
        preflight()
    else:
        engine.IDS, engine.EVIDENCE, engine.revise, engine.locate = IDS, EVIDENCE, revise, locate
        engine.main()
