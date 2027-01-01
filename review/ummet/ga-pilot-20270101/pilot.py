import ctranslate2 as ct, sentencepiece as sp, pathlib, hashlib, json, unicodedata
from datetime import datetime, timezone
P=pathlib.Path('.')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def engine(m):
    d=P/m
    model=next(d.glob('*.npz'));vocab=next(d.glob('*vocab.yml'))
    target=P/(m+'-int8')
    if not target.exists():ct.converters.MarianConverter(str(model),[str(vocab)]*2).convert(str(target),quantization='int8')
    tr=ct.Translator(str(target),device='cpu',compute_type='int8',inter_threads=1,intra_threads=2)
    src=sp.SentencePieceProcessor(model_file=str(d/'source.spm'))
    tgt=sp.SentencePieceProcessor(model_file=str(d/'target.spm'))
    def translate(rows):
        return [tgt.decode(r.hypotheses[0]) for r in tr.translate_batch([src.encode(unicodedata.normalize('NFC',s),out_type=str) for s in rows],beam_size=6,max_decoding_length=128)]
    return translate,dict(archive_sha256=sha(P/(m+'.zip')),archive_bytes=(P/(m+'.zip')).stat().st_size,model_sha256=sha(model),source_sp_sha256=sha(d/'source.spm'),target_sp_sha256=sha(d/'target.spm'),runtime_artifacts={f.name:sha(f) for f in sorted(target.iterdir()) if f.is_file()})
cases=json.loads((P/'input.json').read_text());forward,a=engine('en-gaa');reverse,b=engine('gaa-en');generated=forward([c['source'] for c in cases]);roundtrip=reverse(generated)
for c,g,r in zip(cases,generated,roundtrip):
    c.update(ga_machine_output=g,english_round_trip=r,independent_review='NOT_RUN',reverse_input_native=False)
assert len(cases)==20 and all(c['ga_machine_output'].strip() and c['english_round_trip'].strip() for c in cases)
out=dict(scope='synthetic ordinary chat only; no real conversations or scripture',status='RUNTIME_SMOKE_ONLY_NOT_APPROVED',language='gaa',runtime=ct.__version__,sentencepiece=sp.__version__,compute='CPU INT8 beam6',models={'en-gaa':a,'gaa-en':b},cases=cases,native_review_count=0,native_reverse_cases=0,release=False,created_at=datetime.now(timezone.utc).isoformat())
(P/'evidence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))
