const shell='axiom-shell-v1'
self.addEventListener('install',e=>e.waitUntil(caches.open(shell).then(c=>c.addAll(['/offline.html','/brand/mark.svg']))))
self.addEventListener('fetch',e=>{if(e.request.mode==='navigate')e.respondWith(fetch(e.request).catch(()=>caches.match('/offline.html')))})
