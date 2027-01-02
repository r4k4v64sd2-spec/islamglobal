"""Private bytes-only validation: metadata output contains no translated text."""
import csv,hashlib,html,json,re,sqlite3,sys,zipfile
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1]); ref=Path(sys.argv[2])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def meta(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
q=json.loads((root/'quranenc.json').read_text())['translations']
bykey={x['key']:x for x in q}
coord=[(s['number'],a) for s in json.loads((ref/'site/kuran.json').read_text()) for a in range(1,s['verses']+1)]
assert len(coord)==6236
text_records=[]
for key,iso in {'afar_hamza':'aar','ikirundi_gehiti':'run','moore_rwwad':'mos'}.items():
 edition=bykey[key]; zpath=root/(key+'.zip')
 with zipfile.ZipFile(zpath) as z:
  members=z.infolist(); assert len(members)==1
  i=members[0]; assert i.filename==key+'.sqlite' and not i.is_dir() and i.file_size<30_000_000 and z.testzip() is None
  f=root/i.filename; assert f.read_bytes()==z.read(i)
 db=sqlite3.connect(f.resolve().as_uri()+'?mode=ro&immutable=1',uri=True);db.execute('PRAGMA query_only=ON')
 assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
 rs=db.execute('SELECT id,sura,aya,translation,footnotes FROM translations ORDER BY sura,aya').fetchall();db.close()
 miss=[f'{s}:{a}' for i,s,a,t,ft in rs if not isinstance(t,str) or not t.strip()]
 observed=[(s,a) for _,s,a,_,_ in rs]
 assert observed==coord and len({r[0] for r in rs})==6236 and not miss
 text_records.append({'iso6393':iso,'key':key,'version':edition['version'],'title':edition['title'],'source':edition['database_url'],
                      'zip':meta(zpath),'sqlite':meta(f),'suras':len({x[1] for x in rs}),'rows':len(rs),'exact_coordinates':True,'nonempty_translations':True,
                      'state':'private_structure_verified','native_review':'pending','scholarly_review':'pending','rights':'conditional_provider_terms; independent approval pending','public_release':False})
def rows(code):
 p=root/f'hadith-{code}.bin'
 with p.open(encoding='utf-8-sig',newline='') as f:
  r=csv.reader(f,strict=True);m=next(r);hdr=next(r);data=list(r)
 if any(len(x)!=len(hdr) for x in data):raise ValueError('row column mismatch')
 ver=re.search(r'\(v([0-9.]+)\)',m[0]).group(1)
 assert f'https://hadeethenc.com/{code}' in m[0] and f'https://hadeethenc.com/en/check/{code}/v{ver}' in m[0]
 return p,'v'+ver,[dict(zip(hdr,x)) for x in data]
ap,av,ar=rows('ar');arabic={r['id']:r for r in ar}
assert len(arabic)==len(ar) and sha(ap)=='3a82c6015e27365865301d82d8c4a7fb37f8c6901f54de945663e978f4a16695'
hadith=[]
for code,iso in {'tl':'tgl','prs':'prs','mos':'mos','mg':'mlg','bm':'bam','rn':'run','yao':'yao','kmr':'kmr'}.items():
 p,v,rs=rows(code); ids=[r['id'] for r in rs]
 assert all(i.isdigit() for i in ids) and len(set(ids))==len(ids)
 assert all(r['lang']==code and r['link']==f"https://hadeethenc.com/{code}/browse/hadith/{r['id']}" for r in rs)
 status_page=root/f'version-{code}.raw'
 phrase=f"The verion '{v[1:]}' of the translation '{code}' is up to date"
 current=phrase in html.unescape(status_page.read_text())
 empty={k:[r['id'] for r in rs if not r.get(k,'').strip()] for k in ['title','hadith_text','explanation','grade','takhrij']}
 arabic_diffs={k:[] for k in ['title','hadith_text','explanation','grade','takhrij']}
 missing=[]
 for r in rs:
  arw=arabic.get(r['id'])
  if not arw:missing.append(r['id']);continue
  for k in arabic_diffs:
   if r[k+'_ar'].strip()!=arw[k].strip():arabic_diffs[k].append(r['id'])
 blocked=bool(any(empty.values()) or any(arabic_diffs.values()) or missing or not current)
 hadith.append({'iso6393':iso,'provider_code':code,'version':v,'source':f'https://hadeethenc.com/en/browse/download/{code}/csv',
                'version_check':f'https://hadeethenc.com/en/check/{code}/{v}','file':meta(p),'version_evidence':meta(status_page),'version_current':current,'rows':len(rs),
                'missing_fields':{k:len(v) for k,v in empty.items()},'missing_field_ids':{k:v for k,v in empty.items() if v},
                'arabic_differences':{k:len(v) for k,v in arabic_diffs.items()},'arabic_difference_ids':{k:v for k,v in arabic_diffs.items() if v},'arabic_missing_ids':missing,
                'state':'quarantined' if blocked else 'private_structure_verified','native_review':'pending','scholarly_review':'pending','rights':'conditional_provider_terms; independent approval pending','public_release':False})
book=[]
for code,iso,i in [('aa','aar','886880'),('rn','run','2837439'),('mos','mos','2837461')]:
 p=root/f'item-{code}.html';s=p.read_text();hdr=root/f'item-{code}-pdf.headers';h=hdr.read_text()
 title=html.unescape(re.search(r'<title[^>]*>(.*?)</title>',s,re.S|re.I).group(1)).strip()
 pdfs=list(dict.fromkeys(re.findall(r'https://[^"<>\s]+\.pdf(?:\?[^"<>\s]*)?',s,re.I)))
 assert re.search(r'<html[^>]*lang="'+code+'"',s) and len(pdfs)==1 and re.search(r'HTTP/2 200',h) and re.search(r'content-type:\s*application/pdf',h,re.I)
 book.append({'iso6393':iso,'provider_code':code,'item_id':i,'title':title,'catalog_url':f'https://islamhouse.com/{code}/books/{i}/',
              'pdf_source':pdfs[0],'pdf_head_status':200,'pdf_head_bytes':int(re.findall(r'content-length:\s*(\d+)',h,re.I)[-1]),'catalog_sha256':sha(p),
              'head_sha256':sha(hdr),'state':'book_item_metadata_and_pdf_HEAD_only','local_file':False,'rights':'item_specific_permission_pending','public_release':False})
out={'schema':1,'scope':'Provider metadata and private file structure, no independent approval','date':'2027-01-02',
 'quran_text':text_records,'hadith_arabic_reference':{'version':av,'rows':len(ar),'sha256':sha(ap),'matches_previous_manifest':True},
 'hadith':hadith,'book':book,'public_release':False}
print(json.dumps(out,ensure_ascii=False,indent=2))
