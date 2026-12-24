// node test-s1.js <baseURL>  — s1 결과 링크: 값 바꿈 → 링크 → 새로 열어 같은 결과
const {chromium}=require('playwright');
const B=process.argv[2]||'http://localhost:8765';
(async()=>{const br=await chromium.launch();let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
 const cases=[['/calc/margin/','margin',{m_p:'39,900',m_c:'15,000'},['m_tax','none']],['/calc/four-insurance/',null,null,null],['/calc/vat/',null,null,null]];
 for(const w of [390,360]){
 for(const [path,tab,vals,seg] of cases){
  const ctx=await br.newContext({viewport:{width:w,height:844}});await ctx.grantPermissions(['clipboard-read','clipboard-write'],{origin:B});
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
  await pg.goto(B+path);await pg.waitForTimeout(600);
  const fr=pg.frames().find(f=>f.url().includes('/app/index.html'));ok(!!fr,'frame '+path);
  const sec=await fr.evaluate(()=>document.querySelector('section.calc.on').id);
  // 값 바꾸기: 해당 탭 첫 두 입력
  const ids=await fr.evaluate(()=>[...document.querySelector('section.calc.on').querySelectorAll('input[id]')].slice(0,2).map(e=>e.id));
  for(const id of ids){await fr.fill('#'+id,'');await fr.type('#'+id,'123456')}
  if(seg){const segOk=await fr.evaluate(([id,v])=>{const b=[...document.getElementById(id).children].find(x=>x.dataset.v===v);if(b){b.click();return true}return false},seg);ok(segOk,'seg click')}
  await fr.waitForTimeout(200);
  const before=await fr.evaluate(()=>document.querySelector('section.calc.on .out .big')?.textContent||document.querySelector('section.calc.on .out')?.innerText.slice(0,80));
  const btn=fr.locator('#'+sec+' button.copy',{hasText:'결과 링크 복사'});ok(await btn.count()===1,'btn count '+path);
  const bb=await btn.boundingBox();ok(bb&&bb.height>=44,'btn 44px '+(bb&&bb.height));
  const fs=await btn.evaluate(e=>parseFloat(getComputedStyle(e).fontSize));ok(fs>=16,'btn 16px '+fs);
  await btn.click();await fr.waitForTimeout(200);
  const link=await pg.evaluate(()=>navigator.clipboard.readText());ok(/^https:\/\/delocalc\.com\/calc\/[a-z0-9-]+\/\?v=/.test(link),'link form '+link.slice(0,60));
  ok(link.includes(path),'link path');
  const pg2=await ctx.newPage();pg2.on('pageerror',e=>errs.push(String(e)));await pg2.goto(link.replace('https://delocalc.com',B));await pg2.waitForTimeout(700);
  const fr2=pg2.frames().find(f=>f.url().includes('/app/index.html'));
  const vals2=await fr2.evaluate(ids=>ids.map(i=>document.getElementById(i).value),ids);ok(vals2.every(v=>v==='123,456'||v==='123456'),'restored '+vals2);
  const after=await fr2.evaluate(()=>document.querySelector('section.calc.on .out .big')?.textContent||document.querySelector('section.calc.on .out')?.innerText.slice(0,80));
  ok(before===after,'same result '+before+' | '+after);
  if(seg){const p=await fr2.evaluate(([id,v])=>[...document.getElementById(id).children].find(x=>x.dataset.v===v).getAttribute('aria-pressed'),seg);ok(p==='true','seg restored')}
  const ov=await pg2.evaluate(()=>document.documentElement.scrollWidth>innerWidth);ok(!ov,'overflow');
  if(w===390&&path==='/calc/margin/'){await fr2.locator('#'+sec+' button.copy').first().scrollIntoViewIfNeeded();await pg2.screenshot({path:(process.env.SHOT||'/tmp')+'/s1-390.png'})}
  // 잘못된 v → 오류 없이 기본
  const pg3=await ctx.newPage();pg3.on('pageerror',e=>errs.push(String(e)));await pg3.goto(B+path+'?v=%%%bad');await pg3.waitForTimeout(500);
  ok(errs.length===0,'pageerror '+errs.join('|'));await ctx.close();
 }}
 // 링크 없이 열면 기본값 그대로(회귀)
 const ctx=await br.newContext({viewport:{width:390,height:844}});const pg=await ctx.newPage();await pg.goto(B+'/calc/four-insurance/');await pg.waitForTimeout(600);
 const fr=pg.frames().find(f=>f.url().includes('/app/index.html'));const t=await fr.evaluate(()=>document.body.innerText);ok(t.includes('291,520'),'4대보험 291,520 기본값 유지');
 console.log(`s1 ${pass}/${pass+fail}`);await br.close();process.exit(fail?1:0)})();
