// node test-n35.js <baseURL> — n35 관점 ⑥: 노무 해설 4편 → 연장·야간·휴일수당 계산기 링크(본문 1·카드 1), 주휴·최저임금 해설 → 연장수당 해설 카드,
// 바닥글 '계산기 목록'(/calc/) 1개, 링크 눌러 실제 이동, 390/1280 가로 넘침 없음, pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
const G=['weekly-holiday-pay','minimum-wage-2027-monthly','employee-total-cost','part-timer-extra-sales'];
const FOOT=['/','/calc/','/calc/margin/','/calc/overtime-pay/','/guide/','/guide/weekly-holiday-pay/','/about/','/sources/','/apps/'];
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
for(const w of [390,1280]){const pg=await br.newPage({viewport:{width:w,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
for(const g of G){await pg.goto(B+'/guide/'+g+'/');await pg.waitForTimeout(250);
 const r=await pg.evaluate(()=>({inl:[...document.querySelectorAll('main a[href="/calc/overtime-pay/"]:not(.card), article a[href="/calc/overtime-pay/"]:not(.card), p a[href="/calc/overtime-pay/"], li a[href="/calc/overtime-pay/"]')].length,
  card:document.querySelectorAll('a.card[href="/calc/overtime-pay/"]').length, gcard:document.querySelectorAll('a.card[href="/guide/overtime-pay-calculation/"]').length,
  ov:document.documentElement.scrollWidth<=innerWidth+1}));
 ok(r.inl===1,w+' '+g+' 본문 링크 '+r.inl);ok(r.card===1,w+' '+g+' 카드 '+r.card);
 if(g==='weekly-holiday-pay'||g==='minimum-wage-2027-monthly')ok(r.gcard===1,w+' '+g+' 해설 카드 '+r.gcard);
 ok(r.ov,w+' '+g+' 가로 넘침');}
for(const p of FOOT){await pg.goto(B+p);await pg.waitForTimeout(150);
 const n=await pg.evaluate(()=>{const f=document.querySelector('footer');return f?f.querySelectorAll('a[href="/calc/"]').length:-1});ok(n===1,w+' 바닥글 '+p+' '+n);}
await pg.goto(B+'/guide/weekly-holiday-pay/');await pg.click('li a[href="/calc/overtime-pay/"]');await pg.waitForLoadState('load');
ok(/\/calc\/overtime-pay\/$/.test(pg.url())&&/연장/.test(await pg.title()),w+' 본문 링크 이동');
await pg.click('footer a[href="/calc/"]');await pg.waitForLoadState('load');ok(/\/calc\/$/.test(pg.url())&&/상황별 계산기 목록/.test(await pg.title()),w+' 바닥글 이동');
await pg.goto(B+'/guide/weekly-holiday-pay/');await pg.screenshot({path:(process.env.SHOT||'/tmp')+'/n35-weekly-'+w+'.png',fullPage:true});
ok(errs.length===0,w+' pageerror '+errs.join('|'));await pg.close()}
console.log('n35 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
