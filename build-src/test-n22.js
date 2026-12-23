// test-n22 — node test-n22.js <baseURL>  (patch-n22: 일용직 세금 ↔ 3.3% 이어서 계산)
//  손계산: 일용직 20만×5일 → 3.3% 세전 1,000,000 → 떼는 세금 33,000(3%) · 실수령 방식 18만×5 → 3.3% 실수령 900,000
//          3.3% 1,000,000 → 일당 1,000,000·1일: 소득세 (1,000,000−150,000)×2.7%=22,950 · 지방 2,290 · 고용 9,000 → 실수령 965,760
const {chromium}=require('playwright');const path=require('path');const B=process.argv[2]||'http://localhost:8806';
let ok=0,fail=0,errs=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const fr=p=>p.frames().find(x=>x.url().includes('/app/'));const D=s=>(s||'').replace(/[^0-9]/g,'');
async function open(b,w,u){const p=await b.newPage({viewport:{width:w,height:900}});p.on('pageerror',e=>{errs++;console.log('ERR',u,e.message)});await p.goto(B+u,{waitUntil:'networkidle'});await p.waitForTimeout(700);return p}
async function follow(b,w,f,sel){const href=await f.getAttribute(sel,'href');const hid=await f.$eval(sel,e=>e.hidden);const tg=await f.getAttribute(sel,'target');
 t(!hid&&/^\/calc\/[a-z0-9-]+\/\?v=/.test(href||''),w+' '+sel+' 링크 '+href);t(tg==='_top',w+' '+sel+' target _top');
 const p2=await open(b,w,href);return {p2,f2:fr(p2)}}
(async()=>{const b=await chromium.launch();
for(const w of [390,1280,360]){
 let p=await open(b,w,'/calc/daily-worker-tax/');let f=fr(p);
 t(await f.$eval('#n22_dw',e=>e.offsetHeight>0),w+' 일용직 이어서 계산 보임');
 t((await f.$eval('#n22_dw .n22n',e=>parseFloat(getComputedStyle(e).fontSize)))>=15,w+' 안내 15px');
 t(!(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth)),w+' 일용직 넘침');
 if(w===390){await (await f.$('#n22_dw')).scrollIntoViewIfNeeded();await p.screenshot({path:path.join(process.cwd(),'n22-390-dw.png')})}
 let r=await follow(b,w,f,'#n22_dw_wht');
 t(D(await r.f2.inputValue('#w3_a'))==='1000000'&&(await r.f2.getAttribute('#w3_m button[data-v="gross"]','aria-pressed'))==='true',w+' → 3.3% 세전 1,000,000');
 t(D(await r.f2.textContent('#w3_out'))==='33000',w+' 3.3% 33,000 : '+await r.f2.textContent('#w3_out'));
 // 3.3% → 일용직
 t(await r.f2.$eval('#n22_w3_dwt',e=>e.offsetHeight>0),w+' 3.3% → 일용직 링크 보임');
 if(w===390){await (await r.f2.$('#n11_w3')).scrollIntoViewIfNeeded();await r.p2.screenshot({path:path.join(process.cwd(),'n22-390-w3.png')})}
 let r2=await follow(b,w,r.f2,'#n22_w3_dwt');
 t(D(await r2.f2.inputValue('#dw_a'))==='1000000'&&D(await r2.f2.inputValue('#dw_d'))==='1',w+' → 일용직 일당 1,000,000·1일');
 t(D(await r2.f2.textContent('#dw_out'))==='965760',w+' 일용직 실수령 965,760 : '+await r2.f2.textContent('#dw_out'));
 await r2.p2.close();await r.p2.close();
 // 실수령 방식 + 값 바꾸기
 await f.click('#dw_m button[data-v="net"]');await f.fill('#dw_a','18만');await f.dispatchEvent('#dw_a','input');await p.waitForTimeout(250);
 r=await follow(b,w,f,'#n22_dw_wht');
 t(D(await r.f2.inputValue('#w3_a'))==='900000'&&(await r.f2.getAttribute('#w3_m button[data-v="net"]','aria-pressed'))==='true',w+' 실수령 18만×5 → 3.3% 실수령 900,000 : '+await r.f2.inputValue('#w3_a'));
 await r.p2.close();
 await f.fill('#dw_a','');await f.dispatchEvent('#dw_a','input');await p.waitForTimeout(250);t(await f.$eval('#n22_dw_wht',e=>e.hidden),w+' 빈칸이면 링크 숨김');
 await p.close();
 // 앱 직접(embed 아님) 링크는 /app/
 p=await open(b,w,'/app/index.html?t=dwt');t(/^\/app\/index\.html\?t=wht&v=/.test(await p.getAttribute('#n22_dw_wht','href')||''),w+' 앱에서는 /app/ 링크');await p.close();
}
console.log('n22',ok,'ok',fail,'fail','pageerror',errs);await b.close();process.exit(fail||errs?1:0)})();
