// test-e2 — 사용: node test-e2.js <사이트 폴더>  (patch-e2: 4대보험 비과세 칸 — 총액 3,200,000·비과세 200,000이면 보험료는 300만 기준과 같고 실수령 2,908,480·총 인건비 3,499,020, 비과세>총액이면 0, 기본 0이면 결과 그대로, 공유 링크 복원, pageerror 0)
//
//
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8832);
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');
t(app.includes('<!-- e2 -->'),'e2 표시 없음');t(app.includes('id="j_n"'),'비과세 칸');t(!app.includes('사업주만 내는 추가 요율 (%)'),'옛 칸 이름 남음');t(app.includes('확인 2026-12-23'),'고용안정 출처 확인일');
for(const v of ['0.25','0.45','0.65','0.85'])t(app.includes(`data-v="${v}"`),'규모 버튼 '+v);
const KST=(y,mo,d,h,mi)=>Date.UTC(y,mo-1,d,h-9,mi);
async function at(b,T,w){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.addInitScript(`{const off=${T}-Date.now();const n=Date.now.bind(Date);Date.now=()=>n()+off;}`);await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());return ctx}
async function open(ctx,url,errs){const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto(url,{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof s1link==='function');await pg.waitForTimeout(150);return {pg,fr}}
const st=fr=>fr.evaluate(()=>({out:document.getElementById('j_out').textContent,cap:document.getElementById('j_cap').textContent,rows:document.getElementById('j_rows').innerText.replace(/\s+/g,' '),js:document.querySelector('#j_s [aria-pressed="true"]').dataset.v}));
(async()=>{const b=await chromium.launch();const errs=[];
 const ctx=await at(b,KST(2026,12,23,13,0),390);let {pg,fr}=await open(ctx,'http://localhost:8832/calc/four-insurance/',errs);
 let s=await st(fr);t(s.out==='291,520원'&&/실수령 2,708,480원/.test(s.cap)&&!/비과세/.test(s.rows),'기본 그대로 '+JSON.stringify(s));
 const set=async(id,v)=>{await fr.fill('#'+id,v);await fr.dispatchEvent('#'+id,'input');await pg.waitForTimeout(100)};
 await set('j_p','3200000');await set('j_n','200000');s=await st(fr);
 t(s.out==='291,520원','비과세 뺀 기준 근로자 '+s.out);t(/실수령 2,908,480원/.test(s.cap)&&/사업주 부담 299,020원/.test(s.cap),'cap '+s.cap);
 t(/보험료 기준 보수 \(비과세 200,000원 뺌\) 3,000,000원/.test(s.rows)&&/총 인건비 3,499,020원/.test(s.rows),'줄 '+s.rows);
 const link=await fr.evaluate(()=>s1link());const o2=await open(ctx,link.replace('https://delocalc.com','http://localhost:8832'),errs);const s2=await st(o2.fr);t(s2.cap===s.cap&&s2.rows===s.rows,'공유 복원 '+JSON.stringify(s2));
 t(app.includes("copies.j='월보수: =월급여총액-비과세수당"),'엑셀 수식 첫 줄');
 await set('j_n','5000000');s=await st(fr);t(s.out==='0원'&&/실수령 3,200,000원/.test(s.cap)&&/사업주 부담 0원/.test(s.cap),'비과세>총액 '+JSON.stringify(s));
 await set('j_n','-100000');s=await st(fr);t(s.out==='300,610원'||/^[\d,]+원$/.test(s.out),'음수 비과세 → 0으로 '+s.out);
 const r=await fr.evaluate(()=>Calc.ins(3200000,'2026',0.9,0,0.25).emp);t(s.out===r.toLocaleString('ko-KR')+'원','음수 비과세 = 비과세 0 '+s.out+' vs '+r);
 await pg.screenshot({path:'/tmp/claude-0/e2-390.png'}).catch(()=>{});await ctx.close();
 t(errs.length===0,'pageerror '+errs.join(';'));
 console.log(`test-e2: 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
