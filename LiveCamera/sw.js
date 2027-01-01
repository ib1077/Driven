const name='touge-008',paths=['./','index.html','chizu.html','all.html','eta.html','yonago.html','192.png','512.png','manifest.webmanifest'].map(p=>new URL(p,self.registration.scope).href)
self.oninstall=e=>e.waitUntil(caches.open(name).then(c=>c.addAll(paths)).then(()=>self.skipWaiting()))
self.onactivate=e=>e.waitUntil(self.clients.claim())
self.onfetch=e=>{if(paths.includes(e.request.url))e.respondWith(fetch(e.request).then(async r=>{if(r.ok)await(await caches.open(name)).put(e.request,r.clone());return r}).catch(()=>caches.match(e.request)))}
