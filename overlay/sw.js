const C='b2c-202612250156';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll([new Request('./',{cache:'reload'}),'manifest.webmanifest','icons/icon-192.png'])));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname.includes('/cal/'))return;
 const go=e.request.mode==='navigate'?fetch(u.href,{cache:'no-cache',credentials:'same-origin',redirect:'manual'}):fetch(e.request);
 e.respondWith(go.then(r=>{if(r.ok){const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp))}return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match(new URL('./',location).href))))});
