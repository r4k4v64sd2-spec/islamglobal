from pathlib import Path
import hashlib,base64,re,json
p=Path(__file__).resolve().parent
get=lambda n:(p/n).read_text()
core=get('core.mjs').replace('export function engine','function engine',1)
data=json.dumps(json.loads(get('data.json')),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
app=get('app.mjs').replace("import {engine} from './core.mjs';\n",'')
app=app.replace("const data=await fetch('./data.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Dil listesi yüklenemedi');return r.json();});","const data="+data+";")
js=core+'\n'+app
css=get('style.css')
assert '</script' not in js.lower()
assert 'fetch(' not in js
hashsrc=lambda s:"'sha256-"+base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()+"'"
s=get('index.html')
s=re.sub(r'content="default-src [^"]+"',lambda m:'content="default-src \'none\'; script-src '+hashsrc(js)+'; style-src '+hashsrc(css)+'; connect-src \'none\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'"',s,count=1)
s=s.replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>').replace('<script type="module" src="app.mjs"></script>','<script>'+js+'</script>')
(p/'offline.html').write_text(s)
print('Offline page generated',len(s.encode()),'bytes; connect-src none; no fetch')
