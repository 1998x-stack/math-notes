"""Advisory source-scope checklist, not a mathematical coverage certificate."""
import unicodedata

def _norm(s):
    return "".join(x for x in unicodedata.normalize("NFKC",str(s)).casefold() if x.isalnum())

def report(topic,bundle):
    zh=bundle["zh-CN"]
    pages=zh.get("cards",[])
    terms=[x for x in topic.get("related_terms",[]) if isinstance(x,str) and _norm(x)]
    def text(card):
        return _norm(" ".join(str(card.get(k,"")) for k in ("title","lead","caption","takeaway","formula"))
                     +" "+" ".join(str(b.get(k,"")) for b in card.get("blocks",[]) for k in ("title","text","math")))
    rows=[{"term":term,"literal_pages":[i for i,c in enumerate(pages,1) if _norm(term) in text(c)]} for term in terms]
    return {"topic_id":topic.get("id"),"source_description":topic.get("description"),
            "source_formulas":topic.get("formulas",[]),"term_matches":rows,
            "unmatched_terms":[x["term"] for x in rows if not x["literal_pages"]],
            "status":"EDITORIAL_REVIEW_REQUIRED",
            "limitations":"Literal hits are not semantic coverage; verify each source objective and bilingual teaching scope independently."}


def compare(topic,before,after):
    """Show lost literal curriculum terms, never assert semantic coverage."""
    if not isinstance(before,dict) or not isinstance(after,dict) or "zh-CN" not in before or "zh-CN" not in after:
        return {"status":"NOT_RUN","lost_terms":[]}
    try:prior=report(topic,before);now=report(topic,after)
    except (AttributeError,KeyError,TypeError,ValueError):
        return {"status":"NOT_RUN","lost_terms":[],"reason":"prior or current candidate has invalid coverage structure"}
    old=set(prior["unmatched_terms"]);new=set(now["unmatched_terms"])
    return {"status":"EDITORIAL_REVIEW_REQUIRED","lost_terms":sorted(new-old),
            "newly_matched_terms":sorted(old-new),"limitations":"Literal term difference only; independent math review remains mandatory."}
