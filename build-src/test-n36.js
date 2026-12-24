// node test-n36.js <baseURL> — n36 관점 ⑪: 폰에서 칸을 차례로 채울 때(엔터=다음 칸) 화면 아래 결과 바가 포커스 칸을 덮지 않음.
// 계산기 33개 × 높이 600·700·844 (390폭) + /app/ 단독(내부 .dock), 덮이지 않은 칸에서는 쓸데없이 스크롤하지 않음, pageerror 0
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const B=process.argv[2]||'http://localhost:8806';
const calcs=fs.readdirSync(path.join(__dirname,'..','calc')).filter(x=>fs.existsSync(path.join(__dirname,'..','calc',x,'index.html')));
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
for(const h of [600,700,844])for(const c of calcs){const pg=await br.newPage({viewport:{width:390,height:h},hasTouch:true,isMobile:true});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/calc/'+c+'/');await pg.waitForTimeout(600);const f=pg.frames().find(x=>x.url().includes('/app/'));
 const n=await f.evaluate(()=>{const s=document.querySelector('.calc.on');const ins=[...s.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio])')].filter(e=>e.offsetParent&&!e.closest('details:not([open])'));ins[0].focus();return ins.length});
 for(let i=0;i<n;i++){await pg.waitForTimeout(200);
  const r=await pg.evaluate(()=>{const fr=document.querySelector('iframe.calc');const a=fr.contentDocument.activeElement;if(!a||a.tagName!=='INPUT')return null;const R=a.getBoundingClientRect(),F=fr.getBoundingClientRect();const dk=document.getElementById('p1dock');const on=dk.classList.contains('on');return {id:a.id,top:F.top+R.top,bot:F.top+R.bottom,on,dt:dk.getBoundingClientRect().top,vh:innerHeight}});
  if(r)ok(!(r.on&&r.bot>r.dt+2)&&r.bot<=r.vh+1&&r.top>=-1,h+' '+c+' '+JSON.stringify(r));
  await f.press(':focus','Enter').catch(()=>{});}
 ok(errs.length===0,h+' '+c+' pageerror '+errs.join('|'));await pg.close()}
// 덮이지 않으면 스크롤 안 함
{const pg=await br.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});await pg.goto(B+'/calc/margin/');await pg.waitForTimeout(600);
 const y0=await pg.evaluate(()=>scrollY);const f=pg.frames().find(x=>x.url().includes('/app/'));await f.evaluate(()=>document.querySelector('.calc.on input').focus());await pg.waitForTimeout(250);
 ok(await pg.evaluate(()=>scrollY)===y0,'안 덮인 칸 스크롤 없음');await pg.close()}
// /app/ 단독
for(const t of ['sev','lv','ovt']){const pg=await br.newPage({viewport:{width:390,height:640},hasTouch:true,isMobile:true});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/app/#'+t);await pg.waitForTimeout(500);
 const n=await pg.evaluate(()=>{const s=document.querySelector('.calc.on');const ins=[...s.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio])')].filter(e=>e.offsetParent&&!e.closest('details:not([open])'));ins[0].focus();return ins.length});
 for(let i=0;i<n;i++){await pg.waitForTimeout(200);const r=await pg.evaluate(()=>{const a=document.activeElement;if(!a||a.tagName!=='INPUT')return null;const d=document.getElementById('dock');const on=d.classList.contains('on');return {id:a.id,bot:a.getBoundingClientRect().bottom,on,dt:d.getBoundingClientRect().top}});
  if(r)ok(!(r.on&&r.bot>r.dt+2),'app '+t+' '+JSON.stringify(r));await pg.press(':focus','Enter').catch(()=>{});}
 ok(errs.length===0,'app '+t+' pageerror');await pg.close()}
console.log('n36 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
