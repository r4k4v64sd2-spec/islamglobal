"""Public language gap ledger: status metadata only, never religious content."""
import argparse,csv,html,io,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[1]
FIELDS=('iso6393','language_name','download_publisher_source_status','full_audio_publisher_index_status','audio_discovery_status','full_translation_status','independent_review_status')
UNKNOWN='not_established_by_this_ledger'
def unique(rows):
    out={}
    for r in rows:
        iso=r['iso6393']; name=r['name']
        if not re.fullmatch('[a-z]{3}',iso) or iso in out:raise ValueError('duplicate/invalid ISO identity')
        if not isinstance(name,str) or not name or name!=name.strip() or name[0] in '=+-@' or any(ord(c)<32 or ord(c)==127 for c in name):raise ValueError('unsafe language label')
        out[iso]=r
    if len(out)!=181:raise ValueError('expected 181 identities')
    return out
def build(d,a):
    dd=unique(d['targets']); aa=unique(a['rows'])
    if set(dd)!=set(aa):raise ValueError('catalog identity mismatch')
    rows=[]
    for iso,x in sorted(dd.items()):
        y=aa[iso]
        if x['name']!=y['name'] or sorted(x['tags'])!=sorted(y['tags']):raise ValueError('catalog label/tag mismatch')
        source=bool(x['editions'] or x['supplemental_editions'])
        portal=x['arabic_portal']
        if not isinstance(portal,bool) or (portal and iso!='ara'):raise ValueError('invalid Arabic portal flag')
        full=any(s['kind']=='meal_audio' and s['coverage']=='publisher_listed_complete' for s in y['sources'])
        lead=bool(y['sources'])
        rows.append(dict(zip(FIELDS,(
            iso,x['name'],
            'publisher_source_option' if source else 'arabic_original_portal_option' if portal else 'not_recorded',
            'publisher_listed_complete_meal' if full else 'not_recorded',
            'source_or_lead_recorded' if lead else 'not_recorded',
            UNKNOWN,UNKNOWN))))
    down=sum(r[FIELDS[2]]!='not_recorded' for r in rows)
    full=sum(r[FIELDS[3]]!='not_recorded' for r in rows)
    any_audio=sum(r[FIELDS[4]]!='not_recorded' for r in rows)
    if (down,181-down,full,any_audio,181-any_audio)!=(d['target_with_publisher_option'],d['target_missing'],a['publisher_listed_full_meal_languages'],a['target_with_any_source_or_lead'],a['no_source_or_lead']):raise ValueError('summary count mismatch')
    if d['target_identities']!=181 or a['target_languages']!=181:raise ValueError('catalog target mismatch')
    return {'schema_version':1,'catalog_dates':{'download':d['snapshot_date'],'audio':a['date']},'scope':'Publisher/source discovery evidence only. No completeness, verified translation, scholarly approval, permission or publication certification. Not recorded is not a worldwide absence. Arabic original recitation is not a translated meal.','counts':{'target_iso_identities':181,'download_source_or_arabic_portal':down,'download_source_not_recorded':181-down,'publisher_listed_complete_meal_audio':full,'full_meal_audio_index_not_recorded':181-full,'audio_source_or_lead_recorded':any_audio,'audio_source_or_lead_not_recorded':181-any_audio},'rows':rows}
