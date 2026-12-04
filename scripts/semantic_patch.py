"""Small atomic paired-card operations. Full candidate validation/review is mandatory."""
from copy import deepcopy
from .core import digest

LANGS=("zh-CN","en")
FIGURES=("figure","figure_spec","figure_scene")

def apply(response,previous,feedback):
    if set(response)!={"semantic_patch"} or not isinstance(previous,dict) or set(previous)!=set(LANGS) or not isinstance(feedback,dict) or feedback.get("require_full_bundle") or feedback.get("gate") not in {"schema","communication","render","render_or_consistency","math","visual"}:
        raise ValueError("semantic patch not allowed")
    spec=response["semantic_patch"]
    if not isinstance(spec,dict) or set(spec)!={"base_hash","operations"} or spec["base_hash"]!=digest(previous):
        raise ValueError("semantic patch base mismatch")
    ops=spec["operations"]
    if not isinstance(ops,list) or not 1<=len(ops)<=8:raise ValueError("semantic patch requires 1–8 operations")
    out=deepcopy(previous)
    for op in ops:
        if not isinstance(op,dict) or set(op)!={"op","index","cards"} or type(op["index"]) is not int or not isinstance(op["cards"],dict) or set(op["cards"])!=set(LANGS):
            raise ValueError("invalid semantic operation")
        idx=op["index"];kind=op["op"]
        if kind not in {"split_card","replace_math","update_figure"}:raise ValueError("unsupported semantic operation")
        for lang in LANGS:
            cards=out[lang]["cards"]
            if not 0<=idx<len(cards):raise ValueError("card index out of range")
            old=cards[idx];new=op["cards"][lang]
            if kind=="split_card":
                if old.get("purpose") not in {"explain","recap"} or old.get("layout")=="cover" or any(k in old for k in ("question_id","answer_to","storyboard","symbolic_claim","math_checks")):
                    raise ValueError("only unlinked explanation/recap may be split")
                if not isinstance(new,list) or not 2<=len(new)<=4 or len(cards)+len(new)-1>30:raise ValueError("invalid split size")
                if any(not isinstance(card,dict) or card.get("purpose")!=old["purpose"] or card.get("layout")=="cover" or any(k in card for k in ("question_id","answer_to","storyboard","symbolic_claim","math_checks")) for card in new):raise ValueError("invalid split purpose or protected link")
                # Preserve each original block, formula and figure exactly. New
                # short titles/lead/takeaway are subject to complete re-review.
                from collections import Counter
                before=Counter(digest(b) for b in old.get("blocks",[]))
                after=Counter(digest(b) for card in new for b in card.get("blocks",[]))
                if before!=after:raise ValueError("split must preserve block inventory")
                for key in ("formula",*FIGURES,"caption"):
                    if [digest(card[key]) for card in new if key in card]!=([digest(old[key])] if key in old else []):
                        raise ValueError("split must preserve "+key)
                cards[idx:idx+1]=deepcopy(new)
            else:
                allowed={"formula","symbolic_claim","math_checks","blocks"} if kind=="replace_math" else set(FIGURES)|{"caption"}
                if not isinstance(new,dict) or not new or not set(new)<=allowed:raise ValueError("unexpected patch field")
                if "blocks" in new:
                    orig=old.get("blocks",[])
                    if not isinstance(new["blocks"],list) or len(orig)!=len(new["blocks"]):raise ValueError("math patch cannot change block structure")
                    for a,b in zip(orig,new["blocks"]):
                        if not isinstance(b,dict) or {k:v for k,v in a.items() if k!="math"}!={k:v for k,v in b.items() if k!="math"}:
                            raise ValueError("math patch cannot change prose")
                for k,v in new.items():
                    if v is None:old.pop(k,None)
                    else:old[k]=deepcopy(v)
    if out==previous:raise ValueError("semantic patch did not change candidate")
    return out
