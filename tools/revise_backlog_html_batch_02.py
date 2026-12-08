#!/usr/bin/env python3
"""Targeted revision of three Grade Three fraction topics; never bypass export gates."""
import copy
import json
import sys
import tempfile
import subprocess
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import revise_primary_first_nine as engine

IDS = ["PRI-G03-S2-C04-001", "PRI-G03-S2-C04-002", "PRI-G03-S2-C04-003"]
EVIDENCE = [
    "Distinguish the reference whole from the fraction value. Compare the same type of object (four and eight apples), show four equal groups with exact counters, and link unit fractions to division. Different wholes need not imply different absolute amounts.",
    "Restrict denominator comparisons to positive denominators and a common positive numerator. Use equal-sized bars divided into quarters to explain 1/2 > 1/4; compare two non-unit fractions and practice equality including zero numerators. Do not apply either shortcut when neither component matches.",
    "Use equal parts of the same whole in the model. Show 5/7 as the result, not a picture of the addition operation. Explain 1 = n/n for positive denominators, and distinguish the addition/subtraction step from optional equivalent-fraction simplification."
]

def locate(topic):
    paths = list((ROOT / "notes/primary/g03").glob("*/" + topic))
    if topic not in IDS or len(paths) != 1:
        raise ValueError("expected exactly one selected topic")
    return paths[0]

def math(body):
    return '<math display="block">' + body + '</math>'

def frac(n, d):
    return f"<mfrac><mn>{n}</mn><mn>{d}</mn></mfrac>"

def divide(n, d, q):
    return math(f"<mn>{n}</mn><mo>÷</mo><mn>{d}</mn><mo>=</mo><mn>{q}</mn>")

def rows(*items):
    return math("<mtable>" + "".join(
        "<mtr>" + "".join("<mtd>" + x + "</mtd>" for x in row) + "</mtr>"
        for row in items
    ) + "</mtable>")

def symbols(s):
    return "<mtext>" + s + "</mtext>"

