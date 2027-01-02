"""Offline metadata gate; no source content reads or claims of production approval."""
import hashlib,json, pathlib, urllib.parse
from pathlib import Path
ROOT=pathlib.Path(__file__).resolve().parents[2]
HERE=pathlib.Path(__file__).resolve().parent
def check(data,proof,world,scope):
    ids={r[0]:r for r in world['rows']};initial=set(scope['initial_delivery_wave']['ids'])
    ind={k for k,r in ids.items() if r[3]=='individual'}
    seen=set();modes={k:set() for k in data['per_mode']}
    assert not data['public_release'] and not proof['public_release']
    assert data['summary']['approved_languages']==0 and data['summary']['catalog_individual_languages']==len(ind)
    for r in data['language_candidates']:
        i=r['iso6393'];assert i in ids and ids[i][3]!='special' and i not in seen
        seen.add(i);assert r['scope']==ids[i][3] and r['initial_wave']==(i in initial) and r['public_release'] is False
        for m,opts in r['source_options'].items():
            assert m in modes and opts; modes[m].add(i)
            keys=set()
            for v in opts:
                key=(v['provider'],v['key']);assert key not in keys;keys.add(key)
                assert v['publication']=='blocked' and v['native_review']=='pending' and v['scholarly_review']=='pending'
                u=urllib.parse.urlsplit(v['source']);assert u.scheme=='https' and u.netloc and not u.username and not u.password
                assert v['mapping_scope']==ids[i][3]
    for m,ls in modes.items():
        t=data['per_mode'][m]
        assert t['individual_candidate_ids']==len(ls&ind)
        assert t['macro_candidate_groups']==len(ls-ind)
        assert t['outside_initial_individual_ids']==len((ls&ind)-initial)
        assert t['initial_ids']==len(ls&initial)
        assert t['individual_without_candidate_in_these_sources']==len(ind-ls) and t['approved']==0
    assert data['summary']['mapped_individuals_with_any_candidate']==len(seen&ind)
    assert data['summary']['outside_initial_individuals_with_any_candidate']==len((seen&ind)-initial)
    assert {r['iso6393'] for r in proof['quran_text']}=={'aar','run','mos'}
    assert all(r['exact_coordinates'] and r['rows']==6236 and r['nonempty_translations'] and not r['public_release'] for r in proof['quran_text'])
    assert len(proof['hadith'])==8 and sum(r['rows'] for r in proof['hadith'])==5195
    quarantined=[r for r in proof['hadith'] if r['state']=='quarantined'];assert len(quarantined)==1 and quarantined[0]['iso6393']=='tgl' and quarantined[0]['missing_field_ids']=={'explanation':['2754']}
    assert all(r['version_current'] and not r['public_release'] and not any(r['arabic_differences'].values()) and not r['arabic_missing_ids'] for r in proof['hadith'])
    assert len(proof['book'])==3 and all(r['pdf_head_status']==200 and not r['local_file'] and not r['public_release'] for r in proof['book'])
    assert all(r['publication']=='blocked' for x in data['language_candidates'] for rows in x['source_options'].values() for r in rows)
    # Exact title code mapping; Tagalog cannot also create Filipino or unrelated language proof.
    tgl=next(x for x in data['language_candidates'] if x['iso6393']=='tgl')
    assert any(v['key']=='tagalog_rwwad' for v in tgl['source_options']['quran_meal'])
    for row in data['language_candidates']:
        assert all(v['key']!='tagalog_rwwad' or row['iso6393']=='tgl' for vs in row['source_options'].values() for v in vs)
    return len(seen)
if __name__=='__main__':
    import sys,copy
    root=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT
    here=Path(sys.argv[2]) if len(sys.argv)>2 else HERE
    data=json.loads((here/'world-source-matrix.json').read_text());proof=json.loads((here/'private-file-proof.json').read_text())
    w=root/'site/locales/world-catalog.json';world=json.loads(w.read_text());scope=json.loads((root/'site/locales/world-language-scope.json').read_text())
    assert data['world_catalog_sha256']==hashlib.sha256(w.read_bytes()).hexdigest()
    n=check(data,proof,world,scope)
    cases=[
      lambda d,p:d.update(public_release=True),
      lambda d,p:d['summary'].update(approved_languages=1),
      lambda d,p:d['language_candidates'].append(d['language_candidates'][0]),
      lambda d,p:d['language_candidates'][0].update(scope='special'),
      lambda d,p:d['per_mode']['quran_meal'].update(approved=1),
      lambda d,p:p['quran_text'][0].update(rows=6235),
      lambda d,p:p['hadith'][0].update(state='private_structure_verified'),
      lambda d,p:p['book'][0].update(public_release=True),
      lambda d,p:d['language_candidates'][0].update(public_release=True),
    ]
    for mutate in cases:
        d,p=copy.deepcopy(data),copy.deepcopy(proof);mutate(d,p)
        try:check(d,p,world,scope)
        except AssertionError:pass
        else:raise AssertionError('invalid metadata was accepted')
    print(f'World source matrix: {n} individual/macro candidate identities; {len(cases)}/9 negative cases rejected; no approvals or publication')
