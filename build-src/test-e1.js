// test-e1 — 사용: node test-e1.js <사이트 폴더>  (patch-e1: 4대보험 사업장 규모(고용안정 0.25/0.45/0.65/0.85)·산재 칸·사업주 실업급여=근로자 요율
//   손계산: 2026 월 300만 → 근로자 291,520 · 사업주 142,500+107,850+14,170+27,000+7,500 = 299,020(150인 미만), 0.85%면 +18,000 = 317,020, 산재 0.8%면 +24,000
//   예전 4인자 호출(시험·본문 예시)은 결과 그대로, 공유 링크로 규모 복원, 390·360·1280 넘침·버튼 높이, pageerror 0)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8831);
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');
t(app.includes('<!-- e1 -->'),'e1 표시 없음');t(!app.includes('사업주만 내는 추가 요율 (%)'),'옛 칸 이름 남음');t(app.includes('확인 2026-12-23'),'고용안정 출처 확인일');
for(const v of ['0.25','0.45','0.65','0.85'])t(app.includes(`data-v="${v}"`),'규모 버튼 '+v);
const KST=(y,mo,d,h,mi)=>Date.UTC(y,mo-1,d,h-9,mi);
async function at(b,T,w){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.addInitScript(`{const off=${T}-Date.now();const n=Date.now.bind(Date);Date.now=()=>n()+off;}`);await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());return ctx}
async function open(ctx,url,errs){const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto(url,{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof s1link==='function');await pg.waitForTimeout(150);return {pg,fr}}
const st=fr=>fr.evaluate(()=>({out:document.getElementById('j_out').textContent,cap:document.getElementById('j_cap').textContent,rows:document.getElementById('j_rows').innerText.replace(/\s+/g,' '),js:document.querySelector('#j_s [aria-pressed="true"]').dataset.v}));
(async()=>{const b=await chromium.launch();const errs=[];
 let ctx=await at(b,KST(2026,12,23,13,0),390);let {pg,fr}=await open(ctx,'http://localhost:8831/calc/four-insurance/',errs);
 // 계산식 직접
 const c=await fr.evaluate(()=>{const a=Calc.ins(3000000,'2026',0.9,0,0.25),o=Calc.ins(3000000,'2026',0.9,1.05),n=Calc.ins(3000000,'2026',0.9,0),z=Calc.ins(0,'2026',0.9,0.8,0.85),e=Calc.ins(3000000,'2026',1.0,0,0.25);return {a,o,n,z,e}});
 t(c.a.emp===291520&&c.a.sb===7500&&c.a.er===299020&&c.a.cost===3299020,'손계산 300만 '+JSON.stringify(c.a));
 t(c.o.er===142500+107850+14170+27000+31500&&c.o.sb===0,'예전 4인자 호출(1.05) 그대로 '+JSON.stringify(c.o));
 t(c.n.er===291520,'4인자 extra 0 → 사업주 = 근로자 같은 금액 '+c.n.er);
 t(c.z.er===0&&c.z.emp===0,'월급 0원 → 0 '+JSON.stringify(c.z));
 t(c.e.erEi===30000&&c.e.ei===30000,'실업급여 1.0%면 사업주 몫도 30,000 '+JSON.stringify(c.e));
 // 화면 기본값
 let s=await st(fr);t(s.js==='0.25','기본 규모 '+s.js);t(s.out==='291,520원','근로자 '+s.out);t(/사업주 부담 299,020원/.test(s.cap),'cap '+s.cap);
 t(/사업주 실업급여 27,000원/.test(s.rows)&&/사업주 고용안정 \(0\.25%\) 7,500원/.test(s.rows)&&!/산재/.test(s.rows),'줄 '+s.rows);
 await fr.click('#j_s [data-v="0.85"]');await fr.fill('#j_x','0.8');await fr.dispatchEvent('#j_x','input');await pg.waitForTimeout(120);
 s=await st(fr);t(/사업주 부담 341,020원/.test(s.cap),'0.85%+산재 0.8% cap '+s.cap);t(/사업주 산재보험 24,000원/.test(s.rows)&&/사업주 고용안정 \(0\.85%\) 25,500원/.test(s.rows),'줄2 '+s.rows);
 const link=await fr.evaluate(()=>s1link());const o2=await open(ctx,link.replace('https://delocalc.com','http://localhost:8831'),errs);const s2=await st(o2.fr);
 t(s2.js==='0.85'&&s2.cap===s.cap,'공유 링크 복원 '+JSON.stringify(s2));
 const xl=await fr.evaluate(()=>{const b=document.querySelector('#ins .copy');return typeof copies!=='undefined'?copies.j:''}).catch(()=>'');
 t(app.includes("고용안정(사업주): =ROUNDDOWN(월보수*'+st.js+'%,-1)"),'엑셀 수식 고용안정 줄');t(!xl||(/고용안정\(사업주\): =ROUNDDOWN\(월보수\*0\.85%,-1\)/.test(xl)),'엑셀 수식 '+xl.slice(-80));
 await ctx.close();
 // 2027 기본(1/1 이후)
 ctx=await at(b,KST(2027,1,2,9,0),390);({pg,fr}=await open(ctx,'http://localhost:8831/calc/four-insurance/',errs));s=await st(fr);
 t(s.out==='299,840원'&&/사업주 부담 307,340원/.test(s.cap),'2027 기본 '+JSON.stringify(s));await ctx.close();
 // 폭별 넘침·버튼
 for(const w of [360,390,1280]){ctx=await at(b,KST(2026,12,23,13,0),w);({pg,fr}=await open(ctx,'http://localhost:8831/app/index.html?t=ins',errs));
  const ro=await fr.evaluate(()=>[...document.querySelectorAll('#j_rows *')].filter(e=>e.children.length===0).some(e=>{const r=e.getBoundingClientRect(),o=document.querySelector('#ins .out').getBoundingClientRect();return r.right>o.right-4}));t(!ro,`${w} 결과 줄 오른쪽 넘침`);
  const m=await fr.evaluate(()=>{const seg=document.getElementById('j_s');const bs=[...seg.children].map(x=>({sw:x.scrollWidth,cw:x.clientWidth,h:x.getBoundingClientRect().height,fs:parseFloat(getComputedStyle(x).fontSize)}));return {bs,over:document.documentElement.scrollWidth>innerWidth,segOver:seg.scrollWidth>seg.clientWidth+1}});
  t(!m.over&&!m.segOver,`${w} 넘침 ${JSON.stringify(m)}`);for(const x of m.bs){t(x.sw<=x.cw+1,`${w} 글자 잘림 ${JSON.stringify(x)}`);t(x.h>=40&&x.h<=70,`${w} 버튼 높이 ${x.h}`);t(x.fs>=14,`${w} 글자 ${x.fs}`)}
  await ctx.close();
  ctx=await at(b,KST(2026,12,23,13,0),w);({pg,fr}=await open(ctx,'http://localhost:8831/calc/four-insurance/',errs));
  await fr.evaluate(()=>document.getElementById('j_s').scrollIntoView({block:'center'}));await pg.waitForTimeout(150);
  await pg.screenshot({path:`/tmp/claude-0/e1-${w}.png`}).catch(()=>{});await ctx.close()}
 t(errs.length===0,'pageerror '+errs.join(';'));
 console.log(`test-e1: 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
