// node test-n46.js <baseURL> — n46 관점 ⑩: 시급·월급 계산기 '받는 월급 · 선택' → 시급 환산·최저임금 비교
// 손계산: 주 40시간 → 월 209시간. 2,156,880 ÷ 209 = 10,320(2026 최저 = 이상) / 2,000,000 ÷ 209 = 9,569.37 → 9,569원, 2026 부족 751원·월 156,880원 / 2027(10,700) 2,236,300 = 이상, 2,200,000 → 10,526원, 부족 174원·월 36,300원
// 주 20시간 → 주휴 4 → 월 104시간: 1,100,000 ÷ 104 = 10,576.9 → 10,576원, 2027 부족 124원·월 1,112,800−1,100,000=12,800원
// 칸 0이면 새 줄 없음(예전 화면), 공유 링크로 w_m 복원, 390·1280 넘침 0, pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
(async()=>{const br=await chromium.launch();let errs=0;
 const cases=[[40,'2026','2,156,880','10,320원',null],[40,'2026','2,000,000','9,569원','시간당 751원 부족 한 달 모자란 금액 156,880원'],[40,'2027','2,236,300','10,700원',null],[40,'2027','2,200,000','10,526원','시간당 174원 부족 한 달 모자란 금액 36,300원'],[20,'2027','1,100,000','10,576원','시간당 124원 부족 한 달 모자란 금액 12,800원']];
 for(const w of [390,1280]){const pg=await br.newPage({viewport:{width:w,height:900}});pg.on('pageerror',e=>{errs++;console.log('pageerror',String(e).slice(0,100))});
  await pg.goto(B+'/app/?t=wage');await pg.waitForTimeout(500);
  const base=await pg.$eval('#w_rows',e=>e.innerText);ok(!/시급 환산/.test(base),'칸 0이면 새 줄 없음');
  const out0=await pg.$eval('#w_out',e=>e.innerText);
  for(const [h,y,m,eh,lack] of cases){
   await pg.fill('#w_w',String(h));await pg.click('#w_y [data-v="'+y+'"]');await pg.fill('#w_m',m);await pg.waitForTimeout(150);
   const r=await pg.$eval('#w_rows',e=>e.innerText.replace(/\s+/g,' '));
   ok(r.includes('받는 월급의 시급 환산 '+eh),`${h}h ${y} ${m} 환산 ${r}`);
   ok(lack?r.includes(lack):r.includes('최저임금 이상'),`${h}h ${y} ${m} 비교 ${r}`);}
  ok(await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'넘침 '+w);
  await pg.fill('#w_w','40');await pg.click('#w_y [data-v="2026"]');await pg.fill('#w_m','0');await pg.waitForTimeout(150);
  ok(await pg.$eval('#w_out',e=>e.innerText)===out0,'시급→월급 결과 그대로');
  await pg.fill('#w_m','2,000,000');await pg.waitForTimeout(150);
  await pg.screenshot({path:'/tmp/claude-0/-home-claude/bc304634-e895-5598-83d0-1c984f69d761/scratchpad/n46-app-'+w+'.png',fullPage:false});
  await pg.close();
  const p2=await br.newPage({viewport:{width:w,height:900}});p2.on('pageerror',()=>errs++);await p2.goto(B+'/calc/wage/');await p2.waitForTimeout(700);
  ok(await p2.evaluate(()=>/월급이 최저임금을 넘는지 보려면\?/.test(document.body.innerText)),'계산기 쪽 FAQ');
  ok(await p2.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'calc 넘침 '+w);await p2.close();}
 // 공유 링크 복원: v=에 w_m 넣어 열기
 const v=Buffer.from(JSON.stringify({t:'wage',i:{w_h:'10,320',w_w:'40',w_m:'2,000,000'},s:{wy:'2026'}})).toString('base64').replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
 const p3=await br.newPage({viewport:{width:390,height:900}});p3.on('pageerror',()=>errs++);await p3.goto(B+'/app/index.html?t=wage&v='+v);await p3.waitForTimeout(600);
 const r3=await p3.$eval('#w_rows',e=>e.innerText);ok(/9,569원/.test(r3),'공유 링크 복원 '+r3.replace(/\s+/g,' ').slice(0,120));
 ok(errs===0,'pageerror '+errs);console.log(`test-n46 ${pass}/${pass+fail}`);await br.close();process.exit(fail?1:0)})();
