// test-n49 — 사용: node test-n49.js <사이트 폴더>  (patch-n49: 고친 기록 /updates/)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8859);
const rd=p=>fs.readFileSync(path.join(root,p),'utf8');const pg=rd('updates/index.html');
t(/<title>고친 기록 \| 셀러 계산기<\/title>/.test(pg)&&pg.includes('<link rel="canonical" href="https://delocalc.com/updates/">')&&(pg.match(/<h1>/g)||[]).length===1,'머리·h1');
t(pg.includes('ADSENSE: 7주 차')&&pg.includes('/v.js'),'광고 자리 주석·방문 집계');
for(const [,j] of pg.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)){let o=null;try{o=JSON.parse(j)}catch(e){}t(o&&JSON.stringify(o).includes('고친 기록'),'JSON-LD')}
const ent=[...pg.matchAll(/<div class="src"><b>(\d{4}-\d{2}-\d{2}) · <a href="([^"]+)">/g)];t(ent.length===18,'18건 '+ent.length);
for(const [,d,u] of ent)t(fs.existsSync(path.join(root,u,'index.html')),'링크 '+u);
t(ent.map(x=>x[1]).join()===ent.map(x=>x[1]).sort().reverse().join(),'최근 순');t((pg.match(/근거: /g)||[]).length===18,'근거 18');
t(pg.includes('7월 31일까지')&&pg.includes('91일'),'핵심 숫자');
t(rd('about/index.html').includes('<a href="/updates/">고친 기록</a>에 남깁니다')&&!rd('about/index.html').includes('해설에 남깁니다'),'소개 연결');
t(rd('sources/index.html').includes('href="/updates/"'),'출처 연결');t(rd('sitemap.xml').includes('<loc>https://delocalc.com/updates/</loc>'),'sitemap');
(async()=>{const b=await chromium.launch();const errs=[];
 for(const w of [390,1280]){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));
  await p.goto('http://localhost:8859/updates/',{waitUntil:'load'});const ov=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);t(ov<=0,w+' 가로 넘침 '+ov);
  const fs15=await p.evaluate(()=>Math.min(...[...document.querySelectorAll('.src span')].map(e=>parseFloat(getComputedStyle(e).fontSize))));t(fs15>=13,w+' 글자 '+fs15);
  await p.screenshot({path:'/tmp/claude-0/-home-claude/5e310a3a-e49c-596f-b96e-765456a8d5f0/scratchpad/n49-'+w+'.png'});await ctx.close()}
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-n49 ${ok}/${fail}`);process.exit(fail?1:0)})();
