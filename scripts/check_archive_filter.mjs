import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const code=fs.readFileSync(new URL('../site/quran-download.js',import.meta.url),'utf8');
const html=fs.readFileSync(new URL('../site/tarihi-eserler.html',import.meta.url),'utf8');
const base=JSON.parse(fs.readFileSync(new URL('../portfolio/islamglobal-offline-library-audit.json',import.meta.url),'utf8'));
const historical=JSON.parse(fs.readFileSync(new URL('../portfolio/islamglobal-historical-manuscripts.json',import.meta.url),'utf8'));
const archiveCount=base.catalogue.length+historical.records.length, externalCount=5+historical.records.length;
assert.equal((html.match(/data-ready="false" data-archive-state="(?:bibliographic|external_archive)"/g)||[]).length,archiveCount);
assert.equal((html.match(/data-archive-state="external_archive"/g)||[]).length,externalCount);
assert.ok(!html.includes('data-ready="true"'));
const fake=(value='')=>({value,hidden:false,dataset:{},textContent:'',listeners:{},addEventListener(k,fn){this.listeners[k]=fn},focus(){this.focused=true}});
function scenario(data,expect){
 const input=fake(), status=fake('all'), count=fake(), empty=fake(), reset=fake();
 const rows=data.map(dataset=>({...fake(),dataset}));
 count.dataset.unit='kayıt';
 const ids={'qdc-search':input,'qdc-status':status,'qdc-count':count,'qdc-empty':empty,'qdc-reset':reset};
 vm.runInNewContext(code,{document:{getElementById:s=>ids[s],querySelectorAll:()=>rows}});
 for(const [value,q,n] of expect){status.value=value;input.value=q;status.listeners.change();assert.equal(rows.filter(x=>!x.hidden).length,n);assert.equal(empty.hidden,n!==0);assert.equal(count.textContent,n+' / '+rows.length+' kayıt');}
 reset.listeners.click();assert.equal(status.value,'all');assert.equal(input.value,'');assert.ok(input.focused);assert.equal(rows.filter(x=>!x.hidden).length,rows.length);
}
scenario([{ready:'false',archiveState:'bibliographic',search:'Tefsir'},{ready:'false',archiveState:'external_archive',search:'Beyzâvî'}],[['all','',2],['external_archive','',1],['bibliographic','',1],['local_approved','',0],['review_approved','',0],['all','beyzavi',1],['bibliographic','beyzavi',0]]);
scenario([{ready:'true',search:'Türkçe'},{ready:'false',search:'Bilinmiyor'}],[['true','',1],['false','',1],['all','turkce',1],['all','',2]]);
console.log(archiveCount+' archive state markers, 11 filter/search cases and two resets; Quran boolean filters preserved.');
