import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs/promises';
import {chromium,webkit} from 'playwright';
const root=new URL('../deploy/holding-20261230/',import.meta.url);
const assets={'/app/compact.html':'text/html; charset=utf-8','/app/tv.html':'text/html; charset=utf-8','/app/device-view.css':'text/css','/app/device-nav.js':'text/javascript','/app/icon-192.png':'image/png'};
const server=http.createServer(async(req,res)=>{const path=new URL(req.url,'http://127.0.0.1').pathname;
 if(!Object.hasOwn(assets,path))return res.writeHead(404).end();
 res.writeHead(200,{'Content-Type':assets[path],'Cache-Control':'no-store'}).end(await fs.readFile(new URL(path.slice(1),root)));
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const base='http://127.0.0.1:'+server.address().port;
try{for(const engine of[chromium,webkit]){const b=await engine.launch();try{
 for(const [view,w,h] of [['compact',160,160],['compact',192,192],['compact',240,240],['compact',390,844],['tv',1280,720],['tv',1920,1080],['tv',3840,2160]]){
  const c=await b.newContext({viewport:{width:w,height:h},serviceWorkers:'block'});
  try{
   const external=[],errors=[];await c.route(/^https?:\/\//,r=>{if(r.request().url().startsWith(base+'/'))return r.continue();external.push(r.request().url());return r.abort()});
   const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'/app/'+view+'.html');
   assert.equal(await p.locator('#tiles a').count(),4);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.equal(await p.locator('.metrics span').first().evaluate(x=>getComputedStyle(x).color),'rgb(66, 97, 82)');
   for(const tile of await p.locator('#tiles a').all())assert.ok(await tile.evaluate(x=>x.getBoundingClientRect().height>=44));
   const first=p.locator('#tiles a').nth(0);await first.focus();await p.keyboard.press(view==='tv'?'ArrowRight':'ArrowDown');
   assert.equal(await p.locator('#tiles a').nth(view==='tv'?1:(w<=260?1:2)).evaluate(x=>x===document.activeElement),true);
   // Focus navigation must not load a destination on its own.
   assert.equal(p.url(),base+'/app/'+view+'.html');assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
   console.log(engine.name(),view,w+'x'+h,'layout, target size, D-pad focus and no automatic external calls passed');
  }finally{await c.close()}
 }
}finally{await b.close()}}}finally{await new Promise(r=>server.close(r))}