def revise(topic, deck, lang):
    d = copy.deepcopy(deck)
    c = d["cards"]
    def tr(zh, en):
        return zh if lang == "zh-CN" else en
    def set_(i, key, zh, en):
        c[i][key] = tr(zh, en)
    def block(i, j, zh, en):
        c[i]["blocks"][j]["text"] = tr(zh, en)
    if topic == IDS[0]:
        if len(c) != 6 or c[2]["purpose"] != "example" or c[3]["layout"] != "comparison":
            raise ValueError("unexpected unit-fraction baseline")
        set_(0, "title", "同样的1/4，多少个？", "Same 1/4, how many?")
        set_(0, "lead", "1块蛋糕、4个苹果、8个苹果：先找整体。", "1 cake, 4 apples, 8 apples: name the whole.")
        set_(2, "takeaway", "先平均分，再数每份。", "Split equally, then count each group.")
        c[2]["formula"] = divide(4, 4, 1)
        set_(3, "lead", "同样是苹果，整体数量不同，每份可能不同。", "Same objects, different totals: each share may differ.")
        c[3]["layout"] = "concept"
        c[3]["formula"] = rows(
            (symbols("(●) (●) (●) (●)"),),
            (symbols("(●●) (●●) (●●) (●●)"),))
        c[3].pop("blocks")
        set_(3, "lead", "4个、8个苹果各分4组：每组1个、2个。", "4 and 8 apples; 4 groups each: 1 or 2 per group.")
        set_(3, "takeaway", "求1/4：整体数量除以4。", "Find 1/4: divide the total by 4.")
        set_(5, "takeaway", "能平均分成整组时，用整体数量除以分母。", "For equal whole-number groups, divide the total by the denominator.")
        # Consolidate PR #45's explicit numerator/denominator teaching.
        c.insert(2, dict(layout="concept", purpose="explain",
            title=tr("分子与分母", "Numerator and denominator"),
            formula=math(frac(1,4)),
            blocks=[dict(title=tr("分母", "Denominator"),
                         text=tr("平均分成4份。", "Split into 4 equal parts.")),
                    dict(title=tr("分子", "Numerator"),
                         text=tr("取其中1份。", "Take 1 of those parts."))],
            cue=tr("认一认", "Read it"),
            takeaway=tr("分数表示所取份数与整体的关系。", "A fraction relates the selected parts to the whole.")))
    elif topic == IDS[1]:
        if len(c) != 7 or c[2]["purpose"] != "explain" or c[5]["purpose"] != "answer":
            raise ValueError("unexpected comparison baseline")
        set_(0, "lead", "比正分数：先看分子、分母是否相同。", "Compare positive fractions: check what matches.")
        set_(1, "lead", "分母相同且为正，分数单位相同。", "Equal positive denominators mean equal fraction units.")
        set_(2, "lead", "同样大的整体，分得越多，每份越小。", "For equal-sized wholes, more parts means smaller parts.")
        c[2]["formula"] = rows(
            (frac(1, 2), symbols("■■□□")),
            (frac(1, 4), symbols("■□□□")))
        block(2, 0, "每行整体等大；涂色部分1/2 > 1/4。", "Equal whole in each row; shaded 1/2 > 1/4.")
        set_(2, "takeaway", "同分子且分子为正，分母越小，分数越大。", "Same positive numerator: smaller denominator, larger fraction.")
        block(3, 0, "三等份比五等份大，各取2份。", "Thirds exceed fifths; take 2 of each.")
        set_(3, "takeaway", "同分子且分子为正，才用这条规则。", "Use this rule only for equal positive numerators.")
        block(4, 0, "先找相同点，再填 >、< 或 =。", "Find what matches, then fill in >, < or =.")
        c[6:6] = [
            dict(layout="concept", purpose="practice", question_id=topic+"-Q2",
                 title=tr("再试：比一比", "Try another comparison"),
                 formula=math(frac(0,3)+"<mo>?</mo>"+frac(0,5)),
                 lead=tr("它们的分子都是0。", "Both numerators are 0."),
                 cue=tr("独立试做", "Try yourself"),
                 takeaway=tr("想想没有取任何一份。", "Think about taking no parts.")),
            dict(layout="concept", purpose="answer", answer_to=topic+"-Q2",
                 title=tr("答案：两个分数相等", "Answer: equal fractions"),
                 formula=math(frac(0,3)+"<mo>=</mo>"+frac(0,5)+"<mo>=</mo><mn>0</mn>"),
                 lead=tr("分母为正，分子为0时，分数都等于0。", "With positive denominators, numerator 0 gives value 0."),
                 cue=tr("核对答案", "Check answer"),
                 takeaway=tr("同分子口诀不能用于分子为0的情况。", "The equal-positive-numerator rule does not apply to 0."))
        ]
        block(8, 0, "分母相同且为正，比较分子。", "Same positive denominator: compare numerators.")
        block(8, 1, "分子相同且为正，分母越小越大。", "Same positive numerator: smaller denominator, larger fraction.")
        set_(8, "takeaway", "分子分母都不相同时，不能直接套口诀。", "If neither matches, neither shortcut applies.")
    elif topic == IDS[2]:
        if len(c) != 6 or c[1]["purpose"] != "explain" or c[4]["purpose"] != "answer":
            raise ValueError("unexpected fraction calculation baseline")
        set_(0, "lead", "同分母加减：再学习把1写成分数。", "Same-denominator sums: then write 1 as a fraction.")
        set_(1, "lead", "同一整体分成7等份，2份加3份。", "One whole split into 7 equal parts; add 2 parts and 3 parts.")
        # Keep the equation on a text/math card; a second, short card shows only its result.
        # Do not combine the large fraction circle with a formula and a synthetic block.
        c[1]["layout"] = "concept"
        c[1].pop("figure_spec", None)
        c[1].pop("figure", None)
        c[1].pop("caption", None)
        c[1]["blocks"] = [dict(title=tr("等份", "Equal parts"),
                               text=tr("同一整体的等份大小相同。", "Equal parts of the same whole have equal size."))]
        set_(1, "takeaway", "分母相同且为正，只算分子。", "Same positive denominator: calculate the numerators only.")
        set_(2, "takeaway", "3/3=1：取完全部等份。", "3/3=1: all equal parts are taken.")
        set_(4, "takeaway", "先按同分母规则计算：结果为3/5。", "Apply the same-denominator rule first: result 3/5.")
        c.insert(5, dict(layout="concept", purpose="explain",
            title=tr("计算之后，再看约分", "Simplify after calculating"),
            formula=math(frac(1,6)+"<mo>+</mo>"+frac(1,6)+"<mo>=</mo>"+frac(2,6)+"<mo>=</mo>"+frac(1,3)),
            lead=tr("先保留分母，得到结果；再看能否约分。", "Keep the denominator to calculate, then simplify if possible."),
            blocks=[dict(title=tr("等值分数", "Equivalent fractions"),
                         text=tr("2/6的分子、分母同时除以2，得到1/3。", "For 2/6, divide both numerator and denominator by 2 to get 1/3."))],
            cue=tr("分清步骤", "Separate the steps"),
            takeaway=tr("约分不改变分数的值。", "Simplifying does not change the value.")))
        # Recap keeps the existing identity MathML; avoid two long blocks beside it.
        set_(6, "title", "同分母加减", "Same denominator")
        set_(6, "lead", "分子分母相同且分母为正，分数等于1。", "Equal numerator and positive denominator give 1.")
        c[6]["blocks"] = [dict(title=tr("规则", "Rule"),
                               text=tr("分母相同且为正，只加减分子。", "Same positive denominator: add/subtract numerators."))]
        set_(6, "takeaway", "先计算，再看能否约分。", "Calculate, then simplify if possible.")
        c.insert(2, dict(layout="visual", purpose="explain",
            title=tr("看结果图", "See the result"),
            lead=tr("涂色部分是5/7。", "Shaded part: 5/7."),
            figure_spec=dict(kind="fraction-circle", numerator=5, denominator=7),
            cue=tr("观察", "Observe"),
            takeaway=tr("分母不变。", "Keep the denominator.")))
    else:
        raise ValueError(topic)
    return d

