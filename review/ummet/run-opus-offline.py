import pathlib, zipfile, hashlib, json, time, unicodedata, shutil, argparse
import ctranslate2 as ct, sentencepiece as sp
parser=argparse.ArgumentParser(description='Offline synthetic OPUS evaluation; provide downloaded exact archives')
parser.add_argument('--archives',required=True,type=pathlib.Path)
args=parser.parse_args()
base=args.archives.resolve()
repo=pathlib.Path(__file__).resolve().parent
expected={'tr-en':'922ad7b9477022437deb3bddae42a2c0e09abb39b0a1ec0be05d1021b96beffd','en-trk':'b2fdfc681dd7276680c372c58334ad0f4e440438ce32ef4eb6cdd75c25ff434a'}
urls={'tr-en':'https://object.pouta.csc.fi/OPUS-MT-models/tr-en/opus-2020-01-16.zip','en-trk':'https://object.pouta.csc.fi/Tatoeba-MT-models/eng-trk/opus2m-2020-08-01.zip'}
tr=['Merhaba, umarım günün iyi geçiyordur.','Yardımın için teşekkür ederim.','Ne demek istediğini açıklar mısın?','Mesajımın paylaşılmasına izin vermedim.','12 kitap var ve 3 tanesi eksik.','Toplantı sabah saat 9’da başlıyor.','Bu bilginin doğru olup olmadığından emin değilim.','Lütfen kimsenin özel bilgilerini paylaşmayın.','Fikrine saygı duyuyorum ama farklı düşünüyorum.','Önceki mesajımda bir hata yaptım.','Tehdit içeren mesajı bir moderatöre bildirin.','Özgün kaynağı bulmak için yardım ister misiniz?']
cases=json.loads((repo/'eight-language-review-packet.json').read_text())['cases']; results=[]
for pair,rows in [('en-trk',[c['source_text'] for c in cases]),('tr-en',tr)]:
 zpath=base/(pair+'.zip');h=hashlib.file_digest(zpath.open('rb'),'sha256').hexdigest();assert h==expected[pair]
 d=base/pair;d.mkdir(exist_ok=True)
 with zipfile.ZipFile(zpath) as z:
  names=z.namelist(); model=next(x for x in names if x.endswith('.npz'));vocab=next(x for x in names if x.endswith('.vocab.yml'))
  for n in [model,vocab,'source.spm','target.spm','README.md','LICENSE','LICENSE-CC-BY-4.0']:
   assert pathlib.PurePosixPath(n).name==n
   with z.open(n) as f,(d/n).open('wb') as w:shutil.copyfileobj(f,w)
 dest=d/'ct2'
 if not dest.exists():ct.converters.MarianConverter(str(d/model),[str(d/vocab)]).convert(str(dest),quantization='int8')
 source=sp.SentencePieceProcessor(model_file=str(d/'source.spm'));target=sp.SentencePieceProcessor(model_file=str(d/'target.spm'))
 translator=ct.Translator(str(dest),device='cpu',compute_type='int8',inter_threads=1,intra_threads=2)
 ins=[]
 for line in rows:
  tok=source.encode(unicodedata.normalize('NFC',line).replace('’',"'"),out_type=str)
  if pair=='en-trk':tok=['>>tur<<']+tok
  ins.append(tok)
 t=time.monotonic();out=translator.translate_batch(ins,beam_size=6,length_penalty=1,max_decoding_length=128);elapsed=time.monotonic()-t
 record={'pair':'eng→tur' if pair=='en-trk' else 'tur→eng','archive':urls[pair],'archive_sha256':h,'archive_bytes':zpath.stat().st_size,'license':'Apache-2.0 OR CC-BY-4.0 (archive README)','runtime':f'CTranslate2 {ct.__version__}; SentencePiece {sp.__version__}; CPU int8, beam 6','normalization':'NFC and apostrophe; not full Moses reference pipeline','seconds':round(elapsed,3),'cases':[]}
 for c,src,res in zip(cases,rows,out):
  txt=target.decode(res.hypotheses[0]); assert txt.strip()
  record['cases'].append({'id':c['id'],'category':c['category'],'source':src,'source_sha256':hashlib.sha256(src.encode()).hexdigest(),'output':txt,'output_sha256':hashlib.sha256(txt.encode()).hexdigest(),'status':'machine_draft','reviewed':False})
  print(pair,c['id'],src,'=>',txt,flush=True)
 results.append(record)
 (base/'runtime-result.json').write_text(json.dumps({'scope':'synthetic secular chat only; no independent review','results':results,'approval_count':0},ensure_ascii=False,indent=2)+'\n')
print('done',sum(len(r['cases'])for r in results),'outputs')
