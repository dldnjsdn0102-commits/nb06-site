// node test-n14.js <baseURL> — 관점 ⑤ 공유 링크 복원 전수: 계산기 32개 × 무작위 입력 N회
// 모든 입력(숫자·날짜·select)·선택 버튼을 무작위로 바꾸고 → s1link() → 새 창으로 열어 결과 영역 글자가 같은지
const {chromium}=require('playwright');
const B=process.argv[2]||'http://localhost:8765';const N=+process.argv[3]||4;
(async()=>{const br=await chromium.launch();let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
 const ctx=await br.newContext({viewport:{width:390,height:844}});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/app/index.html');await pg.waitForTimeout(400);
 const ids=await pg.evaluate(()=>[...document.querySelectorAll('section.calc')].map(s=>s.id));
 ok(ids.length>=32,'calc count '+ids.length);
 let seed=12345;
 for(const t of ids){for(let k=0;k<N;k++){
  await pg.goto(B+'/app/index.html?t='+t);await pg.waitForTimeout(150);
  const r=await pg.evaluate(([t,seed])=>{let s=seed;const R=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};
   const sec=document.getElementById(t);
   // 사람 순서: 숫자 칸 먼저, 그다음 '불러오기'·선택 버튼(손으로 고친 칸은 isTrusted로 불러오기를 풀기 때문)
   for(const el of sec.querySelectorAll('input[id]')){if(el.offsetParent===null)continue;
    if(el.type==='date'){const y=2018+Math.floor(R()*9),m=1+Math.floor(R()*12),d=1+Math.floor(R()*28);el.value=y+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0')}
    else{const v=el.value.replace(/[^0-9.]/g,'');const n=Number(v)||10;let x=n*(0.3+R()*2);if(!/\./.test(v)&&n>=1)x=Math.round(x);else x=Math.round(x*10)/10;el.value=String(x)}
    el.dispatchEvent(new Event('input',{bubbles:true}))}
   for(const b of sec.querySelectorAll('[role=group],.seg')){const bs=[...b.querySelectorAll('button[data-v]')];if(bs.length>1&&R()<0.6)bs[Math.floor(R()*bs.length)].click()}
   for(const el of sec.querySelectorAll('select[id]')){if(el.offsetParent===null)continue;const o=[...el.options].filter(x=>!x.disabled);if(o.length&&R()<0.6){el.value=o[Math.floor(R()*o.length)].value;el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('input',{bubbles:true}))}}
   return {in:[...sec.querySelectorAll('input[id],select[id]')].map(e=>e.id+'='+e.value).join(',')}},[t,seed+k*7919+t.length*31]);
  await pg.waitForTimeout(80);Object.assign(r,await pg.evaluate(t=>({link:s1link(),out:[...document.getElementById(t).querySelectorAll('.out')].map(o=>o.innerText).join('|')}),t));
  const u=r.link.replace('https://delocalc.com',B);
  const p2=await ctx.newPage();p2.on('pageerror',e=>errs.push(String(e)));await p2.goto(u);await p2.waitForTimeout(250);
  const o2=await p2.evaluate(t=>{const sec=document.getElementById(t);return {on:sec.classList.contains('on'),out:[...sec.querySelectorAll('.out')].map(o=>o.innerText).join('|')}},t);
  ok(o2.on,t+' tab');ok(o2.out===r.out,t+' #'+k+' 결과 다름\n  입력 '+r.in+'\n  원래 '+r.out.slice(0,300).replace(/\n/g,' / ')+'\n  복원 '+o2.out.slice(0,300).replace(/\n/g,' / '));
  await p2.close();
 }}
 ok(errs.length===0,'pageerror '+errs.slice(0,3).join(' ; '));
 console.log('test-n14',pass+'/'+fail);await br.close();process.exit(fail?1:0)})();
