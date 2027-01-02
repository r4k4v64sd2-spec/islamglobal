'use strict';
const CACHE='ig-holding-app-56ce39f27ae436ec';
const ASSETS=['/app/','/app/index.html','/app/holding.css','/app/install.js','/app/manifest.webmanifest','/app/icon-192.png','/app/icon-512.png','/app/compact.html','/app/tv.html','/app/device-view.css','/app/device-nav.js'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS))));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('ig-holding-app-')&&k!==CACHE).map(k=>caches.delete(k))))));
const fallback=path=>caches.open(CACHE).then(cache=>cache.match(path)).then(response=>response||Response.error());
self.addEventListener('fetch',event=>{const req=event.request,u=new URL(req.url);if(req.method!=='GET'||u.origin!==self.location.origin||!u.pathname.startsWith('/app/'))return;if(req.mode==='navigate'){const canonical={'/app/':'/app/','/app/index.html':'/app/','/app/compact':'/app/compact.html','/app/compact.html':'/app/compact.html','/app/tv':'/app/tv.html','/app/tv.html':'/app/tv.html'}[u.pathname];if(canonical){event.respondWith(fetch(req).catch(()=>fallback(canonical)));return}}if(ASSETS.includes(u.pathname)){event.respondWith(fetch(req).catch(()=>fallback(u.pathname)));}});
