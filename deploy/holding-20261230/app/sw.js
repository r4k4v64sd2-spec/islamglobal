'use strict';
const CACHE='ig-holding-app-2488e864a57df939';
const ASSETS=['/app/','/app/index.html','/app/holding.css','/app/install.js','/app/manifest.webmanifest','/app/icon-192.png','/app/icon-512.png'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS))));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('ig-holding-app-')&&k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',event=>{const req=event.request,u=new URL(req.url);if(req.method!=='GET'||u.origin!==self.location.origin||!u.pathname.startsWith('/app/'))return;if(req.mode==='navigate'&&(u.pathname==='/app/'||u.pathname==='/app/index.html')){event.respondWith(fetch(req).catch(()=>caches.match('/app/')));return}if(ASSETS.includes(u.pathname)){event.respondWith(fetch(req).catch(()=>caches.match(u.pathname)));}});
