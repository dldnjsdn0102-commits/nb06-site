// node test-n45.js <baseURL> — n45: 계산 가정(#a5note)이 있는 기능을 '넣지 않았다'고 말하던 2곳(퇴직금 통상임금·대출 거치 기간)
// ① 지금 탭 문장(#a5cur)·전체 가정에 옛 문장 없음, 새 문장 있음 ② 기능이 실제로 있음(통상임금 칸 > 평균임금이면 그 값으로, 거치 기간 칸) ③ 390·1280 넘침 0, pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
(async()=>{const br=await chromium.launch();let errs=0;
 for(const w of [390,1280]){
  for(const [slug,t] of [['severance-pay','sev'],['loan-payment','loan']]){
   const pg=await br.newPage({viewport:{width:w,height:900}});pg.on('pageerror',e=>{errs++;console.log('pageerror',String(e).slice(0,100))});
   await pg.goto(B+'/calc/'+slug+'/');await pg.waitForTimeout(800);
   const fr=pg.frames().find(f=>/app\//.test(f.url()));ok(!!fr,'frame '+slug);
   const r=await fr.evaluate(()=>({cur:(document.getElementById('a5cur')||{}).innerText||'',all:document.getElementById('a5note').innerText,sw:document.documentElement.scrollWidth-innerWidth}));
   ok(!r.all.includes('통상임금으로 바꾸는 규정')&&!r.all.includes('중도상환수수료·거치기간은 넣지'),'옛 문장 없음 '+slug);
   if(t==='sev'){ok(/1일 통상임금' 칸/.test(r.cur),'퇴직금 지금 탭 문장 '+w+' '+r.cur.slice(0,80));
     const v=await fr.evaluate(()=>{const a=Calc.sev('2023-01-02','2026-01-02',9000000,0,0,0),b=Calc.sev('2023-01-02','2026-01-02',9000000,0,0,200000);return [a.byOrd,b.byOrd,b.use,a.pay<b.pay]});
     ok(v[0]===false&&v[1]===true&&v[2]===200000&&v[3],'통상임금 기능 '+v);}
   else{ok(/거치 기간은 그동안 이자만/.test(r.cur),'대출 지금 탭 문장 '+w+' '+r.cur.slice(0,80));
     ok(await fr.evaluate(()=>!!document.querySelector('label[for=lo_g],#lo_g')||/거치/.test(document.getElementById('loan').innerText)),'거치 칸 있음');}
   ok(r.sw<=0,'iframe 넘침');ok(await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0,'넘침 '+w);
   if(w===390&&t==='sev'){await fr.evaluate(()=>document.getElementById('a5note').scrollIntoView());await pg.waitForTimeout(200);}
   await pg.screenshot({path:'/tmp/claude-0/-home-claude/bc304634-e895-5598-83d0-1c984f69d761/scratchpad/n45-'+slug+'-'+w+'.png'});
   await pg.close();}}
 ok(errs===0,'pageerror '+errs);console.log(`test-n45 ${pass}/${pass+fail}`);await br.close();process.exit(fail?1:0)})();
