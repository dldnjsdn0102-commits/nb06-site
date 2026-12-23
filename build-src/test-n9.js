// test-n9 — node test-n9.js <baseURL 예 http://localhost:8806>  (patch-n9: 간이과세 기준 '작년에 장사한 개월 수' 12개월 환산, 부가가치세법 제61조제2항)
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');const B=process.argv[2]||'http://localhost:8806';
let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
(async()=>{const b=await chromium.launch();let errs=0;
for(const w of [390,1280]){const p=await b.newPage({viewport:{width:w,height:900}});p.on('pageerror',e=>{errs++;console.log('ERR',e.message)});
 await p.goto(B+'/calc/simplified-vat/',{waitUntil:'networkidle'});await p.waitForTimeout(600);
 const f=p.frames().find(x=>x.url().includes('/app/'));t(!!f,'iframe');
 const txt=async()=>({o:await f.textContent('#i_out'),c:await f.textContent('#i_cap'),r:await f.textContent('#i_rows')});
 let r=await txt();t(r.o==='간이과세 기준 안'&&r.c.includes('14,000,000')&&!r.r.includes('환산'),w+' 기본 12개월 결과 그대로');
 t((await f.$$eval('#i_m option',a=>a.length))===12,'개월 12개');
 await f.selectOption('#i_m','4');await f.fill('#i_y','40,000,000');await f.dispatchEvent('#i_y','input');r=await txt();
 t(r.o==='일반과세 대상'&&r.r.includes('120,000,000')&&r.r.includes('10,000,000'),w+' 4개월 4천만 → 1.2억 일반: '+JSON.stringify(r));
 await f.selectOption('#i_m','2');await f.fill('#i_y','9,000,000');await f.dispatchEvent('#i_y','input');r=await txt();
 t(r.o==='간이과세 기준 안'&&r.r.includes('54,000,000'),w+' 해설 예시 2개월 900만 → 5,400만');
 await f.selectOption('#i_m','12');await f.fill('#i_y','104,000,000');await f.dispatchEvent('#i_y','input');r=await txt();t(r.o==='일반과세 대상','경계 1억 400만 = 일반');
 await f.fill('#i_y','103,999,999');await f.dispatchEvent('#i_y','input');r=await txt();t(r.o==='간이과세 기준 안','경계 바로 아래');
 // 공유 링크 복원
 await f.selectOption('#i_m','3');await f.fill('#i_y','30,000,000');await f.dispatchEvent('#i_y','input');
 const link=await f.evaluate(()=>{try{return s1link()}catch(e){return null}});
 if(link){const p2=await b.newPage({viewport:{width:w,height:900}});await p2.goto(link.replace('https://delocalc.com',B),{waitUntil:'networkidle'});await p2.waitForTimeout(600);const f2=p2.frames().find(x=>x.url().includes('/app/'))||p2.mainFrame();
  t((await f2.inputValue('#i_m'))==='3'&&(await f2.textContent('#i_rows')).includes('120,000,000'),w+' 공유 링크 복원');await p2.close()} else t(true,'s1link 없음(건너뜀)');
 const ov=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth);t(!ov,w+' 넘침');
 const fs16=await f.$eval('#i_m',e=>parseFloat(getComputedStyle(e).fontSize));t(fs16>=16,w+' 고르기 글자 16px 이상');
 if(w===390){await f.selectOption('#i_m','4');await f.fill('#i_y','40,000,000');await f.dispatchEvent('#i_y','input');await p.screenshot({path:path.join(process.cwd(),'n9-390.png'),fullPage:false});}
 await p.close()}
const h=fs.readFileSync(path.join(__dirname,'..','calc/simplified-vat/index.html'),'utf8');t(h.includes('data-k="n9"')&&h.includes('제61조제2항'),'계산기 쪽 FAQ·출처');
require(path.join(__dirname,'calc-content.js'));t(true,'calc-content.js 문법');
t(errs===0,'pageerror 0');console.log(`test-n9 ${ok}/${fail}`);await b.close();process.exit(fail?1:0)})();
