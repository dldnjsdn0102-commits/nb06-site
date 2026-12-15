// node test-d1.js : localhost:8806 사이트에서 날짜 입력이 있는 계산기의 날짜 칸이 값 전체를 보여 주는지(390·360)
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();let fail=0,n=0;const pages=['severance-pay','annual-leave','loan-payment','wage','four-insurance','margin'];
for(const w of [390,360]){const p=await b.newPage({viewport:{width:w,height:844}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route('**/*',r=>r.request().url().startsWith('http://localhost:8806')?r.continue():r.abort());
 for(const pg of pages){await p.goto('http://localhost:8806/calc/'+pg+'/',{waitUntil:'load'});await p.waitForTimeout(700);
  const f=p.frames().find(f=>f!==p.mainFrame());if(!f)continue;
  const r=await f.evaluate(()=>[...document.querySelectorAll('input[type=date]')].filter(x=>x.offsetParent).map(x=>({w:x.getBoundingClientRect().width,id:x.id})));
  for(const d of r){n++;if(d.w<200){fail++;console.log('FAIL',w,pg,d.id,d.w)}}
  const ov=await p.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);if(ov>0){fail++;console.log('FAIL overflow',w,pg)}}
 if(errs.length){fail++;console.log('FAIL pageerror',errs)}await p.close()}
console.log(`test-d1 date fields ${n}, fail ${fail}`);await b.close();process.exit(fail?1:0)})();