def render(data):
    counts=data['counts']; rows=data['rows']
    b=io.StringIO(newline=''); w=csv.DictWriter(b,fieldnames=FIELDS,lineterminator='\r\n'); w.writeheader(); w.writerows(rows)
    esc=lambda v:html.escape(str(v),quote=True)
    cells={'publisher_source_option':'Yayıncı kaynak seçeneği / Publisher source option','arabic_original_portal_option':'Arapça asıl metin portalı / Arabic original portal','not_recorded':'Kayıt yok / Not recorded','publisher_listed_complete_meal':'Yayıncı tam meâl listesi / Publisher-listed complete translation audio','source_or_lead_recorded':'Kaynak veya aday / Source or lead'}
    body=''.join('<tr id="lang-'+esc(r[FIELDS[0]])+'"><th scope="row" lang="en">'+esc(r[FIELDS[1]])+' <code>'+esc(r[FIELDS[0]])+'</code></th>'+''.join('<td>'+esc(cells[r[k]])+'</td>' for k in FIELDS[2:5])+'<td>Belirlenmedi / Not established</td><td>Belirlenmedi / Not established</td></tr>' for r in rows)
    page=f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>181 dil açık kaynak araştırma tablosu · ISLAMGLOBAL</title><link rel="stylesheet" href="/language-gaps.css"></head><body><a class="skip" href="#main">İçeriğe geç / Skip to content</a><main id="main" tabindex="-1"><p><a href="/#destek">ISLAMGLOBAL · Destek / Support</a></p><h1>181 dilde açık kaynak araştırma tablosu</h1><p lang="en">Public language gap ledger — equal target coverage; not a translation or release certification.</p><p>İndirme kaynak seçeneği: {counts['download_source_or_arabic_portal']}/181 (Arapça asıl metin portalı dâhil); araştırılan: {counts['download_source_not_recorded']}. Yayıncı tam sesli meâl listesi: {counts['publisher_listed_complete_meal_audio']}/181; bu ölçütte eksik: {counts['full_meal_audio_index_not_recorded']}. Ses kaynağı veya aday: {counts['audio_source_or_lead_recorded']}/181; kayıt yok: {counts['audio_source_or_lead_not_recorded']}.</p><p>İndirme kataloğu: {esc(data['catalog_dates']['download'])}; ses kataloğu: {esc(data['catalog_dates']['audio'])}. Bunlar araştırma kayıtlarıdır. Kayıt yok, dünyada kaynak olmadığı anlamına gelmez. Tam içerik çevirisi ve bağımsız ilmî inceleme bu tablodan belirlenemez. Dosya kapsamı, telif, dinleme ve yayın onayı ayrı gerekliliklerdir. Arapça tilâvet diğer dillerdeki sesli meâl yerine sayılmaz.</p><p lang="en">Publisher/source discovery only. Missing records are research gaps, not proof of worldwide absence. No text, audio, source URLs, approval or reuse permission is provided here.</p><nav aria-label="Veri indirme / Data downloads"><a href="/language-gaps.csv" download>CSV indir / Download CSV</a><a href="/language-gaps.json" download>JSON indir / Download JSON</a></nav><p>Katkı: Bir ISO kodu seçip özgün yayıncı, eser adı, edisyon, kapsam, kullanım hakkı ve inceleme kanıtını mevcut katkı kanalına önerin. Kişisel veri veya izinsiz içerik paylaşmayın.</p><div class="table-scroll" role="region" aria-label="181 dil durum tablosu / Language status table" tabindex="0"><table><caption>181 benzersiz ISO 639-3 kimliği · ISO koduna göre sıralı / Sorted by ISO code</caption><thead><tr><th scope="col">Dil / Language</th><th scope="col">İndirme / Download</th><th scope="col">Tam sesli meâl listesi / Full audio index</th><th scope="col">Ses araştırması / Audio discovery</th><th scope="col">Tam çeviri / Full translations</th><th scope="col">Bağımsız inceleme / Independent review</th></tr></thead><tbody>{body}</tbody></table></div><p><a href="/#destek">Destek bölümüne dön / Back to support</a></p></main></body></html>\n"""
    css="""body{margin:0;background:#fafcf9;color:#143b2c;font:1rem/1.6 system-ui,sans-serif}main{max-width:80rem;padding:1rem;margin:auto}h1{line-height:1.25}a{color:#125139;text-decoration:underline}a:focus-visible,.table-scroll:focus-visible{outline:3px solid #14523b;outline-offset:3px}nav{display:flex;gap:1rem;flex-wrap:wrap}nav a{padding:.65rem;border:1px solid #14523b;border-radius:.5rem}.skip{position:absolute;left:1rem;transform:translateY(-160%)}.skip:focus{transform:none;background:white;padding:.5rem}.table-scroll{overflow:auto;border:1px solid #527062;margin-block:1rem}table{border-collapse:collapse;width:100%;min-width:57rem}caption{text-align:left;font-weight:700;padding:.7rem}th,td{padding:.65rem;text-align:left;vertical-align:top;border:1px solid #a9bcb2}thead th{background:#143e2e;color:white} nav{border-color:#e6b5c4}tbody tr:nth-child(even){background:#f9edf1}tbody tr:target{outline:2px solid #8b435e;outline-offset:-2px;background:#f4dce5;scroll-margin-block:1rem}code{font-size:.9em;white-space:nowrap}\n"""
    return {'language-gaps.json':(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode(),'language-gaps.csv':b.getvalue().encode('utf-8-sig'),'language-gaps.html':page.encode(),'language-gaps.css':css.encode()}
def selftest(d,a):
    from copy import deepcopy
    data=build(d,a); files=render(data)
    assert len(data['rows'])==181 and all(set(r)==set(FIELDS) for r in data['rows'])
    assert list(csv.DictReader(io.StringIO(files['language-gaps.csv'].decode('utf-8-sig'))))==data['rows']
    assert json.loads(files['language-gaps.json'])==data
    assert files['language-gaps.html'].count(b'<th scope="row"')==181
    assert all(('id="lang-'+r['iso6393']+'"').encode() in files['language-gaps.html'] for r in data['rows'])
    assert all(b'https://' not in v and b'<script' not in v for v in files.values())
    assert files==render(build(d,a))
    for bad in ('duplicate','drop','formula','count','mismatch'):
        dd,aa=deepcopy(d),deepcopy(a)
        if bad=='duplicate':dd['targets'][-1]=dd['targets'][0]
        elif bad=='drop':aa['rows'].pop()
        elif bad=='formula':dd['targets'][0]['name']='=unsafe'
        elif bad=='count':dd['target_missing']+=1
        elif bad=='mismatch':aa['rows'][0]['name']='Wrong name'
        try:build(dd,aa)
        except ValueError:pass
        else:raise AssertionError('accepted '+bad)
    return files
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');args=ap.parse_args()
    d=json.loads((ROOT/'portfolio/islamglobal-quran-download-catalog.json').read_text(encoding='utf-8'))
    a=json.loads((ROOT/'portfolio/islamglobal-quran-audio-directory.json').read_text(encoding='utf-8'))
    files=selftest(d,a)
    for root in (ROOT/'site',ROOT/'deploy/holding-20261230'):
        for name,value in files.items():
            p=root/name
            # The full candidate has a dedicated support page; the public holding has an in-page section.
            if root == ROOT/'site' and name == 'language-gaps.html':
                value=value.replace(b'href="/#destek"',b'href="/destek.html#main"')
            if args.check:assert p.read_bytes()==value,str(p)
            else:p.write_bytes(value)
    print('181 ISO targets; deterministic CSV/JSON/HTML/CSS; 5 invalid-input regressions; no content or source URLs.')
if __name__=='__main__':main()
