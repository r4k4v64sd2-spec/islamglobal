"""Verify official Punjabi SQLite ZIP without editing the original CSV or DB."""
import csv,sqlite3,pathlib,hashlib,zipfile,json,tempfile
p=pathlib.Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
source=p/'pa-provider-alternative.sqlite';csvfile=p/'pa-provider-download.bin'
manifest=json.loads((p/'manifest.json').read_text())
pa=next(e for e in manifest['entries'] if e['provider_code']=='pa')
assert sha(csvfile.read_bytes())==pa['sha256']
with zipfile.ZipFile(source) as z:
 assert z.namelist()==['pa.sqlite'] and z.getinfo('pa.sqlite').file_size<25000000 and z.testzip() is None
 raw=z.read('pa.sqlite')
with tempfile.TemporaryDirectory() as d:
 q=pathlib.Path(d)/'pa.sqlite';q.write_bytes(raw)
 db=sqlite3.connect('file:'+str(q)+'?mode=ro&immutable=1',uri=True)
 assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
 assert {x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}=={'categories','hadeeths','category_hadeeth','sqlite_sequence'}
 rows=db.execute('SELECT id,title,hadeeth,explanation,hadeeth_ar,grade,attribution FROM hadeeths').fetchall()
 assert len(rows)==len({r[0] for r in rows}) and all(all(str(x or '').strip() for x in r) for r in rows)
 assert db.execute("SELECT count(*) FROM category_hadeeth x LEFT JOIN categories c ON c.id=x.category_id LEFT JOIN hadeeths h ON h.id=x.hadeeth_id WHERE c.id IS NULL OR h.id IS NULL").fetchone()[0]==0
 assert db.execute("SELECT count(*) FROM categories c LEFT JOIN categories a ON c.parent_id=a.id WHERE c.parent_id IS NOT NULL AND c.parent_id<>0 AND a.id IS NULL").fetchone()[0]==0
 cats=db.execute('SELECT count(*) FROM categories').fetchone()[0];maps=db.execute('SELECT count(*) FROM category_hadeeth').fetchone()[0]
 db.close()
prefix={}
with csvfile.open(encoding='utf-8-sig',newline='') as f:
 r=csv.reader(f,strict=True);next(r);h=next(r)
 try:
  for row in r:
   assert len(row)==len(h);prefix[int(row[0])]=dict(zip(h,row))
 except csv.Error:line=r.line_num
assert line==pa['csv_failure_line']
arpath=p.parent/'batch2'/'ar-provider-download.bin'
assert sha(arpath.read_bytes())==manifest['arabic_sha256']
with arpath.open(encoding='utf-8-sig',newline='') as f:
 next(csv.reader(f)); ar={int(r['id']):r['hadith_text'] for r in csv.DictReader(f)}
overlap=0;exact=0;arabic=0
for i,t,h,e,a,g,ref in rows:
 if i in prefix:
  overlap+=1;exact+=all(prefix[i][k]==v for k,v in zip(('title','hadith_text','explanation','hadith_text_ar'),(t,h,e,a)))
 arabic+=i in ar and ar[i]==a
assert overlap==len(prefix)==exact and arabic==len(rows)
out={'source_url':'https://hadeethenc.com/en/browse/download/pa/sqlite','zip_sha256':sha(source.read_bytes()),'member_sha256':sha(raw),'database_integrity':'ok','rows':len(rows),'categories':cats,'mappings':maps,'orphan_mappings':0,'missing_required_fields':0,'unique_ids':len(rows),'csv_strict_prefix_records':len(prefix),'prefix_four_fields_exact':exact,'arabic_hadith_text_exact':arabic,'csv_version':'v1.36.0','database_edition_metadata':'not_embedded_unverified','status':'review_only_version_binding_pending','publishable':False}
(p/'pa-alternative.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
