import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium,webkit} from 'playwright';
const html=fs.readFileSync('review/globalwep-task-console.html','utf8');
const marker='<script type="application/json" id="queue-data">';
assert.equal(html.split(marker).length,2);
const q=JSON.parse(html.split(marker)[1].split('</script>')[0]);
// Parse actual downloaded RFC 4180 CSV, including quoted commas/newlines and the UTF-8 BOM.
function parseDownload(text){
 assert.equal(text.charCodeAt(0),0xfeff);
 const rows=[];let row=[],cell='',quoted=false;
 for(let i=1;i<text.length;i++){const c=text[i];
  if(c==='"'){if(quoted&&text[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}
  else if(c===','&&!quoted){row.push(cell);cell='';}
  else if(c==='\r'&&!quoted&&text[i+1]==='\n'){row.push(cell);rows.push(row);cell='';row=[];i++;}
  else cell+=c;
 }
 assert.ok(!quoted&&row.length===0&&cell==='');
 return rows;
}
async function readCSV(page){
 const pending=page.waitForEvent('download');
 await page.locator('#export-csv').click();
 const file=await pending;
 assert.equal(file.suggestedFilename(),'globalwep-filtered-review-tasks.csv');
 return parseDownload(fs.readFileSync(await file.path(),'utf8'));
}
for(const engine of [chromium,webkit]){const b=await engine.launch({headless:true});try{const p=await b.newPage({viewport:{width:390,height:844}});const errors=[];p.on('pageerror',e=>errors.push(e.message));await p.route('http://127.0.0.1:8000/__review-console',r=>r.fulfill({status:200,contentType:'text/html',body:html}));await p.goto('http://127.0.0.1:8000/__review-console');const full=await readCSV(p);assert.equal(full[0][1],'task_id');assert.equal(full.length,258);const ids=new Set(full.slice(1).map(row=>row[1]));assert.equal(ids.size,257);await p.locator('#query').fill('GW-001');const filtered=await readCSV(p);assert.equal(filtered.length,2);assert.equal(filtered[1][1],'GW-001');await p.locator('#query').fill('nonexistent-record-zz999');assert.equal((await readCSV(p)).length,1);await p.locator('#query').fill('');await p.locator('#decision-task').selectOption('GW-004');await p.locator('#decision-add').click();await p.locator('#decision-lock').click();assert.ok(await p.locator('#decision-add').isDisabled());assert.ok(await p.locator('#decision-mode').isDisabled());await p.locator('#decision-unlock').click();assert.ok(await p.locator('#decision-add').isEnabled());await p.locator('#dependency-task').selectOption('GW-050');assert.match(await p.locator('#dependency-view').innerText(),/GW-001.*GW-031/);await p.route('https://raw.githubusercontent.com/r4k4v64sd2-spec/islamglobal/main/portfolio/work-queue.json',r=>r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify(q)}));await p.locator('#main-refresh').click();await p.waitForFunction(()=>document.getElementById('main-result').textContent.startsWith('Ana dal okundu:'));assert.match(await p.locator('#main-result').innerText(),/durum farkı: 0/);assert.match(await p.locator('#decision-orders').innerText(),/GW-004/);assert.deepEqual(errors,[]);}finally{await b.close()}}console.log('Task console Chromium/WebKit local decision, dependency, actual CSV downloads and mocked public queue refresh passed');
