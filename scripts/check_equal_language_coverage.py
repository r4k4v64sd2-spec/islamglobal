"""World language planning, preserving initial 181 ISO identities; never certification."""
import argparse, hashlib, json, pathlib, re
from collections import Counter
ROOT=pathlib.Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def digest(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def targets(base,extra):
    out={}
    for r in base+extra:
        iso=r['iso6393']; tag=r.get('tag',r.get('proposedTag'))
        if not re.fullmatch('[a-z]{3}',iso) or not tag:raise ValueError('invalid language identity')
        out.setdefault(iso,[]).append(tag)
    if len(out)!=181 or len({t for ts in out.values() for t in ts})!=sum(map(len,out.values())):raise ValueError('target identity or route collision')
    return dict(sorted(out.items()))
def page_payload(site_root,root,variants):
    # A page unit binds every existing locale route, not just the base source.
    route_hashes={name:hashlib.sha256((site_root/name).read_bytes()).hexdigest() for name in sorted(variants)}
    return {'source_bytes_sha256':route_hashes[root],'routes':sorted(variants),'route_bytes_sha256':route_hashes}
def inventory():
    base=read('site/locales/current-languages.json')['rows']; extra=read('site/locales/language-goal-extension.json')['rows']
    languages=targets(base,extra)
    result=[]
    def add(kind,key,payload,source_status='source_record_present'):
        result.append({'kind':kind,'id':kind+':'+str(key),'source_sha256':digest(payload),'source_status':source_status})
    catalog=read('site/ders-katalogu.json'); bodies=read('site/ders-metinleri.json')
    assert {x['id'] for x in catalog['lessons']}==set(bodies)
    for x in catalog['lessons']:add('lesson',x['id'],{'metadata':x,'body':bodies[x['id']]})
    for x in catalog['sources']:add('source_metadata',x['id'],x)
    for s in read('site/kuran.json'):
        add('surah_index',s['number'],s)
        for verse in range(1,s['verses']+1):add('verse_coordinate',f'{s["number"]}:{verse}',{'surah':s['number'],'verse':verse},'coordinate_only_not_original_text')
    for x in read('site/365-okuma.json'):add('reading_day',x['day'],x)
    for x in read('site/marifetullah.json'):add('reflection',x['day'],x)
    library=read('portfolio/islamglobal-offline-library-audit.json')
    for x in library['catalogue']:add('library_metadata',digest(x['source_url'])[:24],x)
    for x in read('portfolio/islamglobal-historical-manuscripts.json')['records']:add('historical_manuscript_metadata',x['id'],x,'catalogue_only_independent_review_pending')
    for x in read('portfolio/islamglobal-2027-features.json')['features']:add('functional_acceptance',x['id'],x,'planned_acceptance_not_implementation')
    # Enumerate every HTML source route; group existing localized siblings without
    # treating the number of UI route variants as the number of languages.
    pages=sorted((ROOT/'site').rglob('*.html'))
    names={str(p.relative_to(ROOT/'site')) for p in pages}
    tags=sorted({t for ts in languages.values() for t in ts},key=len,reverse=True)
    groups={}
    for p in pages:
        name=str(p.relative_to(ROOT/'site'))
        group=name
        for tag in tags:
            suffix='-'+tag+'.html'
            if name.endswith(suffix) and name[:-len(suffix)]+'.html' in names:
                group=name[:-len(suffix)]+'.html';break
        groups.setdefault(group,[]).append(name)
    for root,variants in sorted(groups.items()):
        add('page_and_ui',root,page_payload(ROOT/'site',root,variants))
    assert len({x['id'] for x in result})==len(result)
    return languages,result,groups
def row(unit,iso):
    return {'id':unit['id'],'language_iso6393':iso,'source_sha256':unit['source_sha256'],'source_status':unit['source_status'],'translation_revision':None,'equivalence_review':None,'expert_review':None,'native_language_review':None,'reuse_rights':None,'accessibility_test':None,'functional_test':None,'production_readback':None,'status':'evidence_not_registered'}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--language',help='Export a single ISO639-3 identity, not a locale variant')
    ap.add_argument('--output',type=pathlib.Path,help='New JSONL file only; requires --language')
    ap.add_argument('--require-complete',action='store_true',help='Fail closed until independent evidence is registered for all units')
    args=ap.parse_args()
    languages,units,groups=inventory();counts=dict(sorted(Counter(x['kind'] for x in units).items()))
    assert len(languages)==181 and counts['verse_coordinate']==6236
    assert sum(map(len,groups.values()))==len(list((ROOT/'site').rglob('*.html')))
    assert len({u['id'] for u in units})==len(units) and len(set(languages))==181
    # Negative fixture: a dropped supplemental language cannot silently pass.
    b=read('site/locales/current-languages.json')['rows'];e=read('site/locales/language-goal-extension.json')['rows']
    for invalid in (e[:-1],e+[e[0]]):
        try:targets(b,invalid)
        except ValueError:pass
        else:raise AssertionError('bad language set accepted')
    assert row(units[0],next(iter(languages)))['expert_review'] is None
    summary={'unique_iso_languages':len(languages),'source_html_routes':sum(map(len,groups.values())),'source_units_by_kind':counts,'planned_unit_language_pairs':len(units)*len(languages),'certified_complete_languages':None,'production_verified_languages':None,'status':'planning_inventory_no_translation_approval','note':'Different kinds overlap semantically; these pairs are review obligations, not new independent projects or completed content.'}
    from build_world_language_scope import inventory as world_inventory
    world=read('site/locales/world-catalog.json')
    _, initial, _, individuals, macros, specials=world_inventory(world,read('site/locales/current-languages.json'),read('site/locales/language-goal-extension.json'))
    eligible=individuals|initial
    summary['ultimate_scope']='all_world_languages'
    summary['fixed_target_limit']=None
    summary['initial_delivery_wave_iso_identities']=len(languages)
    summary['catalog_individual_languages']=len(individuals)
    summary['catalog_macro_groups']=len(macros)
    summary['catalog_special_codes_not_languages']=len(specials)
    summary['planned_individual_unit_language_pairs']=len(units)*len(individuals)
    summary['retained_initial_macro_unit_pairs']=len(units)*len(initial&macros)
    print(json.dumps(summary,ensure_ascii=False))
    if args.output:
        if args.language not in eligible:ap.error('valid individual ISO language or existing initial-wave macro required')
        with args.output.open('x',encoding='utf-8') as f:
            for unit in units:f.write(json.dumps(row(unit,args.language),ensure_ascii=False)+'\n')
    if args.require_complete:raise SystemExit('Equal-language release gate OPEN: registered independent evidence is absent; cannot certify all world languages.')
if __name__=='__main__':main()
