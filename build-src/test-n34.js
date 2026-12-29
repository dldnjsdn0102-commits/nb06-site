// node test-n34.js <baseURL> — n34 2027 고용보험 가입 기준(근무시간→월 보수): 해설 새 단락 1개·표 예시 숫자·출처·확인일, 4대보험 계산기 안내 줄 1개·해설 링크, 390/1280 가로 넘침 없음, pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
for(const w of [390,1280]){const pg=await br.newPage({viewport:{width:w,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
await pg.goto(B+'/guide/four-insurance-2027-changes/');await pg.waitForTimeout(400);
const t=await pg.evaluate(()=>document.body.innerText);
ok((t.match(/고용보험 가입 기준: 근무시간 → 월 보수/g)||[]).length===1,w+' 단락 1개');
ok(/약 65만 1천 원/.test(t)&&/약 85만 2천 원/.test(t),w+' 예시 숫자');
ok(Math.round(14*365/7/12*10700)===650917&&Math.round(14*365/7/12*14000)===851667,'예시 손계산');
ok(/법률 제21473호/.test(t)&&/확인일 2026-12-(2[4-9]|3[01])/.test(t)&&/공포 전|공포 본문은 확인 중/.test(t),w+' 출처·미확정 표시');
ok(!/80만 원(으로|이) 확정되었/.test(t),w+' 확정 단정 없음');
ok(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),w+' 가로 넘침');
await pg.screenshot({path:'/tmp/claude-0/-home-claude/aebab4a7-8492-5c7e-a48b-b1f89b749247/scratchpad/n34-guide-'+w+'.png',fullPage:true});
await pg.goto(B+'/calc/four-insurance/');await pg.waitForTimeout(700);
const h=await pg.content();ok((h.match(/2027년 1월부터 고용보험은 근무시간이 아니라/g)||[]).length===1,w+' 계산기 안내 1개');
ok(await pg.evaluate(()=>!!document.querySelector('a[href="/guide/four-insurance-2027-changes/"]')),w+' 해설 링크');
ok(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),w+' 계산기 가로 넘침');
ok(errs.length===0,w+' pageerror '+errs.join('|'));await pg.close()}
console.log('n34 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
