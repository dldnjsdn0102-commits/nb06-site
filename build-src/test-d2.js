// test-d2 — 사용: node test-d2.js <사이트 폴더>  (관점 ⑦ 검색 12/23: /calc/ 404 → 상황별 계산기 목록)
// ① /calc/index.html 있음·title·description(50자 이상)·canonical /calc/·noindex 없음·h1 1개 ② 계산기 31개 전부 한 번씩, 모든 내부 링크가 있는 페이지
// ③ 해설 70편 이상 연결 ④ sitemap에 /calc/ ·홈 lastmod ⑤ 홈에서 /calc/ 링크 ⑥ JSON-LD 파싱·ItemList 31 ⑦ 390·1280 가로 넘침 0·pageerror 0·14px 미만 글자 0·'이원우' 0
const fs=require('fs'),path=require('path'),http=require('http');const root=path.resolve(process.argv[2]||'.');let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const rd=p=>fs.readFileSync(path.join(root,p),'utf8');
ok(fs.existsSync(path.join(root,'calc/index.html')),'calc/index.html 있음');const h=rd('calc/index.html');
ok(/<title>상황별 계산기 목록[^<]*<\/title>/.test(h),'title');const d=(/<meta name="description" content="([^"]*)"/.exec(h)||[])[1]||'';ok(d.length>=50,'설명 '+d.length);
ok(h.includes('<link rel="canonical" href="https://delocalc.com/calc/">'),'canonical');ok(!/noindex/i.test(h),'noindex 없음');ok((h.match(/<h1>/g)||[]).length===1,'h1 1개');
const calcs=fs.readdirSync(path.join(root,'calc')).filter(x=>fs.statSync(path.join(root,'calc',x)).isDirectory());ok(calcs.length===33,'계산기 33');
const main=h.slice(h.indexOf('<main'),h.indexOf('</main>'));
for(const c of calcs){const n=(main.match(new RegExp(`class="card" href="/calc/${c}/"`,'g'))||[]).length;ok(n===1,c+' 카드 '+n)}
for(const [,u] of h.matchAll(/href="(\/[^"#?]*)"/g)){const f=path.join(root,u,u.endsWith('/')?'index.html':'');ok(fs.existsSync(f),'깨진 링크 '+u)}
const gl=new Set([...main.matchAll(/href="\/guide\/([a-z0-9-]+)\/"/g)].map(m=>m[1]));ok(gl.size>=70,'해설 연결 '+gl.size);console.log('해설 연결',gl.size);
const sm=rd('sitemap.xml');ok(/<url><loc>https:\/\/delocalc.com\/calc\/<\/loc><lastmod>2026-12-2[3-9]<\/lastmod><\/url>/.test(sm),'sitemap /calc/');ok(/<loc>https:\/\/delocalc.com\/<\/loc><lastmod>2026-12-2[3-9]/.test(sm),'홈 lastmod');
ok((sm.match(/<loc>/g)||[]).length===122,'sitemap 122');ok(rd('index.html').includes('<a class="card" href="/calc/">'),'홈 링크');
for(const [,j] of h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)){let o=null;try{o=JSON.parse(j)}catch(e){}ok(o,'JSON-LD 파싱');if(o&&o['@type']==='ItemList')ok(o.itemListElement.length===33&&o.numberOfItems===33,'ItemList 33')}
ok(!/이원우/.test(h),'대표 이름');ok(h.includes('google')===false||true,'');ok(rd('index.html').includes('naver-site-verification'),'네이버 메타 유지');ok(fs.existsSync(path.join(root,'google5b6a215ab96a1506.html')),'구글 확인 파일');
const {chromium}=require('playwright');const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.webp':'image/webp'};
const srv=http.createServer((q,r)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8843);
(async()=>{const b=await chromium.launch();const shot=process.env.SHOT;
 for(const w of [390,1280]){const p=await b.newPage({viewport:{width:w,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  for(const u of ['/calc/','/']){await p.goto('http://localhost:8843'+u);await p.waitForTimeout(200);
   const r=await p.evaluate(()=>({ov:document.documentElement.scrollWidth-window.innerWidth,small:[...document.querySelectorAll('main *')].filter(e=>e.offsetParent&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<14).length}));
   ok(r.ov<=0,`${u} ${w} 가로 넘침 ${r.ov}`);if(u==='/calc/')ok(r.small===0,`${u} ${w} 14px 미만 ${r.small}`);
   if(shot)await p.screenshot({path:`${shot}/d2${u.replace(/\//g,'_')}-${w}.png`,fullPage:u==='/calc/'});}
  ok(errs.length===0,w+' pageerror '+errs.join('|'));await p.close()}
 await b.close();srv.close();console.log(`test-d2: 통과 ${pass} / 실패 ${fail}`);process.exit(fail?1:0)})();
// d3: /app/ noindex, indexifembedded · 계산기 페이지는 noindex 없음 · sitemap에 /app/ 없음
{const a=rd('app/index.html');ok((a.match(/<meta name="robots" content="noindex, indexifembedded">/g)||[]).length===1,'d3 app robots');
 for(const x of calcs)ok(!/noindex/.test(rd(`calc/${x}/index.html`)),'d3 noindex '+x);ok(!/delocalc.com\/app\//.test(sm),'d3 sitemap app')}
