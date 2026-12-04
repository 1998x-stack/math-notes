#!/usr/bin/env python3
"""Read-only formula lookup; never return stale source-linked assertions as verified."""
import argparse,json
from pathlib import Path
from compile_registry import ROOT,read_jsonl,hash_text,jsonline,numeric_verdict
from symbolic_checks import verify

def lookup(topic_id,root=ROOT,verified_only=False,reverify=False):
    topics=[(p,t) for p in sorted((root/'data/topics').rglob('*.jsonl')) for t in read_jsonl(p) if t['id']==topic_id]
    if len(topics)!=1:raise ValueError('unknown or duplicate topic '+topic_id)
    p,t=topics[0];rel=p.relative_to(root/'data/topics')
    records=[r for r in read_jsonl(root/'data/formulas/records'/rel) if r['source']['topic_id']==topic_id]
    if len(records)!=len(t['formulas']):raise ValueError('registry row count drift')
    context=hash_text(jsonline({k:t.get(k) for k in ('title','title_en','description','stage','domain','kind')}))
    for i,(r,raw) in enumerate(zip(records,t['formulas']),1):
        s=r['source'];v=r['verification']
        if s['index']!=i or s['path']!='data/topics/'+rel.as_posix() or s['text']!=raw or s['sha256']!=hash_text(raw) or s['context_sha256']!=context or v['statement_sha256']!=hash_text(jsonline(r['statements'])):
            raise ValueError('stale or modified formula record '+r['id'])
    selected=[r for r in records if not verified_only or r['status'] in ('VERIFIED_NUMERIC','VERIFIED_SYMBOLIC')]
    if reverify:
        for r in selected:
            if r['status']=='VERIFIED_SYMBOLIC':
                if not r['statements'] or any(verify(c)['status']!='PROVED' for c in r['statements']):
                    raise ValueError('symbolic reverification failed '+r['id'])
            elif r['status']=='VERIFIED_NUMERIC':
                if len(r['statements'])!=1 or numeric_verdict(r['statements'][0])['status']!='TRUE':
                    raise ValueError('numeric reverification failed '+r['id'])
    return selected

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('topic_id');p.add_argument('--verified-only',action='store_true');p.add_argument('--reverify',action='store_true');a=p.parse_args()
    print(json.dumps(lookup(a.topic_id,verified_only=a.verified_only,reverify=a.reverify),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
