/* Local-only reading/listening journal. It never obtains, renders or enables book media. */
(function(root){
  "use strict";
  const KEY="islamglobal-book-journal-v1", LIMIT=250, FORMAT="islamglobal-book-journal-v1";
  function fail(){throw new Error("Invalid book journal record");}
  function str(x,max,allowEmpty=false){
    if(typeof x!=="string"||x.length>max||/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/.test(x))fail();
    const t=x.normalize("NFC").trim();if(!allowEmpty&&!t)fail();if(t.length>max)fail();return t;
  }
  function source(x){
    const s=str(x,1024);let u;try{u=new URL(s)}catch{fail()}
    if(u.protocol!=="https:"||u.username||u.password||u.hash)fail();
    return s;
  }
  function identity(input){
    if(!input||typeof input!=="object")fail();
    const lang=str(input.language,128);if(!/^[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*$/.test(lang))fail();
    let language;try{[language]=Intl.getCanonicalLocales(lang)}catch{fail()}
    if(!language||language==="und")fail();
    if(!["ebook","audio"].includes(input.mode))fail();
    return {source:source(input.source),edition:str(input.edition,200),version:str(input.version,120),language,mode:input.mode};
  }
  function id(x){const a=identity(x);return JSON.stringify([a.source,a.edition,a.version,a.language,a.mode]);}
  function bookmark(x){
    if(!x||Object.keys(x).sort().join(",")!=="label,position")fail();
    return {position:str(x.position,200),label:str(x.label,120,true)};
  }
  function record(x){
    if(!x||typeof x!=="object"||Object.keys(x).sort().join(",")!=="bookmarks,edition,language,mode,note,percent,position,source,version")fail();
    if(x.percent!==null&&(!Number.isInteger(x.percent)||x.percent<0||x.percent>100))fail();
    if(!Array.isArray(x.bookmarks)||x.bookmarks.length>100)fail();
    const marks=x.bookmarks.map(bookmark);if(new Set(marks.map(m=>JSON.stringify(m))).size!==marks.length)fail();
    return {...identity(x),position:str(x.position,200,true),percent:x.percent,note:str(x.note,4000,true),bookmarks:marks};
  }
  function parse(raw){
    if(raw===null)return [];
    if(typeof raw!=="string"||raw.length>2000000)fail();let rows=JSON.parse(raw);
    if(!Array.isArray(rows)||rows.length>LIMIT)fail();
    rows=rows.map(record);if(new Set(rows.map(id)).size!==rows.length)fail();return rows;
  }
  function read(storage){return parse(storage.getItem(KEY));}
  function write(storage,rows){
    const data=JSON.stringify(rows);parse(data);if(rows.length)storage.setItem(KEY,data);else storage.removeItem(KEY);
    if(JSON.stringify(read(storage))!==data)throw Error("Storage verification failed");
    return rows;
  }
  function put(storage,row){
    const r=record(row),rows=read(storage),i=rows.findIndex(x=>id(x)===id(r));
    if(i===-1)rows.push(r);else rows[i]=r;return write(storage,rows);
  }
  function remove(storage,key){return write(storage,read(storage).filter(r=>id(r)!==key));}
  function blank(x){return {...identity(x),position:"",percent:null,note:"",bookmarks:[]};}
  function snapshot(storage){return {format:FORMAT,records:read(storage)};}
  const api={KEY,FORMAT,identity,id,record,parse,read,write,put,remove,blank,snapshot};
  if(typeof module==="object"&&module.exports){module.exports=api;return;}
  root.IGReaderJournal=Object.freeze(api);
  const doc=root.document,$=x=>doc.getElementById(x),panel=$("reader-journal");
  if(!panel)return;
  const catalog=$("library-catalog"),f=$("journal-form"),saved=$("journal-saved"),src=$("journal-source"),ed=$("journal-edition"),ver=$("journal-version"),lang=$("journal-language"),mode=$("journal-mode"),pos=$("journal-position"),pct=$("journal-percent"),note=$("journal-note"),marks=$("journal-bookmarks"),label=$("journal-bookmark-label"),status=$("journal-status");
  const links=new Map();
  for(const a of catalog.querySelectorAll("li > a[href]")){
    try{const url=source(a.getAttribute("href"));if(!links.has(url))links.set(url,a.textContent.trim());}catch{}
  }
  const makeOption=(value,text)=>{const o=doc.createElement("option");o.value=value;o.textContent=text;return o;};
  for(const [url,title] of links)src.append(makeOption(url,title));
  function say(t){status.textContent=t;}
  function current(){const a=identity({source:src.value,edition:ed.value,version:ver.value,language:lang.value,mode:mode.value});if(!links.has(a.source))fail();return a;}
  function renderList(rows){
    const selected=saved.value;saved.replaceChildren(makeOption("","Kayıt seçin"));
    for(const r of rows)saved.append(makeOption(id(r),(links.get(r.source)||"Eski kaynak kaydı")+" · "+r.edition+" · "+r.version+" · "+r.language+" · "+(r.mode==="audio"?"Ses":"E-kitap")));
    saved.value=selected;
  }
  function renderMarks(r){
    marks.replaceChildren();for(const [i,m] of r.bookmarks.entries()){
      const li=doc.createElement("li"),s=doc.createElement("span"),b=doc.createElement("button");s.dir="auto";s.textContent=m.position+(m.label?" — "+m.label:"");b.type="button";b.textContent="Sil";b.setAttribute("aria-label","Yer imini sil: "+m.position);
      b.addEventListener("click",()=>{try{const key=id(current());const fresh=read(root.localStorage).find(x=>id(x)===key);if(!fresh)return say("Kayıt artık yok.");const at=fresh.bookmarks.findIndex(x=>JSON.stringify(x)===JSON.stringify(m));if(at===-1)return say("Yer imi artık yok.");fresh.bookmarks.splice(at,1);put(root.localStorage,fresh);renderMarks(fresh);say("Yer imi silindi.");}catch{say("Yer imi silinemedi; kayıt değiştirilmedi.");}});
      li.append(s," ",b);marks.append(li);
    }
  }
  function select(r){
    if(!links.has(r.source)){say("Bu kaynak artık katalogda yok. Notlarınızı dışa aktarabilir veya seçili kaydı silebilirsiniz; eski kaydı düzenlemek için kaynak doğrulaması gerekir.");return;}
    src.value=r.source;ed.value=r.edition;ver.value=r.version;lang.value=r.language;mode.value=r.mode;pos.value=r.position;pct.value=r.percent===null?"":String(r.percent);note.value=r.note;renderMarks(r);
  }
  function find(){const a=current();return read(root.localStorage).find(r=>id(r)===id(a))||blank(a);}
  function fields(r){return {...r,position:pos.value,percent:pct.value===""?null:Number(pct.value),note:note.value};}
  function save(action){try{const ident=current(),prior=read(root.localStorage).find(x=>id(x)===id(ident));if(prior&&saved.value!==id(prior))return say("Bu baskıda kayıt var. Önce mevcut kaydı açın; üzerine yazılmadı.");const r=fields(prior||blank(ident));if(action==="bookmark"){const mark=bookmark({position:pos.value,label:label.value});if(r.bookmarks.some(m=>JSON.stringify(m)===JSON.stringify(mark)))return say("Bu yer imi zaten mevcut.");r.bookmarks.push(mark);}const rows=put(root.localStorage,r);renderList(rows);saved.value=id(r);renderMarks(r);say("Bu cihazda kaydedildi. Yayın veya kaynak onayı değildir.");}catch{say("Kayıt kaydedilemedi. Kaynak, baskı, sürüm, dil ve konumu kontrol edin; mevcut kayıt korunur.");}}
  f.addEventListener("submit",e=>{e.preventDefault();save("progress")});
  $("journal-add-mark").addEventListener("click",()=>{if(f.reportValidity())save("bookmark")});
  $("journal-load").addEventListener("click",()=>{try{const r=find();select(r);saved.value=read(root.localStorage).some(x=>id(x)===id(r))?id(r):"";say("Bu baskı ve biçim için kayıt açıldı.");}catch{say("Kayıt açılamadı.");}});
  saved.addEventListener("change",()=>{try{const r=read(root.localStorage).find(x=>id(x)===saved.value);if(r)select(r);}catch{say("Kayıt okunamadı.");}});
  for(const field of [src,ed,ver,lang,mode])field.addEventListener("change",()=>{pos.value="";pct.value="";note.value="";label.value="";marks.replaceChildren();saved.value="";say("Kimlik değişti. Bu baskının kayıtlarını açın veya yeni kayıt oluşturun.");});
  $("journal-delete").addEventListener("click",()=>{if(!saved.value)return say("Önce bir kayıt seçin.");if(!root.confirm("Seçili baskının ilerlemesi, notları ve yer imleri silinsin mi?"))return;try{renderList(remove(root.localStorage,saved.value));saved.value="";pos.value="";pct.value="";note.value="";marks.replaceChildren();say("Seçili kayıt silindi.");}catch{say("Kayıt silinemedi.");}});
  $("journal-export").addEventListener("click",()=>{let url,a;try{url=URL.createObjectURL(new Blob([JSON.stringify(snapshot(root.localStorage),null,2)+"\n"],{type:"application/json"}));a=doc.createElement("a");a.href=url;a.download="islamglobal-kitap-defteri.json";doc.body.append(a);a.click();say("Yerel dışa aktarma istendi. Dosyanız kişisel notlar içerir.");}catch{say("Dışa aktarma başarısız; kayıtlar değiştirilmedi.");}finally{if(a)a.remove();if(url)root.setTimeout(()=>URL.revokeObjectURL(url),1000);}});
  $("journal-clear").addEventListener("click",()=>{if(!root.confirm("Bu tarayıcıdaki bütün kitap defteri kayıtları silinsin mi?"))return;try{root.localStorage.removeItem(KEY);if(root.localStorage.getItem(KEY)!==null)throw Error();renderList([]);saved.value="";pos.value="";pct.value="";note.value="";label.value="";marks.replaceChildren();say("Kitap defteri silindi.");}catch{say("Kitap defteri silinemedi.");}});
  function refresh(){try{renderList(read(root.localStorage));say("Kayıtlar yalnız bu tarayıcıda saklanır.");}catch{say("Kayıtlar okunamadı. Açık silme veya mevcut dosyayı koruma seçeneğini kullanın.");}}
  root.addEventListener("storage",e=>{if(e.key===KEY||e.key===null){refresh();saved.value="";pos.value="";pct.value="";note.value="";marks.replaceChildren();}});
  root.addEventListener("pageshow",e=>{if(e.persisted){refresh();saved.value="";pos.value="";pct.value="";note.value="";marks.replaceChildren();}});
  refresh();panel.hidden=false;
})(typeof globalThis==="object"?globalThis:this);
