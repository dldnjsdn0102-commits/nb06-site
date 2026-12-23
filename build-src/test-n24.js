// test-n24 — 사용: node test-n24.js <사이트 폴더>  (관점 ⑥ '같이 쓰는 계산기': 계산기마다 3~5장·자기 자신 없음·모두 있는 쪽·
// 다른 계산기 쪽에서 2번 이상 걸림(고아 0)·카드 글=홈 카드 글, 390·1280에서 카드 44px 이상·가로 넘침 0·누르면 그 계산기 열림, pageerror 0)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const calcs=fs.readdirSync(path.join(root,'calc')).filter(d=>fs.existsSync(path.join(root,'calc',d,'index.html')));
const home=fs.readFileSync(path.join(root,'index.html'),'utf8');const CARD={};for(const m of home.matchAll(/href="\/calc\/([a-z0-9-]+)\/"><b>([^<]*)<\/b><span>([^<]*)<\/span>/g))CARD[m[1]]=m[2]+'|'+m[3];
const inb={};calcs.forEach(c=>inb[c]=0);
for(const c of calcs){const h=fs.readFileSync(path.join(root,'calc',c,'index.html'),'utf8');const i=h.indexOf('<h2>같이 쓰는 계산기</h2><div class="grid">');ok(i>=0,c+' 섹션 없음');if(i<0)continue;
 const sec=h.slice(i,h.indexOf('</div>',i));const cards=[...sec.matchAll(/href="\/calc\/([a-z0-9-]+)\/"><b>([^<]*)<\/b><span>([^<]*)<\/span>/g)];
 ok(cards.length>=3&&cards.length<=5,c+' 카드 수 '+cards.length);const seen=new Set();
 for(const m of cards){ok(m[1]!==c,c+' 자기 자신');ok(!seen.has(m[1]),c+' 중복 '+m[1]);seen.add(m[1]);ok(calcs.includes(m[1]),c+' 없는 쪽 '+m[1]);
  if(sec.includes('<!--n24-->'))ok(CARD[m[1]]===m[2]+'|'+m[3],c+' 카드 글 다름 '+m[1]);if(inb[m[1]]!==undefined)inb[m[1]]++}}
for(const c of calcs)ok(inb[c]>=2,c+' 다른 계산기에서 걸린 수 '+inb[c]);
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end('nf')}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const port=srv.address().port;const b=await chromium.launch();
 for(const W of [390,1280]){const ctx=await b.newContext({viewport:{width:W,height:900}});
  for(const c of ['margin','volume-weight','card-fee','unit-price','loan-payment','market-compare']){const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
   await pg.goto(`http://localhost:${port}/calc/${c}/`,{waitUntil:'load'});await pg.waitForTimeout(400);
   const r=await pg.evaluate(()=>{const h=[...document.querySelectorAll('h2')].find(x=>x.textContent==='같이 쓰는 계산기');const g=h.nextElementSibling;const cw=document.documentElement.clientWidth;
    return {hs:[...g.querySelectorAll('a.card')].map(a=>{const b=a.getBoundingClientRect();return [Math.round(b.height),Math.round(b.right)]}),cw,sw:document.documentElement.scrollWidth,fs:Math.min(...[...g.querySelectorAll('a.card b,a.card span')].map(e=>parseFloat(getComputedStyle(e).fontSize)))}});
   r.hs.forEach(([hh,rr],k)=>{ok(hh>=44,`${W} ${c} 카드${k} 높이 ${hh}`);ok(rr<=r.cw+1,`${W} ${c} 카드${k} 넘침`)});ok(r.sw<=r.cw+1,`${W} ${c} 가로 넘침`);ok(r.fs>=14,`${W} ${c} 글자 ${r.fs}`);
   if(W===390&&c==='volume-weight'){await pg.evaluate(()=>[...document.querySelectorAll('h2')].find(x=>x.textContent==='같이 쓰는 계산기').scrollIntoView());await pg.screenshot({path:path.join(require('os').tmpdir(),'n24-390.png')})}
   if(W===1280&&c==='card-fee'){await pg.evaluate(()=>[...document.querySelectorAll('h2')].find(x=>x.textContent==='같이 쓰는 계산기').scrollIntoView());await pg.screenshot({path:path.join(require('os').tmpdir(),'n24-1280.png')})}
   const href=await pg.evaluate(()=>{const h=[...document.querySelectorAll('h2')].find(x=>x.textContent==='같이 쓰는 계산기');return h.nextElementSibling.querySelector('a.card').getAttribute('href')});
   await Promise.all([pg.waitForURL(u=>new URL(u).pathname===href,{timeout:8000}).catch(()=>{}),pg.evaluate(()=>{const h=[...document.querySelectorAll('h2')].find(x=>x.textContent==='같이 쓰는 계산기');h.nextElementSibling.querySelector('a.card').click()})]);
   ok(new URL(pg.url()).pathname===href,`${W} ${c} 눌러서 ${href} 안 열림`);ok(errs.length===0,`${W} ${c} pageerror ${errs[0]}`);await pg.close()}
  await ctx.close()}
 await b.close();srv.close();console.log(`test-n24 ${pass}/${fail}`);process.exit(fail?1:0)});
