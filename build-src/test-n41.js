// node test-n41.js <baseURL> — n41 관점 ③: 1/1 자동 전환 전후 모두 3.3% 계산기 쪽 설명·예시가 계산기와 맞음
// ① 계산기 쪽 예시의 2026(3%)·2027(2%) 숫자 = 화면 iframe 안 Calc.wht 값 ② 시계를 2026-12-31 23:59 / 2027-01-01 00:00 KST로 고정했을 때
//   기본 결과(100만 원)가 33,000 / 22,000원이고 그 숫자가 아래 예시 상자에 있음 ③ calc-content.js 예시 함수가 같은 문장 생성
// ④ 연장수당 예시에 '(2026 최저임금' 표시 ⑥ FAQ 답 안 <b>가 줄을 끊지 않음(inline) ⑤ 390·1280 가로 넘침 0, pageerror 0
const {chromium}=require('playwright');const path=require('path');const B=process.argv[2]||'http://localhost:8806';
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const W=n=>n.toLocaleString('ko-KR')+'원';
(async()=>{const br=await chromium.launch();let errs=0;
 for(const [label,ts,exp] of [['12/31 23:59',Date.UTC(2026,11,31,14,59),'33,000'],['1/1 00:00',Date.UTC(2026,11,31,15,0),'22,000']]){
  for(const w of [390,1280]){
   const ctx=await br.newContext({viewport:{width:w,height:900}});
   await ctx.addInitScript(`{const T=${ts};const D=Date;const off=T-D.now();class FD extends D{constructor(...a){if(a.length)super(...a);else super(D.now()+off)}static now(){return D.now()+off}};globalThis.Date=FD;}`);
   const pg=await ctx.newPage();pg.on('pageerror',e=>{errs++;console.log('pageerror',String(e).slice(0,100))});
   await pg.goto(B+'/calc/withholding-3-3/');await pg.waitForTimeout(800);
   const fr=pg.frames().find(f=>/app\//.test(f.url()));ok(!!fr,'frame');
   const calc=await fr.evaluate(()=>{const C=window.Calc;return C?[C.wht(1e6,3,'gross'),C.wht(1e6,3,'net'),C.wht(1e6,2,'gross'),C.wht(1e6,2,'net')]:null});
   ok(calc,'Calc 있음');
   const ex=await pg.$eval('.info .ex',e=>e.innerText);
   ok(ex.includes('세금 '+W(calc[0].tax))&&ex.includes('실지급 '+W(calc[0].net))&&ex.includes('세전 '+W(calc[1].gross)),label+' 3% 예시='+ex);
   ok(ex.includes('2027년 1월 1일 이후 지급분(2.2%): 세금 '+W(calc[2].tax)+', 실지급 '+W(calc[2].net))&&ex.includes('세전 '+W(calc[3].gross)),label+' 2% 예시');
   const how=await pg.$eval('.info ol',e=>e.innerText);ok(/× 3%/.test(how)&&/× 2%/.test(how)&&/0\.022/.test(how),'계산 방법 두 해');
   const res=await fr.evaluate(()=>document.querySelector('.calc.on').innerText);
   ok(res.includes(exp),label+' 기본 결과 '+exp);ok(ex.includes(exp),label+' 기본 결과 숫자가 예시에 있음');
   const qb=await pg.$eval('.qa p b',e=>getComputedStyle(e).display);ok(qb==='inline','FAQ 답 안 굵은 글씨 inline '+qb);
   const ov=await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth);ok(ov<=0,'넘침 '+w+' '+ov);
   if(w===390&&label==='1/1 00:00')await pg.screenshot({path:(process.env.SHOT||require('os').tmpdir())+'/n41-390.png',fullPage:false,clip:undefined});
   await ctx.close();
  }
 }
 // ③ calc-content.js
 const CC=require(path.join(__dirname,'calc-content.js'));const e=CC['withholding-3-3'];
 ok(e&&e.how[0].includes('× 2%')&&e.faq[0][1].includes('제22151호'),'calc-content how·faq');
 // ④ 연장수당
 const pg=await br.newPage({viewport:{width:390,height:900}});pg.on('pageerror',()=>errs++);await pg.goto(B+'/calc/overtime-pay/');
 ok((await pg.$eval('.info .ex',e=>e.innerText)).includes('(2026 최저임금'),'연장수당 예시 연도');
 ok(errs===0,'pageerror '+errs);
 console.log(`test-n41 ${pass}/${pass+fail}`);await br.close();process.exit(fail?1:0)})();
