#!/usr/bin/env python3
"""Compile a source-linked formula registry without changing canonical topic strings."""
import argparse, ast, hashlib, json, re, sys
from collections import Counter
from importlib.metadata import version
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SKILL=ROOT/'.pi/skills/math-note-design'
sys.path.insert(0,str(SKILL/'scripts'))
from legacy_formula_audit import classify
from semantic_triage import classify_semantics
from symbolic_checks import verify,validate as validate_symbolic
from jsonschema import Draft202012Validator

OPS={ast.Add:'add',ast.Sub:'sub',ast.Mult:'mul',ast.Div:'div',ast.Pow:'pow'}
REL={'=':'eq','==':'eq','!=':'ne','<':'lt','>':'gt','<=':'le','>=':'ge'}
CHECK={'eq':lambda a,b:a==b,'ne':lambda a,b:a!=b,'lt':lambda a,b:a<b,'gt':lambda a,b:a>b,'le':lambda a,b:a<=b,'ge':lambda a,b:a>=b}
STATUS={'EXACT_NUMERIC_PASS':'VERIFIED_NUMERIC','EXACT_NUMERIC_FALSE_REVIEW':'FALSE_NUMERIC_REVIEW',
        'AMBIGUOUS_NOTATION_REVIEW':'AMBIGUOUS_NOTATION_REVIEW','UNDEFINED_NUMERIC_REVIEW':'UNDEFINED_NUMERIC_REVIEW',
        'MANUAL_REQUIRED':'REVIEW_REQUIRED'}

def hash_text(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def jsonline(d):return json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def read_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]

def numeric_ast(text):
    """Require unambiguous, bounded numeric syntax even for standalone callers."""
    status=classify(text)['status']
    if status not in ('EXACT_NUMERIC_PASS','EXACT_NUMERIC_FALSE_REVIEW'):
        raise ValueError('not a supported unambiguous numeric relation')
    clean=text.translate(str.maketrans({'−':'-','×':'*','÷':'/','·':'*'})).replace('≤','<=').replace('≥','>=').replace('≠','!=').replace('^','**')
    pieces=re.split(r'(<=|>=|!=|==|=|<|>)',clean)
    def parse(raw):
        raw=raw.strip()
        def walk(n):
            if isinstance(n,ast.Constant) and type(n.value) in (int,float):
                q=Fraction(ast.get_source_segment(raw,n))
                return q.numerator if q.denominator==1 else ['div',q.numerator,q.denominator]
            if isinstance(n,ast.UnaryOp) and type(n.op) in (ast.UAdd,ast.USub):
                a=walk(n.operand);return ['neg',a] if isinstance(n.op,ast.USub) else a
            if isinstance(n,ast.BinOp) and type(n.op) in OPS:
                return [OPS[type(n.op)],walk(n.left),walk(n.right)]
            raise ValueError('unsupported numeric node')
        return walk(ast.parse(raw,mode='eval').body)
    terms=[parse(p) for p in pieces[::2]]
    return {'kind':'numeric-relation','terms':terms,'relations':[REL[r] for r in pieces[1::2]]}

def evaluate(t,depth=0,budget=None):
    if budget is None:budget=[96]
    budget[0]-=1
    if depth>40 or budget[0]<0:raise ValueError('numeric AST complexity budget')
    if type(t) is int:
        if t.bit_length()>256:raise ValueError('numeric literal budget')
        return Fraction(t)
    if not isinstance(t,list) or not t or not isinstance(t[0],str):raise ValueError('invalid numeric AST')
    op,*a=t
    if op not in ('add','sub','mul','div','pow','neg') or len(a)!=(1 if op=='neg' else 2):raise ValueError('numeric operation/arity')
    v=[evaluate(x,depth+1,budget) for x in a]
    if op=='neg':result=-v[0]
    elif op=='add':result=v[0]+v[1]
    elif op=='sub':result=v[0]-v[1]
    elif op=='mul':result=v[0]*v[1]
    elif op=='div':result=v[0]/v[1]
    elif op=='pow':
        if v[1].denominator!=1 or abs(v[1])>8 or v[0]==v[1]==0:raise ValueError('invalid power')
        result=v[0]**int(v[1])
    else:raise ValueError('unsupported numeric operation')
    if max(result.numerator.bit_length(),result.denominator.bit_length())>256:
        raise ValueError('numeric intermediate result budget')
    return result

