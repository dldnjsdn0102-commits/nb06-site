/* DELO 방문 수 집계 — 쿠키 없음, IP 저장 안 함. 페이지 조회 수만 셉니다. */
(function(){try{var L=location,q=new URLSearchParams(L.search);
var c=function(v){return String(v||'').toLowerCase().replace(/[^a-z0-9_-]/g,'').slice(0,40)};
var u='https://delo-reading.deloshopdelo.workers.dev/v?h='+encodeURIComponent(L.hostname)+'&p='+encodeURIComponent(L.pathname)+'&r='+encodeURIComponent(document.referrer||'')+'&u='+encodeURIComponent(c(q.get('ref')||q.get('utm_source')));
if(navigator.sendBeacon)navigator.sendBeacon(u);else{var i=new Image();i.src=u}}catch(e){}})();
