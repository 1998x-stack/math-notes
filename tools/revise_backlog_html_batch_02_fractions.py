#!/usr/bin/env python3
"""Editorial revision of PRI-G03-S2-C04-001; keep the catalog source immutable."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine

IDS = ["PRI-G03-S2-C04-001"]
EVIDENCE = [
    "Define the chosen whole (unit 1), denominator and numerator; distinguish fraction from amount. "
    "Use exact MathML groups of counters for 4 and 8 objects, retaining the circle for a continuous whole. "
    "Correct the overgeneralization that different wholes always give different amounts. "
    "Check 4/4=1, 8/4=2, 6/3=2 as counts by division; do not reveal the practice answer. "
    "Add a transfer recap and immutable catalog source. Preserve pending approval."
]
SOURCE = "https://github.com/1998x-stack/manim_math/blob/313f1c0b2265640651795ec4ea65b91886c6ffb3/files/grade3.json"

def locate(topic):
    matches = list((ROOT / "notes/primary/g03").glob("*/" + topic))
    if len(matches) != 1:
        raise ValueError("expected exactly one topic")
    return matches[0]

def groups(count, parts):
    if count <= 0 or parts != 4 or count % parts:
        raise ValueError("four nonempty equal groups required")
    cell = "<mtd><mtext>(" + "●" * (count // parts) + ")</mtext></mtd>"
    return '<math display="block"><mtable>' + ("<mtr>" + cell * 2 + "</mtr>") * 2 + "</mtable></math>"

def revise(topic, deck, lang):
    if topic not in IDS or [c["purpose"] for c in deck["cards"]] != [
        "hook", "explain", "example", "explain", "practice", "answer"
    ]:
        raise ValueError("unexpected baseline; review again instead of overwriting")
    d = copy.deepcopy(deck)
    c = d["cards"]
    zh = lang == "zh-CN"
    def tr(a, b):
        return a if zh else b
    d["source"] = SOURCE
    d["goal"] = tr("认识单位1，解释分子分母，并用等分求一组物体的几分之一。",
                   "Name the whole, explain numerator and denominator, and find a unit fraction of a group.")
    c[0].update(title=tr("同是1/4，有何不同？", "Same 1/4, what changes?"),
                lead=tr("先找整体，再找其中的1/4。", "Name the whole, then find 1/4 of it."),
                blocks=[dict(title=tr("单位1", "The whole"),
                             text=tr("1块蛋糕、4个苹果、8个圆点，都可看成整体。",
                                     "1 cake, 4 apples or 8 dots can be the whole."))],
                takeaway=tr("整体不同，1/4的实际量可能不同。", "The amount may change with the whole."))
    c[1].update(title=tr("认识单位1", "One whole"),
                lead=tr("把一个物体或图形看成整体1，平均分成4份。",
                        "Treat one object or shape as the whole; split into 4 equal parts."),
                takeaway=tr("分母4：等分成4份；分子1：取1份。",
                            "Denominator 4: equal parts; numerator 1: take one."))
    c[2].update(layout="concept", title=tr("4个苹果的1/4", "1/4 of 4 apples"),
                lead=tr("4个苹果是整体1。圆点代表苹果，括号内为一份。",
                        "Whole: 4 apples. Each dot is an apple; each bracket is one group."),
                formula=groups(4,4),
                blocks=[dict(title=tr("计算", "Calculate"), text=tr("4÷4=1（个）", "4÷4=1 apple"))],
                takeaway=tr("平均分4份，每份1个。", "Four equal groups, one in each."))
    c[3].update(layout="concept", title=tr("8个圆点的1/4", "1/4 of 8 dots"),
                lead=tr("8个圆点是整体1，仍然平均分成4份。",
                        "Whole: 8 dots. Again, make 4 equal groups."),
                formula=groups(8,4),
                blocks=[dict(title=tr("计算", "Calculate"), text=tr("8÷4=2（个）", "8÷4=2 dots"))],
                takeaway=tr("同是1/4，前例1个，本例2个。", "Same 1/4: one before, two here."))
    c[4].update(title=tr("6颗糖的1/3", "1/3 of 6 sweets"),
                lead=tr("把6颗糖平均分成3份，每份几颗？", "Split 6 sweets into 3 equal groups. How many per group?"))
    c[5].update(title=tr("答案：2颗糖", "Answer: 2 sweets"),
                lead=tr("6颗糖是整体1，平均分成3份。", "The whole is 6 sweets; make 3 equal groups."),
                blocks=[dict(title=tr("每份", "Each group"), text=tr("每份2颗，取其中1份。", "2 sweets in each; take one group.")),
                        dict(title=tr("易错", "Common error"), text=tr("分子1表示1份，不是1颗。", "Numerator 1 means one group, not one sweet."))],
                takeaway=tr("6颗糖的1/3是2颗。", "One third of 6 sweets is 2."))
    c.append(dict(layout="summary", purpose="recap",
        title=tr("求几分之一的三步", "Three steps"),
        blocks=[dict(title=tr("找整体", "Whole"), text=tr("确定单位1是什么。", "Identify the whole.")),
                dict(title=tr("平均分", "Equal parts"), text=tr("分母是几，就等分成几份。", "Split into as many equal parts as the denominator.")),
                dict(title=tr("取1份", "One part"), text=tr("求每份数量：总数÷份数。", "Count in one group: total ÷ number of groups."))],
        cue=tr("迁移", "Remember"), takeaway=tr("分数表示关系，实际量取决于整体。", "A fraction is relative to its whole.")))
    return d

def preflight():
    import jsonschema
    from scripts.bundle import structural, mismatch_diagnostics
    from tools.catalog import load
    topic = next(r for r in load() if r["id"] == IDS[0])
    assert topic["source"]["url"] == SOURCE
    schema = json.loads((ROOT / ".pi/skills/math-note-design/assets/content.schema.json").read_text())
    decks = []
    for lang in ("zh-CN", "en"):
        old = json.loads((locate(IDS[0])/lang/"xiaohongshu/content.json").read_text())
        deck = revise(IDS[0], old, lang)
        jsonschema.Draft202012Validator(schema).validate(deck)
        decks.append(structural(deck))
    if decks[0] != decks[1]:
        raise ValueError(mismatch_diagnostics(*decks))
    assert 4//4 == 1 and 8//4 == 2 and 6//3 == 2
    assert groups(4,4).count("●") == 4 and groups(8,4).count("●") == 8
    print("PREFLIGHT PASS", IDS[0])

if __name__ == "__main__":
    if sys.argv[1:] == ["--preflight"]:
        preflight()
    else:
        engine.IDS, engine.EVIDENCE, engine.locate, engine.revise = IDS, EVIDENCE, locate, revise
        engine.main()