def numeric_verdict(claim):
    if not isinstance(claim,dict) or set(claim)!={'kind','terms','relations'} or claim['kind']!='numeric-relation':
        raise ValueError('invalid numeric relation')
    if not isinstance(claim['terms'],list) or not isinstance(claim['relations'],list) or not 2<=len(claim['terms'])<=8 or len(claim['relations'])!=len(claim['terms'])-1:
        raise ValueError('numeric relation length mismatch')
    if any(not isinstance(r,str) or r not in CHECK for r in claim['relations']):raise ValueError('unknown relation')
    vals=[evaluate(t) for t in claim['terms']]
    truth=[CHECK[r](a,b) for r,a,b in zip(claim['relations'],vals,vals[1:])]
    return {'status':'TRUE' if all(truth) else 'FALSE','values':[str(x) for x in vals],'relations_true':truth}

def compile_registry(root=ROOT):
    directory=root/'data/formulas'
    schema=json.loads((directory/'schema.json').read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema)
    skill=root/'.pi/skills/math-note-design'
    skill_schema=json.loads((skill/'assets/content.schema.json').read_text(encoding='utf-8'))
    for name in ('symbolic_claim','symbolic_expr'):
        if schema['$defs'][name]!=skill_schema['$defs'][name]:
            raise ValueError('formula schema drift from canonical Skill '+name)
    for name in ('symbolic_checks.py','legacy_formula_audit.py','assumption_checks.py','semantic_triage.py'):
        if (skill/'scripts'/name).read_bytes()!=(SKILL/'scripts'/name).read_bytes():
            raise ValueError('target checkout uses a different verifier: '+name)
    fingerprints={name:hashlib.sha256((skill/'scripts'/name).read_bytes()).hexdigest() for name in ('symbolic_checks.py','legacy_formula_audit.py','assumption_checks.py','semantic_triage.py')}
    fingerprints['compiler_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    fingerprints['schema_sha256']=hashlib.sha256((directory/'schema.json').read_bytes()).hexdigest()
    fingerprints['sympy_version']=version('sympy')
    curated={}
    for c in read_jsonl(directory/'curated.jsonl'):
        required={'topic_id','index','source_text','source_context_sha256','semantic_kind','interpretation','conditions_zh','claims'}
        if set(c)!=required or not isinstance(c['claims'],list) or not 1<=len(c['claims'])<=16 or c['semantic_kind'] not in skill_schema['$defs']['symbolic_claim']['properties']['kind']['enum'] or c['interpretation'] not in ('editorial_explicit_identity','editorial_explicit_claim') or not isinstance(c['conditions_zh'],str) or not c['conditions_zh'].strip() or type(c['index']) is not int or c['index']<1:raise ValueError('invalid curated record')
        for claim in c['claims']:
            validate_symbolic(claim)
            if claim['kind']!=c['semantic_kind']:raise ValueError('curated claim kind mismatch')
        key=(c['topic_id'],c['index'])
        if key in curated:raise ValueError(f'duplicate curated source: {key}')
        curated[key]=c
    seen=set();files={};all_rows=[];topic_ids=set()
    for f in sorted((root/'data/topics').rglob('*.jsonl')):
        rel=f.relative_to(root/'data/topics').as_posix();rows=[]
        for t in read_jsonl(f):
            tid=t['id']
            if tid in topic_ids:raise ValueError('duplicate topic '+tid)
            topic_ids.add(tid)
            for i,raw in enumerate(t['formulas'],1):
                if not isinstance(raw,str):raise ValueError('non-string formula source')
                key=(tid,i);seen.add(key)
                source={'topic_id':tid,'index':i,'path':'data/topics/'+rel,'text':raw,'sha256':hash_text(raw),
                        'context_sha256':hash_text(jsonline({k:t.get(k) for k in ('title','title_en','description','stage','domain','kind')}))}
                row={'schema_version':1,'id':f'{tid}-F{i:03d}','source':source,
                     'stage':'a-level' if t.get('kind')=='a_level' or tid.startswith('ALE-') else t['stage'],'domain':t['domain'],
                     'semantic_triage':classify_semantics(raw),
                     'semantic_kind':'unclassified','status':'REVIEW_REQUIRED','interpretation':'not_interpreted',
                     'conditions_zh':None,'statements':[],'verification':{'engine':'none','scope':'no mathematical verification','results':[]}}
                if key in curated:
                    c=curated[key]
                    if c['source_text']!=raw or c['source_context_sha256']!=source['context_sha256']:
                        raise ValueError(f'stale curated source or teaching context: {key}; review and update curation explicitly')
                    results=[verify(claim) for claim in c['claims']]
                    if any(v['status']!='PROVED' for v in results):
                        raise ValueError(f'curated assertion not proved: {key}: {results}')
                    row.update(semantic_kind=c['semantic_kind'],status='VERIFIED_SYMBOLIC',interpretation=c['interpretation'],
                               conditions_zh=c['conditions_zh'],statements=c['claims'],
                               verification={'engine':'skill-symbolic-cas','scope':'declared real AST claims only; source interpretation editorial','results':[{'status':v['status']} for v in results]})
                else:
                    verdict=classify(raw);status=STATUS[verdict['status']];row['status']=status
                    if status in ('VERIFIED_NUMERIC','FALSE_NUMERIC_REVIEW'):
                        claim=numeric_ast(raw);result=numeric_verdict(claim)
                        if result['values']!=verdict['evaluated_terms'] or (result['status']=='TRUE')!=(status=='VERIFIED_NUMERIC'):
                            raise ValueError(f'numeric verification mismatch: {key}')
                        row.update(semantic_kind='numeric_relation',interpretation='exact_numeric_syntax',statements=[claim],
                                   conditions_zh='纯数值表达式；按显式分组及标准运算顺序，以精确有理数计算。',
                                   verification={'engine':'fraction-exact','scope':'numeric relation truth only; educational intent not certified','results':[result]})
                    else:
                        row['review_hint']=verdict.get('hint',verdict.get('reason','needs editorial interpretation'))
                row['verification']['statement_sha256']=hash_text(jsonline(row['statements']))
                if len(row['verification']['results'])!=len(row['statements']):raise ValueError('verification/statement count mismatch')
                validator.validate(row);rows.append(row);all_rows.append(row)
        files['records/'+rel]=''.join(jsonline(x)+'\n' for x in rows)
    if not topic_ids:raise ValueError('no canonical topics')
    if set(curated)-seen:raise ValueError(f'orphan curated source: {set(curated)-seen}')
    def stats(rows):
        return {'entries':len(rows),'statuses':dict(sorted(Counter(x['status'] for x in rows).items())),
                'verified_statements':sum(len(x['statements']) for x in rows if x['status'] in ('VERIFIED_SYMBOLIC','VERIFIED_NUMERIC'))}
    summary={'schema_version':1,'topics':len(topic_ids),'source_files':len(files),'source_digest':hash_text('\n'.join(jsonline(x['source']) for x in all_rows)),
             'verifier_fingerprints':fingerprints,
             'curated_sha256':hashlib.sha256((directory/'curated.jsonl').read_bytes()).hexdigest(),
             'semantic_candidates':dict(sorted(Counter(x['semantic_triage']['candidate'] for x in all_rows).items())),
             'verified_by_kind':dict(sorted(Counter(x['semantic_kind'] for x in all_rows if x['status'] in ('VERIFIED_SYMBOLIC','VERIFIED_NUMERIC')).items())),
             **stats(all_rows),'by_stage':{k:stats([x for x in all_rows if x['stage']==k]) for k in sorted({x['stage'] for x in all_rows})},
             'scope':'All source strings indexed; only explicit numeric relations and curated CAS statements verified. Not topic certification.'}
    files['summary.json']=json.dumps(summary,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    return files,summary

def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true')
    p.add_argument('--root',type=Path,default=ROOT);a=p.parse_args()
    files,s=compile_registry(a.root);dest=a.root/'data/formulas'
    actual={x.relative_to(dest).as_posix() for x in (dest/'records').rglob('*.jsonl')}
    expected={x for x in files if x.startswith('records/')}
    if a.write:
        for name in actual-expected:(dest/name).unlink()
        for name,content in files.items():
            f=dest/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(content,encoding='utf-8')
    else:
        drift=sorted(actual-expected|{k for k,v in files.items() if not (dest/k).is_file() or (dest/k).read_text(encoding='utf-8')!=v})
        if drift:raise SystemExit('Formula registry out of date: '+', '.join(drift))
    print(json.dumps(s,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
