// node test-n42.js <baseURL> — n42 관점 ①: 부가세 납부액 계산기 출처 줄(app 탭 vdue·계산기 쪽 '기준과 출처')
// ① 계산기 쪽에 '법정 요율이 없는 계산' 문장 없음, 제30조·제37조·제49조·확인일 있음 ② app 탭 .src 보임 ③ 기본 결과(33,000,000/11,000,000 → 2,000,000원) 그대로
// ④ 390·1280 가로 넘침 0(부모·iframe), pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
(async()=>{const br=await chromium.launch();let errs=0;
 for(const w of [390,1280]){const pg=await br.newPage({viewport:{width:w,height:900}});pg.on('pageerror',e=>{errs++;console.log('pageerror',String(e).slice(0,100))});
  await pg.goto(B+'/calc/vat-payable/');await pg.waitForTimeout(700);
  const info=await pg.$eval('.info',e=>e.innerText);
  ok(!info.includes('법정 요율이 없는 계산'),'기본 문장 없어짐');
  ok(/제30조/.test(info)&&/제37조/.test(info)&&/제49조/.test(info)&&/확인일 2026-12-28/.test(info),'조문·확인일');
  const fr=pg.frames().find(f=>/app\//.test(f.url()));ok(!!fr,'frame');
  const r=await fr.evaluate(()=>{const s=document.querySelector('#vdue .src');const b=s&&s.getBoundingClientRect();return {vis:!!(b&&b.height>0),txt:s?s.innerText:'',out:document.getElementById('y_out').innerText,sw:document.documentElement.scrollWidth-innerWidth}});
  ok(r.vis&&/부가가치세법 제30조/.test(r.txt),'app 출처 줄 '+w);ok(r.out.replace(/\s/g,'')==='2,000,000원','기본 결과 '+r.out);ok(r.sw<=0,'iframe 넘침 '+r.sw);
  ok(await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'넘침 '+w);
  await pg.close();}
 const a=await br.newPage({viewport:{width:390,height:900}});a.on('pageerror',()=>errs++);await a.goto(B+'/app/?t=vdue');await a.waitForTimeout(500);
 ok(await a.evaluate(()=>!!document.querySelector('#vdue .src')),'/app/ 단독');
 ok(errs===0,'pageerror '+errs);console.log(`test-n42 ${pass}/${pass+fail}`);await br.close();process.exit(fail?1:0)})();
