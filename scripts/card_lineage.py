"""Conservative card/block lineage. Not a semantic equivalence proof."""
from collections import Counter
from .core import digest

def _cards(bundle,language):
    if not isinstance(bundle,dict) or not isinstance(bundle.get(language),dict):return []
    cards=bundle[language].get("cards")
    return cards if isinstance(cards,list) else []

def card_identity(bundle,language,page):
    cards=_cards(bundle,language)
    if type(page) is not int or not 1<=page<=len(cards) or not isinstance(cards[page-1],dict):return None
    def anchor(card):
        if not isinstance(card,dict):return None
        for name in ("question_id","answer_to"):
            if isinstance(card.get(name),str) and card[name]:return (name,card[name])
        if isinstance(card.get("title"),str) and card["title"].strip():
            return ("title_purpose",card["title"],card.get("purpose"))
        return None
    anchors=[anchor(x) for x in cards];chosen=anchors[page-1]
    if chosen is None or anchors.count(chosen)!=1:return None
    return digest(chosen)

def report(before,after):
    """Track exactly preserved blocks, formulas and figures; ambiguous matches excluded."""
    result={}
    for lang in ("zh-CN","en"):
        def units(bundle):
            entries=[]
            for i,card in enumerate(_cards(bundle,lang),1):
                if not isinstance(card,dict):continue
                for k in ("formula","figure","figure_spec","figure_scene","symbolic_claim"):
                    if k in card:entries.append((digest([k,card[k]]),i,k))
                for b in card.get("blocks",[]) if isinstance(card.get("blocks"),list) else []:
                    entries.append((digest(["block",b]),i,"block"))
            return entries
        old,new=units(before),units(after)
        ac,bc=Counter(x[0] for x in old),Counter(x[0] for x in new)
        mapped={x[0]:x for x in new if bc[x[0]]==1}
        matches=[{"before_page":i,"after_page":mapped[k][1],"kind":kind,"unit_hash":k}
                 for k,i,kind in old if ac[k]==bc[k]==1]
        dests={}
        for item in matches:dests.setdefault(item["before_page"],set()).add(item["after_page"])
        result[lang]={"preserved_unique_units":matches,
                      "possible_splits":[{"before_page":k,"after_pages":sorted(v)} for k,v in sorted(dests.items()) if len(v)>1],
                      "removed_unit_count":sum((ac-bc).values()),"added_unit_count":sum((bc-ac).values())}
    return {"languages":result,"status":"ADVISORY","limitations":"Exact preserved units only. Edited text or deleted units require editorial review; possible split is not approval."}
