// test-n1 — 사용: node test-n1.js <사이트 폴더>  (patch-n1: 새 계산기 '일용직 세금' /calc/daily-worker-tax/, app 탭 dwt)
// 국세청 예시(일당 20만 원·5일 → 소득세 6,750원·지방소득세 670원), 소액부징수 경계(187,000 → 0, 187,038 → 1,000), 모아서 vs 그날그날(18만 원 5일 4,050 vs 0),
// 고용보험 0.9%, 실수령 역산(최소 일당), 화면 결과·버튼 전환·공유 링크 복원, 390·1280 넘침 0, pageerror 0
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8837);
const page=fs.readFileSync(path.join(root,'calc/daily-worker-tax/index.html'),'utf8');
t(/<title>일용직 세금 계산기/.test(page)&&page.includes('rel="canonical" href="https://delocalc.com/calc/daily-worker-tax/"')&&page.includes('t=dwt"'),'쪽 머리');
t(page.includes('cntntsId=7863')&&page.includes('확인일 2026-12-23')&&/참고용/.test(page),'출처·확인일·참고용');
t(fs.readFileSync(path.join(root,'sitemap.xml'),'utf8').includes('/calc/daily-worker-tax/'),'sitemap');
t(fs.readFileSync(path.join(root,'index.html'),'utf8').includes('href="/calc/daily-worker-tax/"'),'홈 카드');
const sv=fr=>fr.evaluate(()=>({out:document.getElementById('dw_out').textContent,cap:document.getElementById('dw_cap').textContent,rows:document.getElementById('dw_rows').innerText.replace(/\s+/g,' ')}));
async function open(b,url,w,errs){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto(url,{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof s1link==='function');await pg.waitForTimeout(200);return {ctx,pg,fr}}
const setv=async(fr,id,v)=>{await fr.fill('#'+id,v);await fr.dispatchEvent('#'+id,'input');await fr.waitForTimeout(80)};
(async()=>{const b=await chromium.launch();const errs=[];
 let {ctx,pg,fr}=await open(b,'http://localhost:8837/calc/daily-worker-tax/',390,errs);
 const c=await fr.evaluate(()=>{const D=Calc.dwt;return {a:D(200000,5,'gross',0,'0','once'),b:D(187000,1,'gross',0,'0','once'),c:D(187038,1,'gross',0,'0','once'),d1:D(180000,5,'gross',0,'0','once'),d2:D(180000,5,'gross',0,'0','daily'),e:D(200000,5,'gross',0,'1','once'),n:D(200000,1,'net',0,'1','once'),nt:D(200000,1,'gross',20000,'0','once'),z:D(0,0,'gross',0,'1','once'),neg:D(-5,-3,'net',-1,'1','once')}});
 t(c.a.it===6750&&c.a.lt===670&&c.a.di===1350,'국세청 예시 '+JSON.stringify(c.a));
 t(c.b.it===0&&c.b.small&&c.c.it===1000&&c.c.lt===100,'소액부징수 경계');
 t(c.d1.it===4050&&c.d1.lt===400&&c.d2.it===0&&c.d2.small,'모아서 4,050 vs 그날그날 0');
 t(c.e.ei===9000&&c.e.net===983580,'고용보험·실수령 '+c.e.net);
 t(c.n.day===203410&&c.n.net===200000,'역산 203,410 '+c.n.day);
 t(c.nt.taxable===180000&&c.nt.it===0,'비과세 2만 → 과세 18만');
 t(c.z.net===0&&c.z.tax===0&&c.neg.net===0&&c.neg.days===1,'0·음수 '+JSON.stringify(c.neg));
 let s=await sv(fr);t(s.out==='983,580원'&&/5일 치 1,000,000원에서 16,420원을 뗍니다/.test(s.cap)&&/소득세 6,750원/.test(s.rows)&&/지방소득세 \(소득세의 10%\) 670원/.test(s.rows)&&/고용보험 \(근로자 0.9%\) 9,000원/.test(s.rows),'기본 화면 '+JSON.stringify(s));
 await setv(fr,'dw_a','180,000');await fr.click('#dw_p [data-v="daily"]');await pg.waitForTimeout(80);s=await sv(fr);
 t(/1,000원 미만\(4,050원\)/.test(s.cap)&&/모아서 한 번에 주면 달라질 수 있어요/.test(s.cap)&&/소득세 0원/.test(s.rows),'그날그날 소액부징수 화면 '+s.cap);
 await fr.click('#dw_p [data-v="once"]');await pg.waitForTimeout(80);s=await sv(fr);t(/소득세 4,050원/.test(s.rows),'모아서 4,050 화면');
 await fr.click('#dw_m [data-v="net"]');await setv(fr,'dw_a','200000');await setv(fr,'dw_d','1');s=await sv(fr);
 t(s.out==='200,000원'&&/일당 203,410원으로 정하면/.test(s.cap)&&/일당 203,410원/.test(s.rows),'역산 화면 '+JSON.stringify(s));
 await fr.click('#dw_e [data-v="0"]');await pg.waitForTimeout(80);s=await sv(fr);t(/201,520원/.test(s.cap)&&/고용보험 \(근로자 0.9%\) 0원/.test(s.rows),'고용보험 빼고 '+s.cap);
 await setv(fr,'dw_a','20만');s=await sv(fr);t(/201,520원/.test(s.cap),"'20만' 입력 "+s.cap);
 const link=await fr.evaluate(()=>s1link());const o2=await open(b,link.replace('https://delocalc.com','http://localhost:8837'),390,errs);const s2=await sv(o2.fr);t(s2.out===s.out&&s2.rows===s.rows&&s2.cap===s.cap,'공유 복원 '+JSON.stringify(s2));await o2.ctx.close();
 const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');t(app.includes("copies.dw='하루 세금: =ROUNDDOWN(MAX(일당-비과세-150000,0)*6%*45%,0)")&&app.includes("'고용보험: 0\\n'"),'엑셀 수식');
 await ctx.close();
 for(const w of [390,1280]){const o=await open(b,'http://localhost:8837/calc/daily-worker-tax/',w,errs);const ov=await o.pg.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);t(ov<=0,`넘침 ${w} ${ov}`);
  const ov2=await o.fr.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);t(ov2<=0,`계산기 넘침 ${w} ${ov2}`);
  await o.pg.screenshot({path:`/tmp/claude-0/n1/n1-${w}.png`,fullPage:false}).catch(()=>{});await o.fr.evaluate(()=>document.getElementById('dw_rows').scrollIntoView({block:'center'}));await o.pg.waitForTimeout(100);await o.pg.screenshot({path:`/tmp/claude-0/n1/n1-${w}-rows.png`}).catch(()=>{});await o.ctx.close()}
 t(errs.length===0,'pageerror '+errs.join(';'));
 await b.close();srv.close();console.log(`test-n1 ${ok}/${fail}`);process.exit(fail?1:0)})();
