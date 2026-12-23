// test-f1 — 사용: node test-f1.js <사이트 폴더>  (patch-f1, 카드 629: 옛 '사업주 추가 요율' 문구 정리)
//   손계산: 2026 월 300만 사업주 = 291,520(근로자와 같은 몫) + 고용안정 0.25% 7,500 = 299,020 (산재 0.8% 더하면 323,020 = 예시)
//   2027 350만 표 386,550 − 0.8%(28,000) = 358,550 / 2026 400만 0% 388,690 + 10,000 = 398,690
//   본문 문장의 숫자가 실제 계산기 화면과 같은지, 390·1280 넘침, pageerror 0
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8832);
const P=['calc/four-insurance/index.html','guide/employee-total-cost/index.html','guide/four-insurance-calculation/index.html'];
const H=P.map(p=>fs.readFileSync(path.join(root,p),'utf8'));
for(let i=0;i<P.length;i++){t(H[i].includes('<!--f1-->'),'f1 표시 '+P[i]);t(!H[i].includes('추가 요율'),'옛 \'추가 요율\' 남음 '+P[i]);}
t(H[0].includes('사업주 부담이 299,020원으로')&&H[0].includes('350만 원이면 28,000원'),'계산기 본문 두 문장');
t(H[1].includes('0.25%(사업장 150인 미만) + 산재보험 0.8%')&&H[1].includes('href="/calc/four-insurance/"'),'직원 비용 해설 가정');
t(H[2].includes('299,020원')&&H[2].includes('398,690원'),'계산 해설 기본값 문장');
const x1=fs.readFileSync(path.join(root,'build-src/x1_content.py'),'utf8');t(!x1.includes('추가 요율')&&x1.includes('<!--f1-->'),'원본 x1_content.py');
t(fs.existsSync(path.join(root,'google5b6a215ab96a1506.html')),'구글 확인 파일');
(async()=>{const b=await chromium.launch();const errs=[];
 const ctx=await b.newContext({viewport:{width:390,height:844}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
 const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto('http://localhost:8832/calc/four-insurance/',{waitUntil:'load'});
 const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof Calc==='object');await pg.waitForTimeout(200);
 const c=await fr.evaluate(()=>({d:Calc.ins(3000000,'2026',0.9,0,0.25),ex:Calc.ins(3000000,'2026',0.9,0.8,0.25),t:Calc.ins(3500000,'2027',0.9,1.05),td:Calc.ins(3500000,'2027',0.9,0,0.25),g4:Calc.ins(4000000,'2026',0.9,0,0.25),g40:Calc.ins(4000000,'2026',0.9,0),e3:Calc.ins(3000000,'2027',0.9,0.8,0.25)}));
 t(c.d.er===299020,'기본값 299,020 '+c.d.er);t(c.ex.er===323020&&c.ex.cost===3323020,'산재 0.8 → 예시 323,020 '+c.ex.er);
 t(c.t.er===386550&&c.t.er-c.td.er===28000,'표 350만 차이 28,000 '+c.t.er+'/'+c.td.er);
 t(c.g40.er===388690&&c.g4.er===398690,'400만 398,690 '+c.g4.er);t(c.e3.er===331340,'직원 비용 해설 표 300만 331,340 '+c.e3.er);
 const cap=await fr.evaluate(()=>document.getElementById('j_cap').textContent);t(/사업주 부담 299,020원/.test(cap),'화면 기본 cap '+cap);
 for(const w of [390,1280])for(const u of ['/calc/four-insurance/','/guide/employee-total-cost/','/guide/four-insurance-calculation/']){
  await pg.setViewportSize({width:w,height:900});await pg.goto('http://localhost:8832'+u,{waitUntil:'load'});await pg.waitForTimeout(150);
  const ov=await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth);t(ov<=1,'가로 넘침 '+w+u+' '+ov);
  if(process.env.SHOT){const sel=u.includes('four-insurance/')&&!u.includes('guide')?'.x1':'article';const el=await pg.$(sel);const txt=u.includes('employee')?'가정':(u.includes('guide')?'0%로 둔':'산재보험 0.8%');
   const loc=pg.locator('p',{hasText:txt}).first();await loc.scrollIntoViewIfNeeded();await pg.screenshot({path:process.env.SHOT+'/f1-'+w+'-'+u.replace(/\//g,'_')+'.png'});}
 }
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-f1 ${ok}/${fail}`);process.exit(fail?1:0)})();
