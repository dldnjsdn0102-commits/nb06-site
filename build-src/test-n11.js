// test-n11 — node test-n11.js <baseURL 예 http://localhost:8806>  (patch-n11: 마진 토스쇼핑 요율 불러오기 + 이어서 계산 5곳)
const {chromium}=require('playwright');const path=require('path');const B=process.argv[2]||'http://localhost:8806';
let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const fr=p=>p.frames().find(x=>x.url().includes('/app/'));
async function open(b,w,u){const p=await b.newPage({viewport:{width:w,height:900}});p.on('pageerror',e=>{errs++;console.log('ERR',u,e.message)});await p.goto(B+u,{waitUntil:'networkidle'});await p.waitForTimeout(700);return p}
let errs=0;
async function follow(b,w,p,f,sel){const href=await f.getAttribute(sel,'href');const hid=await f.$eval(sel,e=>e.hidden);const tg=await f.getAttribute(sel,'target');
 t(!hid&&/^\/calc\/[a-z0-9-]+\/\?v=/.test(href||''),w+' '+sel+' 링크 '+href);t(tg==='_top',w+' '+sel+' target _top');
 const p2=await open(b,w,href);const f2=fr(p2);return {p2,f2}}
(async()=>{const b=await chromium.launch();
for(const w of [390,1280]){
 // 1) 마진 토스쇼핑
 let p=await open(b,w,'/calc/margin/');let f=fr(p);t(!!f,'iframe');
 await f.selectOption('#m_mk','toss');await p.waitForTimeout(200);
 t(!(await f.$eval('#m_tsbox',e=>e.hidden)),w+' 토스 상자 보임');t((await f.inputValue('#m_f'))==='8.8',w+' 결제 0 → 8.8%');
 t((await f.textContent('#m_tsn')).includes('적게 나옵니다'),w+' 결제 0 경고');
 await f.fill('#m_tsp','1.8');await f.dispatchEvent('#m_tsp','input');await p.waitForTimeout(200);
 t((await f.inputValue('#m_f'))==='10.78',w+' (8+1.8)×1.1=10.78 : '+await f.inputValue('#m_f'));
 // 기대값: 29,900 · 12,000 · 3,000 · 10.78% 일반과세 → fee=round(29900*0.1078)=3223, pre=11677, vat=round(11677/11)=1062, profit=10615
 t((await f.textContent('#m_out')).replace(/[^0-9]/g,'')==='10615',w+' 마진 10,615원 : '+await f.textContent('#m_out'));
 t(!(await f.textContent('#m_tsn')).includes('적게 나옵니다')&&(await f.textContent('#m_tsn')).includes('확인일 2026-12-23'),w+' 출처·확인일');
 await f.selectOption('#m_mk','ss');await p.waitForTimeout(150);t(await f.$eval('#m_tsbox',e=>e.hidden),w+' 스마트스토어 고르면 토스 상자 숨김');
 await f.selectOption('#m_mk','toss');await f.fill('#m_f','7');await f.type('#m_f','');await f.press('#m_f','Backspace');await f.type('#m_f','7');await p.waitForTimeout(150);
 t(await f.$eval('#m_tsbox',e=>e.hidden)&&(await f.inputValue('#m_mk'))==='',w+' 직접 입력하면 불러오기 해제');
 t((await f.$eval('#m_tsp',e=>parseFloat(getComputedStyle(e).fontSize)))>=16,w+' 결제칸 16px');
 t(!(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth)),w+' 마진 넘침');
 if(w===390){await f.selectOption('#m_mk','toss');await f.fill('#m_tsp','1.8');await f.dispatchEvent('#m_tsp','input');await p.waitForTimeout(200);await (await f.$('#m_tsbox')).scrollIntoViewIfNeeded();await p.screenshot({path:path.join(process.cwd(),'n11-390-toss.png')})}
 // 공유 링크 복원(토스·결제 수수료)
 await f.selectOption('#m_mk','toss');await f.fill('#m_tsp','1.8');await f.dispatchEvent('#m_tsp','input');await p.waitForTimeout(200);
 {const link=await f.evaluate(()=>s1link());const p2=await open(b,w,link.replace('https://delocalc.com',''));const f2=fr(p2);
  t((await f2.textContent('#m_out')).replace(/[^0-9]/g,'')==='10615'&&(await f2.inputValue('#m_mk'))==='toss'&&!(await f2.$eval('#m_tsbox',e=>e.hidden))&&(await f2.inputValue('#m_tsp'))==='1.8',w+' 토스 공유 링크 복원');await p2.close()}
 await p.close();
 // 2) 시급·월급 → 4대보험
 p=await open(b,w,'/calc/wage/');f=fr(p);const wout=(await f.textContent('#w_out')).replace(/[^0-9]/g,'');
 let r=await follow(b,w,p,f,'#n11_w_ins');t((await r.f2.inputValue('#j_p')).replace(/[^0-9]/g,'')===wout,w+' 월급 → 4대보험 j_p '+wout);
 // 3) 4대보험 → 퇴직금
 const jp=Number((await r.f2.inputValue('#j_p')).replace(/[^0-9]/g,''));
 let r2=await follow(b,w,r.p2,r.f2,'#n11_j_sev');t(Number((await r2.f2.inputValue('#sv_w')).replace(/[^0-9]/g,''))===jp*3,w+' 퇴직금 3개월 임금 = 월급×3');
 if(w===390){await (await r.f2.$('#n11_j')).scrollIntoViewIfNeeded();await r.p2.screenshot({path:path.join(process.cwd(),'n11-390-ins.png')})}
 await r2.p2.close();await r.p2.close();await p.close();
 // 4) 3.3% ↔ 기타소득 (실수령 방식 유지)
 p=await open(b,w,'/calc/withholding-3-3/');f=fr(p);await f.click('#w3_m button[data-v="net"]');await f.fill('#w3_a','1,000,000');await f.dispatchEvent('#w3_a','input');await p.waitForTimeout(150);
 r=await follow(b,w,p,f,'#n11_w3_oth');t((await r.f2.inputValue('#ot_a'))==='1,000,000'&&(await r.f2.getAttribute('#ot_m button[data-v="net"]','aria-pressed'))==='true',w+' 기타소득으로 금액·실수령 방식');
 r2=await follow(b,w,r.p2,r.f2,'#n11_ot_wht');t((await r2.f2.inputValue('#w3_a'))==='1,000,000'&&(await r2.f2.getAttribute('#w3_m button[data-v="net"]','aria-pressed'))==='true',w+' 다시 3.3%로');
 await r2.p2.close();await r.p2.close();await p.close();
 // 5) 공급가 → 마진: 최대 공급가로 마진 계산하면 목표 마진율 이상
 p=await open(b,w,'/calc/supply-price/');f=fr(p);const sp=await f.inputValue('#s_p'),sm=Number(await f.inputValue('#s_m'));const so=(await f.textContent('#s_out')).replace(/[^0-9]/g,'');
 r=await follow(b,w,p,f,'#n11_s_m');t((await r.f2.inputValue('#m_p'))===sp&&(await r.f2.inputValue('#m_c')).replace(/[^0-9]/g,'')===so,w+' 공급가 → 마진 값');
 const rate=parseFloat((await r.f2.textContent('#m_rate')).replace(/[^0-9.\-]/g,''));t(rate>=sm-0.05,w+' 마진율 '+rate+' ≥ 목표 '+sm);
 await r.p2.close();await p.close();
 // 결과가 음수/0이면 숨김: 공급가 칸에 판매가 0
 p=await open(b,w,'/calc/supply-price/');f=fr(p);await f.fill('#s_p','0');await f.dispatchEvent('#s_p','input');await p.waitForTimeout(150);t(await f.$eval('#n11_s_m',e=>e.hidden),w+' 공급가 0이면 링크 숨김');await p.close();
}
// 단독 /app/ 주소에서는 /app/index.html?t= 로
{const p=await b.newPage();p.on('pageerror',e=>{errs++});await p.goto(B+'/app/index.html?t=wage',{waitUntil:'networkidle'});await p.waitForTimeout(400);const h=await p.getAttribute('#n11_w_ins','href');t(/^\/app\/index\.html\?t=ins&v=/.test(h||''),'단독 앱 링크 '+h);await p.close()}
t(errs===0,'pageerror 0 ('+errs+')');console.log(`test-n11 ${ok}/${fail}`);await b.close();process.exit(fail?1:0)})();
