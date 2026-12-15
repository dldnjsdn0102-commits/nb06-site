// node test-ap.js <site> : /apps/ 390·360·1280 검사
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const root=process.argv[2];const port=8817;
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.webp':'image/webp','.svg':'image/svg+xml','.js':'text/javascript','.xml':'application/xml'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u.endsWith('/'))u+='index.html';const f=path.join(root,u);if(!fs.existsSync(f)){r.writeHead(404);return r.end('nf')}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(port);
(async()=>{const b=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
for(const [w,h] of [[390,844],[360,780],[1280,900]]){const pg=await b.newPage({viewport:{width:w,height:h}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.route('**/*',r=>{const u=r.request().url();u.startsWith('http://localhost:'+port)?r.continue():r.abort()});
 await pg.goto(`http://localhost:${port}/apps/`,{waitUntil:'load'});await pg.waitForTimeout(300);
 const m=await pg.evaluate(()=>{const de=document.documentElement;const small=[],tiny=[];
  for(const el of document.querySelectorAll('body *')){const cs=getComputedStyle(el);if(cs.display==='none'||cs.visibility==='hidden')continue;
   const own=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(own&&parseFloat(cs.fontSize)<16)small.push(el.tagName+':'+el.textContent.trim().slice(0,20)+':'+cs.fontSize)}
  for(const a of document.querySelectorAll('a,button')){const r=a.getBoundingClientRect();if(r.width&&r.height<44)tiny.push(a.textContent.trim().slice(0,20)+':'+r.height)}
  const imgs=[...document.images].map(i=>[i.src,i.complete&&i.naturalWidth>0]);
  return {ov:de.scrollWidth-de.clientWidth,small,tiny,imgs,mark:document.querySelectorAll('.mark').length,svg:document.querySelectorAll('main svg').length,cards:document.querySelectorAll('.gm').length}});
 for(const i of await pg.$$('img'))await i.scrollIntoViewIfNeeded();await pg.waitForTimeout(300);
 const imgOk=await pg.evaluate(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));
 ok(m.ov<=0,`${w} overflow ${m.ov}`);ok(m.small.length===0,`${w} small ${m.small}`);ok(m.tiny.length===0,`${w} tiny ${m.tiny}`);ok(imgOk,`${w} img`);ok(m.mark===0,'mark');ok(m.svg===0,'svg in main');ok(m.cards===4,'cards');ok(errs.length===0,`${w} pageerror ${errs}`);
 const txt=await pg.textContent('main');ok(!/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(txt),'emoji');
 await pg.screenshot({path:`/home/claude/nb/ap-${w}.png`,fullPage:true});await pg.close()}
const html=fs.readFileSync(path.join(root,'apps/index.html'),'utf8');ok(html.includes('ap1-apps'),'marker');ok(!/pagead2|adsbygoogle/.test(html),'no ads tag');
ok(fs.readFileSync(path.join(root,'sitemap.xml'),'utf8').includes('<loc>https://delocalc.com/apps/</loc>'),'sitemap');
ok(fs.existsSync(path.join(root,'app-ads.txt'))&&fs.existsSync(path.join(root,'apps/pocha/privacy/index.html')),'others kept');
console.log(`test-ap ${pass}/${pass+fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
