var C="beehive-v1";
var SHELL=["./","./index.html","./manifest.json","./icon-192.png","./icon-512.png","./icon-180.png"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(SHELL)}).then(function(){return self.skipWaiting()}))});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!=C}).map(function(k){return caches.delete(k)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener("fetch",function(e){
 var r=e.request;if(r.method!="GET")return;
 var u=new URL(r.url);if(u.origin!=location.origin)return;
 if(r.mode=="navigate"||u.pathname.indexOf("status.json")>=0){
  e.respondWith(fetch(r).then(function(resp){var cp=resp.clone();caches.open(C).then(function(c){c.put(r,cp)});return resp}).catch(function(){return caches.match(r).then(function(m){return m||caches.match("./index.html")})}));
  return}
 e.respondWith(caches.match(r).then(function(m){var f=fetch(r).then(function(resp){var cp=resp.clone();caches.open(C).then(function(c){c.put(r,cp)});return resp}).catch(function(){return m});return m||f}));
});
