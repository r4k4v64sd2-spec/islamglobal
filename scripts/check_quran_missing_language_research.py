"""Evidence-only guard: missing-language research does not authorize publication."""
from pathlib import Path
from urllib.parse import urlsplit
from copy import deepcopy
import argparse, json, re

def need(condition, message):
    if not condition:
        raise ValueError(message)

def walk(obj):
    if isinstance(obj, dict):
        for k,v in obj.items():
            yield k,v
            yield from walk(v)
    elif isinstance(obj,list):
        for v in obj:
            yield from walk(v)

def validate(report,catalog):
    need(report['schema']==1 and report['count_change']==0,'research is not approval')
    rows=catalog['targets']
    idx={r['iso6393']:r for r in rows}
    need(len(idx)==len(rows)==181,'target identity count')
    covered={c for c,r in idx.items() if r['editions'] or r['supplemental_editions'] or r['arabic_portal']}
    need(len(covered)==catalog['target_with_publisher_option']==87,'catalog baseline changed')
    need(181-len(covered)==catalog['target_missing']==94,'missing count changed')
    need(catalog['local_approved_downloads']==0,'approved counter requires independent reconciliation')
    need(report['catalog_baseline']=={'targets':181,'publisher_options':87,'missing':94,'approved_local_downloads':0},'report baseline')
    ids=[x['iso6393'] for x in report['targets']]
    need(len(ids)==len(set(ids))==report['distinct_missing_targets_reviewed']==22,'unique identity count')
    need(set(ids)<=set(idx)-covered,'research target not an uncovered ISO identity')
    need(sum(len(x['candidate_evidence']) for x in report['targets'])==report['research_observations']==23,'evidence count')
    need(len(report['provenance'])==2 and all(re.fullmatch('[0-9a-f]{64}',r['sha256']) for r in report['provenance']),'source digest')
    for t in report['targets']:
        need(t['public_download_allowed'] is False and t['independent_review'] is False and t['rights_verified'] is False,'unauthorized publication')
        need(t['name']==idx[t['iso6393']]['name'] and t['next_action'].strip(),'identity or next step')
        need(bool(t['candidate_evidence']),'missing evidence')
        for e in t['candidate_evidence']:
            need(e.get('iso6393',e.get('iso'))==t['iso6393'],'source identity mismatch')
            for f in ('publish','local_public_file','independent_review'):
                need(e.get(f,False) is False,'evidence has approval claim')
        if t['iso6393']=='bel':
            need(t['priority']=='quarantine_conflict','conflicting edition must be quarantined')
    for k,v in walk(report):
        need(k not in {'email','body','text','raw_text','audio','base64','password','token','private_url'},'non-metadata field')
        if isinstance(v,str) and v.startswith(('http://','https://')):
            u=urlsplit(v)
            need(u.scheme=='https' and bool(u.hostname) and not(u.username or u.password),'unsafe URL')
    return len(ids)

def main():
    parser=argparse.ArgumentParser()
    root=Path(__file__).resolve().parents[1]
    parser.add_argument('--report',type=Path,default=root/'review/quran-missing-language-research-20261231.json')
    parser.add_argument('--catalog',type=Path,default=root/'portfolio/islamglobal-quran-download-catalog.json')
    args=parser.parse_args()
    report=json.loads(args.report.read_text());catalog=json.loads(args.catalog.read_text())
    n=validate(report,catalog)
    cases={
      'publication flag':lambda r:r['targets'][0].update(public_download_allowed=True),
      'rights flag':lambda r:r['targets'][0].update(rights_verified=True),
      'duplicate ISO':lambda r:r['targets'].__setitem__(1,deepcopy(r['targets'][0])),
      'invalid source ISO':lambda r:r['targets'][0]['candidate_evidence'][0].update(iso6393='zzz'),
      'inflated count':lambda r:r.update(count_change=1),
      'quarantine removed':lambda r:next(t for t in r['targets'] if t['iso6393']=='bel').update(priority='rights_and_edition'),
      'private data':lambda r:r['targets'][0].update(email='example@example.invalid'),
      'insecure URL':lambda r:r['targets'][0].update(link='http://example.invalid/')
    }
    for name,mutate in cases.items():
        bad=deepcopy(report);mutate(bad)
        try:validate(bad,catalog)
        except ValueError:continue
        raise SystemExit('Rejected guard failure: '+name)
    print(f'PASS: {n} distinct missing targets; 23 observations; {len(cases)} negative tests; 0 new approvals.')
if __name__=='__main__':main()
