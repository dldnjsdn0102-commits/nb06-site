// test-e3 — 사용: node test-e3.js <사이트 폴더>  (patch-e3: 퇴직금 1일 통상임금 칸 — 평균임금보다 크면 통상임금으로(근로기준법 제2조제2항), 작거나 0이면 예전 결과 그대로; 기본 입사 2023-01-02·퇴직 2026-01-02·900만: 통상 120,000원이면 120,000×30×1,096÷365 = 10,809,863원, 공유 링크 복원, FAQ 문장 갱신, pageerror 0)
//
//
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8833);
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');
const KST=(y,mo,d,h,mi)=>Date.UTC(y,mo-1,d,h-9,mi);
async function at(b,T,w){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.addInitScript(`{const off=${T}-Date.now();const n=Date.now.bind(Date);Date.now=()=>n()+off;}`);await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());return ctx}
async function open(ctx,url,errs){const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto(url,{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof s1link==='function');await pg.waitForTimeout(150);return {pg,fr}}
const st=fr=>fr.evaluate(()=>({out:document.getElementById('j_out').textContent,cap:document.getElementById('j_cap').textContent,rows:document.getElementById('j_rows').innerText.replace(/\s+/g,' '),js:document.querySelector('#j_s [aria-pressed="true"]').dataset.v}));

t(app.includes('<!-- e3 -->')&&app.includes('id="sv_t"'),'e3 칸');t(app.includes('근로기준법 제2조제2항'),'근거 문장');
const cp=fs.readFileSync(path.join(root,'calc/severance-pay/index.html'),'utf8');t(!cp.includes('통상임금으로 다시 넣어 보세요')&&cp.includes("'1일 통상임금' 칸"),'FAQ 갱신');
const sv=fr=>fr.evaluate(()=>({out:document.getElementById('sv_out').textContent,cap:document.getElementById('sv_cap').textContent,rows:document.getElementById('sv_rows').innerText.replace(/\s+/g,' ')}));
(async()=>{const b=await chromium.launch();const errs=[];
 const ctx=await at(b,KST(2026,12,23,13,0),390);let {pg,fr}=await open(ctx,'http://localhost:8833/calc/severance-pay/',errs);
 const c=await fr.evaluate(()=>{const a=Calc.sev('2023-01-02','2026-01-02',9000000,0,0),b=Calc.sev('2023-01-02','2026-01-02',9000000,0,0,120000),d=Calc.sev('2023-01-02','2026-01-02',9000000,0,0,50000),z=Calc.sev('2023-01-02','2026-01-02',9000000,0,0,0);return {a,b,d,z}});
 t(c.b.pay===10809863&&c.b.byOrd&&c.b.use===120000,'통상 120,000 '+JSON.stringify(c.b));
 t(c.d.pay===c.a.pay&&!c.d.byOrd&&c.z.pay===c.a.pay&&!c.z.byOrd,'통상이 작거나 0이면 그대로 '+c.a.pay+' '+c.d.pay+' '+c.z.pay);
 t(c.a.days===1096&&c.a.p3===92,'재직·산정 기간 '+c.a.days+' '+c.a.p3);
 let s=await sv(fr);t(s.out===c.a.pay.toLocaleString('ko-KR')+'원'&&!/통상/.test(s.cap+s.rows),'기본 그대로 '+JSON.stringify(s));
 await fr.fill('#sv_t','120000');await fr.dispatchEvent('#sv_t','input');await pg.waitForTimeout(100);s=await sv(fr);
 t(s.out==='10,809,863원'&&/통상임금 120,000원으로 계산/.test(s.cap)&&/적용한 1일 임금 \(통상임금\) 120,000원/.test(s.rows)&&/30일분 \(통상임금 기준\) 3,600,000원/.test(s.rows),'통상 적용 화면 '+JSON.stringify(s));
 const link=await fr.evaluate(()=>s1link());const o2=await open(ctx,link.replace('https://delocalc.com','http://localhost:8833'),errs);const s2=await sv(o2.fr);t(s2.out===s.out&&s2.rows===s.rows,'공유 복원 '+JSON.stringify(s2));
 await fr.fill('#sv_t','-5');await fr.dispatchEvent('#sv_t','input');await pg.waitForTimeout(100);s=await sv(fr);t(s.out===c.a.pay.toLocaleString('ko-KR')+'원','음수 → 0 '+s.out);
 await fr.fill('#sv_t','120000');await fr.dispatchEvent('#sv_t','input');await fr.evaluate(()=>document.getElementById('sv_t').scrollIntoView({block:'center'}));await pg.waitForTimeout(150);
 await pg.screenshot({path:'/tmp/claude-0/e3-390.png'}).catch(()=>{});await ctx.close();
 t(errs.length===0,'pageerror '+errs.join(';'));
 console.log(`test-e3: 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