def preflight():
    import jsonschema
    from scripts.bundle import structural, mismatch_diagnostics
    schema = json.loads((engine.SKILL/"assets/content.schema.json").read_text())
    # Independently verify the numerical teaching examples and boundary cases.
    assert 4//4 == 1 and 8//4 == 2 and 6//3 == 2
    assert Fraction(3,5) > Fraction(2,5)
    assert Fraction(1,2) > Fraction(1,4)
    assert Fraction(2,3) > Fraction(2,5)
    assert Fraction(3,8) < Fraction(5,8)
    assert Fraction(0,3) == Fraction(0,5) == 0
    assert Fraction(2,7)+Fraction(3,7) == Fraction(5,7)
    assert Fraction(1,3)+Fraction(2,3) == 1
    assert 1-Fraction(2,5) == Fraction(3,5)
    assert Fraction(1,6)+Fraction(1,6) == Fraction(2,6) == Fraction(1,3)
    for topic in IDS:
        decks = {}
        with tempfile.TemporaryDirectory() as tmp:
            for lang in engine.LANGS:
                source = locate(topic)/lang/"xiaohongshu/content.json"
                baseline = subprocess.check_output(["git", "show", "9e095597af8066f042d940d5b2ed5fdd49eabaf6:"+source.relative_to(ROOT).as_posix()], cwd=ROOT, text=True, encoding="utf-8")
                decks[lang] = revise(topic, json.loads(baseline), lang)
                jsonschema.Draft202012Validator(schema).validate(decks[lang])
                path = Path(tmp)/f"{lang}.json"
                path.write_text(json.dumps(decks[lang], ensure_ascii=False), encoding="utf-8")
                engine.run(sys.executable, engine.SKILL/"scripts/communication.py", path)
        a,b = (structural(decks[l]) for l in engine.LANGS)
        if a != b:
            raise ValueError(topic+": "+json.dumps(mismatch_diagnostics(a,b),ensure_ascii=False))
        print("PREFLIGHT PASS:",topic,flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["--preflight"]:
        preflight()
    else:
        engine.IDS, engine.EVIDENCE, engine.revise, engine.locate = IDS, EVIDENCE, revise, locate
        engine.main()
