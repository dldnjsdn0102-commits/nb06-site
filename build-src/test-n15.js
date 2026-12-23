// test-n15 — node test-n15.js <baseURL>  (patch-n15: 연차 계산기 '회계연도 기준(1월 1일)' 선택)
// 손계산: 7/1 입사 재직 184일 → 15×184/365 = 7.5616 → 7.56일. 중도 입사는 1년을 꽉 채운 해 수 f(=기준연도−입사연도−1)로 15+(f−1)/2.
const {chromium}=require('playwright');const path=require('path');const B=process.argv[2]||'http://localhost:8765';
let ok=0,fail=0,errs=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
(async()=>{const b=await chromium.launch();
for(const w of [390,1280,360]){const p=await b.newPage({viewport:{width:w,height:900}});p.on('pageerror',e=>{errs++;console.log('ERR',e.message)});
 await p.goto(B+'/calc/annual-leave/',{waitUntil:'networkidle'});await p.waitForTimeout(600);const f=p.frames().find(x=>x.url().includes('/app/'));
 const o=async()=>({out:await f.textContent('#lv_out'),cap:await f.textContent('#lv_cap'),rows:await f.textContent('#lv_rows')});
 const set=async(s,e)=>{await f.fill('#lv_s',s);await f.dispatchEvent('#lv_s','input');await f.dispatchEvent('#lv_s','change');await f.fill('#lv_e',e);await f.dispatchEvent('#lv_e','input');await f.dispatchEvent('#lv_e','change');await p.waitForTimeout(120)};
 // 기본(입사일 기준)은 그대로
 let r=await o();t(r.out==='16일'&&r.cap.includes('근속 4년'),w+' 기본 입사일 기준 16일 그대로 '+r.out);
 t(await f.$eval('#lv_b button[data-v="hire"]',e=>e.getAttribute('aria-pressed'))==='true',w+' 기본 선택 입사일');
 await f.click('#lv_b button[data-v="fy"]');await p.waitForTimeout(150);r=await o();
 t(r.out==='16일'&&r.cap.includes('2026년 1월 1일')&&r.rows.includes('2027년 1월 1일16일')&&r.rows.includes('2028년 1월 1일17일')&&r.rows.includes('2030년 1월 1일18일')&&r.rows.includes('입사일 기준이라면16일'),w+' 2022-03-02 → 회계 16일·표 '+JSON.stringify(r));
 await set('2025-07-01','2026-03-10');r=await o();
 t(r.out==='7.56일'&&r.cap.includes('184일')&&r.rows.includes('1년 미만 월차(최대 11일)8일')&&r.cap.includes('1일 미만은')&&r.cap.includes('퇴직할 때')&&r.rows.includes('2028년 1월 1일15일')&&r.rows.includes('2029년 1월 1일16일')&&r.rows.includes('입사일 기준이라면8일'),w+' 7/1 입사 다음 해 비례 7.56일 '+JSON.stringify(r));
 await set('2026-07-01','2026-12-23');r=await o();t(r.out==='5일'&&r.cap.includes('2027년 1월 1일에 비례 연차 7.56일'),w+' 입사한 해 월차 5일 '+JSON.stringify(r));
 await set('2020-01-01','2023-06-01');r=await o();t(r.out==='16일'&&r.rows.includes('입사일 기준이라면16일'),w+' 1/1 입사는 입사일 기준과 같음 '+r.out);
 await set('2026-01-01','2026-06-30');r=await o();t(r.out==='5일'&&r.cap.includes('비례 연차 15일'),w+' 1/1 입사 첫해 → 다음 1/1 15일');
 await set('2001-03-02','2026-12-10');r=await o();t(r.out==='25일',w+' 최대 25일 '+r.out);
 await set('2026-12-10','2026-01-01');r=await o();t(r.out==='계산 불가',w+' 기준일이 입사일 전이면 계산 불가');
 // 결과 링크 복원
 await set('2025-07-01','2026-03-10');
 const link=await f.evaluate(()=>{const fn=window.s1link||null;return fn?fn():null});
 // 버튼 크기·넘침
 const bh=await f.$$eval('#lv_b button',bs=>bs.map(x=>x.getBoundingClientRect().height));t(bh.every(h=>h>=40),w+' 버튼 높이 '+bh);
 t(!(await f.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)),w+' iframe 넘침');t(!(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)),w+' 넘침');
 const cut=await f.$$eval('#lv_rows b',e=>e.filter(x=>x.scrollWidth>x.clientWidth+1||x.getBoundingClientRect().right>x.closest('.out').getBoundingClientRect().right).length);t(cut===0,w+' 값 잘림 '+cut);
 const fs=await f.$$eval('#lv_rows span, #lv_rows b',e=>Math.min(...e.map(x=>parseFloat(getComputedStyle(x).fontSize))));t(fs>=13,w+' 글자 '+fs);
 if(w!==360){const fr=await p.$('iframe');await fr.scrollIntoViewIfNeeded();await p.screenshot({path:path.join(process.cwd(),'n15-'+w+'.png'),fullPage:true})}
 // 다시 입사일 기준
 await f.click('#lv_b button[data-v="hire"]');await p.waitForTimeout(120);r=await o();t(r.out==='8일',w+' 다시 입사일 기준 8일 '+r.out);
 await p.close()}
// 공유 링크: 회계연도 선택 유지(s1 형식 — 화면의 '결과 링크' 버튼 대신 URL 해시 생성 함수 탐색)
{const p=await b.newPage({viewport:{width:390,height:900}});p.on('pageerror',e=>{errs++});await p.goto(B+'/app/?t=leave',{waitUntil:'networkidle'});
 await p.fill('#lv_s','2025-07-01');await p.dispatchEvent('#lv_s','input');await p.click('#lv_b button[data-v="fy"]');await p.waitForTimeout(150);
 const url=await p.evaluate(()=>{const b=[...document.querySelectorAll('button')].find(x=>/결과 링크|링크 복사/.test(x.textContent));if(!b)return null;window.__c=null;try{navigator.clipboard.writeText=v=>{window.__c=v;return Promise.resolve()}}catch(e){}b.click();return new Promise(r=>setTimeout(()=>r(window.__c||location.href),300))});
 const q=await b.newPage({viewport:{width:390,height:900}});await q.goto(url.replace('https://delocalc.com',B),{waitUntil:'networkidle'});await q.waitForTimeout(300);
 const pr=await q.$eval('#lv_b button[data-v="fy"]',e=>e.getAttribute('aria-pressed')).catch(()=>null);const out=await q.textContent('#lv_out').catch(()=>null);
 t(pr==='true'&&out==await p.textContent('#lv_out'),'공유 링크 복원 회계연도 '+url+' '+pr+' '+out);await p.close();await q.close()}
t(errs===0,'pageerror 0');console.log(`test-n15 ${ok}/${fail}`);await b.close();process.exit(fail?1:0)})();
