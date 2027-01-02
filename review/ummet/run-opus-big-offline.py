import argparse, pathlib, zipfile, hashlib, json, time, unicodedata, shutil
import ctranslate2 as ct, sentencepiece as sp
parser=argparse.ArgumentParser();parser.add_argument('--archives',type=pathlib.Path,required=True);args=parser.parse_args();base=args.archives.resolve();repo=pathlib.Path(__file__).resolve().parent
archive=base/'en-tr-big.zip';sha=hashlib.file_digest(archive.open('rb'),'sha256').hexdigest();assert sha=='eb6a9208329033463b5391d0363f9bb7b5b30a13f90da08ffec208b20b0daa35'
d=base/'en-tr-big';d.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
 names=z.namelist();model=next(x for x in names if x.endswith('.npz'));vocab=next(x for x in names if x.endswith('.vocab.yml'))
 for n in [model,vocab,'source.spm','target.spm','README.md','LICENSE','LICENSE-CC-BY-4.0']:
  assert pathlib.PurePosixPath(n).name==n
  with z.open(n) as f,(d/n).open('wb') as w:shutil.copyfileobj(f,w)
dest=d/'ct2'
if not dest.exists():ct.converters.MarianConverter(str(d/model),[str(d/vocab)]).convert(str(dest),quantization='int8')
source=sp.SentencePieceProcessor(model_file=str(d/'source.spm'));target=sp.SentencePieceProcessor(model_file=str(d/'target.spm'))
translator=ct.Translator(str(dest),device='cpu',compute_type='int8',inter_threads=1,intra_threads=2)
fixture=json.loads((repo/'eight-language-review-packet.json').read_text())['cases']
prior=json.loads((repo/'opus-runtime-20261231.json').read_text())['results'][0]['cases']; old={x['id']:x for x in prior}
inputs=[source.encode(unicodedata.normalize('NFC',x['source_text']).replace('’',"'"),out_type=str)for x in fixture]
t=time.monotonic();out=translator.translate_batch(inputs,beam_size=6,length_penalty=1,max_decoding_length=128);elapsed=time.monotonic()-t
res={'scope':'synthetic ordinary nonreligious chat only','pair':'eng→tur','model':'Helsinki-NLP/opus-mt-tc-big-en-tr','archive':'https://object.pouta.csc.fi/Tatoeba-MT-models/eng-tur/opusTCv20210807%2Bbt_transformer-big_2022-02-25.zip','archive_sha256':sha,'archive_bytes':archive.stat().st_size,'license':'Apache-2.0 OR CC-BY-4.0 (archive README)','runtime':f'CTranslate2 {ct.__version__}; SentencePiece {sp.__version__}; CPU int8; fixed beam 6 for comparison (publisher decoder recommends 4)','normalization':'NFC and apostrophe; not full Moses reference pipeline','seconds':round(elapsed,3),'approval_count':0,'production_ready':False,'cases':[]}
for x,y in zip(fixture,out):
 text=target.decode(y.hypotheses[0]);assert text.strip();src=x['source_text'];o=old[x['id']];assert o['source_sha256']==hashlib.sha256(src.encode()).hexdigest()
 res['cases'].append({'id':x['id'],'category':x['category'],'source':src,'source_sha256':o['source_sha256'],'prior_output':o['output'],'prior_sha256':o['output_sha256'],'output':text,'output_sha256':hashlib.sha256(text.encode()).hexdigest(),'status':'machine_draft','reviewed':False})
 print(x['id'],src,'\n old:',o['output'],'\n new:',text,flush=True)
(base/'big-runtime-result.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print('done',len(res['cases']),res['seconds'],flush=True)
