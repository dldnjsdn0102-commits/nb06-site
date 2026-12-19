// test-l1 — 사용: node test-l1.js <사이트 폴더>  (자체 서버로 390x844 검사)
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json','.xml':'application/xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');
 if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8817);
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:390,height:844}});let errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
 const calcs=fs.readdirSync(path.join(root,'calc')).filter(d=>fs.existsSync(path.join(root,'calc',d,'index.html')));
 const g2c={};for(const g of fs.readdirSync(path.join(root,'guide'))){const f=path.join(root,'guide',g,'index.html');if(!fs.existsSync(f))continue;const h=fs.readFileSync(f,'utf8');if(/name="robots"[^>]+noindex/.test(h))continue;for(const m of h.matchAll(/href="(?:https:\/\/delocalc\.com)?\/calc\/([a-z0-9-]+)\/"/g))(g2c[m[1]]??=new Set()).add(g)}
 for(const c of calcs){errs=[];await pg.goto(`http://localhost:8817/calc/${c}/`,{waitUntil:'load'});
  const r=await pg.evaluate(()=>{const sec=[...document.querySelectorAll('h2')].find(h=>h.textContent.trim()==='관련 해설');let links=new Set();
   if(sec){let n=sec.nextElementSibling;while(n&&n.tagName!=='H2'){n.querySelectorAll('a[href^="/guide/"]').forEach(a=>links.add(a.getAttribute('href').split('/')[2]));n=n.nextElementSibling}}
   const ls=[...document.querySelectorAll('.l1-more a')].map(a=>{const b=a.getBoundingClientRect(),s=getComputedStyle(a);return{h:b.height,w:b.right,f:parseFloat(s.fontSize)}});
   return{links:[...links],ls,ov:document.documentElement.scrollWidth>innerWidth+1,blocks:document.querySelectorAll('.l1-more').length,css:document.querySelectorAll('#l1-css').length}});
  for(const g of (g2c[c]||[]))t(r.links.includes(g),`${c} 관련 해설에 ${g} 없음`);
  t(!r.ov,`${c} 가로 넘침`);t(r.blocks<=1&&r.css<=1,`${c} l1 중복`);
  for(const l of r.ls){t(l.h>=44,`${c} 링크 높이 ${l.h}`);t(l.f>=16,`${c} 글씨 ${l.f}`);t(l.w<=390,`${c} 링크 넘침`)}
  t(errs.length===0,`${c} pageerror ${errs}`)}
 await pg.goto('http://localhost:8817/calc/margin/');const el=await pg.$('.l1-h');if(el){await el.scrollIntoViewIfNeeded();await pg.evaluate(()=>scrollBy(0,-80));await pg.screenshot({path:'/home/claude/l1/l1-margin-390.png'})}
 console.log(`test-l1: 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
