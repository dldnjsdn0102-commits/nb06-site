// node test-n43.js <baseURL> — n43 관점 ⑪: 오픈마켓 수수료 '예시 요율 그대로' 경고 + 아래 결과 바 불투명
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
(async()=>{const br=await chromium.launch();let errs=0;
 for(const w of [390,1280]){const pg=await br.newPage({viewport:{width:w,height:900}});pg.on('pageerror',e=>{errs++;console.log('pageerror',String(e).slice(0,100))});
  await pg.goto(B+'/calc/market-fee/');await pg.waitForTimeout(800);
  const fr=pg.frames().find(f=>/app\//.test(f.url()));ok(!!fr,'frame');
  const W=()=>fr.evaluate(()=>{const e=document.getElementById('f_exw');return {vis:!e.hidden&&e.getBoundingClientRect().height>0,t:e.textContent,out:document.getElementById('f_out').textContent}});
  let r=await W();ok(r.vis&&/결제 3%·판매 5%/.test(r.t),'직접 입력 기본 경고 '+r.t);ok(r.out==='20,976원','기본 결과 그대로 '+r.out);
  await fr.selectOption('#f_mk','cp');await pg.waitForTimeout(200);r=await W();ok(r.vis&&/판매 5%/.test(r.t),'쿠팡 경고');
  await fr.fill('#f_r2','10.8');await fr.fill('#f_r1','3.3');await pg.waitForTimeout(200);r=await W();ok(!r.vis,'내 요율 넣으면 사라짐');
  await fr.fill('#f_r1','3');await pg.waitForTimeout(200);r=await W();ok(r.vis&&/결제 3%/.test(r.t)&&!/판매 5%/.test(r.t),'하나만 예시면 그 하나만');
  await fr.selectOption('#f_mk','ss');await pg.waitForTimeout(200);r=await W();ok(!r.vis,'스마트스토어(공식 값)는 경고 없음');
  await fr.selectOption('#f_mk','toss');await fr.fill('#f_r1','3');await pg.waitForTimeout(200);r=await W();ok(r.vis&&/결제 3%/.test(r.t)&&!/판매 5%/.test(r.t),'토스는 결제 3%만 '+r.t);
  ok(await fr.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'iframe 넘침 '+w);
  ok(await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'넘침 '+w);
  if(w===390){const bg=await pg.$eval('#p1dock',e=>getComputedStyle(e).backgroundImage);ok(!/rgba\(/.test(bg),'바 불투명 '+bg);}
  await pg.close();}
 ok(errs===0,'pageerror '+errs);console.log(`test-n43 ${pass}/${pass+fail}`);await br.close();process.exit(fail?1:0)})();
