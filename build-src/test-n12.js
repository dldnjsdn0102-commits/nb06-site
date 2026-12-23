// test-n12 — node test-n12.js <baseURL>  (patch-n12: 시급·월급 연도 누르면 손대지 않은 시급 칸도 그 해 최저임금으로)
const {chromium}=require('playwright');const path=require('path');const B=process.argv[2]||'http://localhost:8806';
let ok=0,fail=0,errs=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
(async()=>{const b=await chromium.launch();
for(const w of [390,1280]){const p=await b.newPage({viewport:{width:w,height:900}});p.on('pageerror',e=>{errs++;console.log('ERR',e.message)});
 await p.goto(B+'/calc/wage/',{waitUntil:'networkidle'});await p.waitForTimeout(600);const f=p.frames().find(x=>x.url().includes('/app/'));
 const o=async()=>({h:await f.inputValue('#w_h'),out:await f.textContent('#w_out'),cap:await f.textContent('#w_cap'),neg:await f.$eval('#w_out',e=>e.classList.contains('neg'))});
 await f.click('#w_y button[data-v="2027"]');await p.waitForTimeout(150);let r=await o();
 t(r.h==='10,700'&&r.out==='2,236,300원'&&!r.neg&&r.cap.includes('2027'),w+' 2027 누르면 10,700 → 2,236,300원 '+JSON.stringify(r));
 await f.click('#w_y button[data-v="2026"]');await p.waitForTimeout(150);r=await o();t(r.h==='10,320'&&r.out==='2,156,880원'&&!r.neg,w+' 다시 2026 → 2,156,880원');
 await f.fill('#w_h','12,000');await f.dispatchEvent('#w_h','input');await f.click('#w_y button[data-v="2027"]');await p.waitForTimeout(150);r=await o();t(r.h==='12,000',w+' 직접 넣은 시급은 그대로');
 await f.fill('#w_h','10,320');await f.dispatchEvent('#w_h','input');await p.waitForTimeout(100);r=await o();t(r.neg&&r.cap.includes('낮습니다'),w+' 2027에서 10,320 직접 넣으면 경고 유지');
 t(!(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth)),w+' 넘침');
 if(w===390){await f.fill('#w_h','10,320');await f.click('#w_y button[data-v="2026"]');await f.click('#w_y button[data-v="2027"]');await p.waitForTimeout(150);await p.screenshot({path:path.join(process.cwd(),'n12-390.png')})}
 await p.close()}
t(errs===0,'pageerror 0');console.log(`test-n12 ${ok}/${fail}`);await b.close();process.exit(fail?1:0)})();
