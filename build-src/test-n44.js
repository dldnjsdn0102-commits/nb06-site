// node test-n44.js <baseURL> — n44 관점 ⑪: 마진 계산기 '수수료율 6%는 예시값' 경고
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
(async()=>{const br=await chromium.launch();let errs=0;
 for(const w of [390,1280]){const pg=await br.newPage({viewport:{width:w,height:900}});pg.on('pageerror',e=>{errs++;console.log('pageerror',String(e).slice(0,100))});
  await pg.goto(B+'/calc/margin/');await pg.waitForTimeout(800);
  const fr=pg.frames().find(f=>/app\//.test(f.url()));ok(!!fr,'frame');
  const W=()=>fr.evaluate(()=>{const e=document.getElementById('m_exw');return {vis:!e.hidden&&e.getBoundingClientRect().height>0,t:e.textContent,out:document.getElementById('m_out').textContent}});
  let r=await W();ok(r.vis&&/6%는 예시값/.test(r.t),'기본 경고');const out0=r.out;
  ok(/기본 6%는 예시/.test(await fr.$eval('label[for=m_f]',e=>e.innerText)),'칸 설명');
  await fr.fill('#m_f','10.8');await pg.waitForTimeout(200);r=await W();ok(!r.vis,'내 요율이면 사라짐');
  await fr.fill('#m_f','6');await pg.waitForTimeout(200);r=await W();ok(r.vis&&r.out===out0,'6으로 되돌리면 다시, 결과 같음 '+r.out);
  await fr.selectOption('#m_mk','ss');await pg.waitForTimeout(300);r=await W();ok(!r.vis,'스마트스토어 불러오면 없음');
  ok(await fr.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'iframe 넘침 '+w);
  ok(await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'넘침 '+w);
  await pg.close();}
 const a=await br.newPage({viewport:{width:390,height:900}});a.on('pageerror',()=>errs++);await a.goto(B+'/app/?t=margin');await a.waitForTimeout(500);
 ok(await a.evaluate(()=>!document.getElementById('m_exw').hidden),'/app/ 단독');
 ok(errs===0,'pageerror '+errs);console.log(`test-n44 ${pass}/${pass+fail}`);await br.close();process.exit(fail?1:0)})();
