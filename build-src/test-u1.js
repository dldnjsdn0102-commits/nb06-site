// test-u1: 마진 '내 기본값'. 사용: node build-src/test-u1.js <baseURL 예 http://localhost:8806> [시행일 2026-12-26]
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';const DAY=process.argv[3]||'2026-12-26';
let pass=0,fail=0;const ok=(c,m)=>{c?pass++:(fail++,console.log('FAIL',m))};
const after=new Date(DAY+'T00:00:01+09:00').getTime(),before=new Date(DAY+'T00:00:00+09:00').getTime()-60000;
const fake=t=>`(()=>{const n0=Date.now.bind(Date),o=${t}-n0();Date.now=()=>n0()+o;})()`;
(async()=>{const br=await chromium.launch();const shots=process.env.SHOTS;
for(const w of [390,360,1280]){
 // 시행 전: 안 보임
 {const ctx=await br.newContext({viewport:{width:w,height:844}});await ctx.addInitScript(fake(before));const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
  await pg.goto(B+'/app/index.html?t=margin');await pg.waitForTimeout(300);ok(await pg.evaluate(()=>document.getElementById('u1').hidden),w+' hidden before');ok(errs.length===0,w+' err0 '+errs);await ctx.close();}
 const ctx=await br.newContext({viewport:{width:w,height:844},deviceScaleFactor:shots&&w===390?2:1});await ctx.addInitScript(fake(after));
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/calc/margin/');const fr=()=>pg.frames().find(f=>/\/app\/index\.html/.test(f.url()));await pg.waitForTimeout(800);let f=fr();
 const st=()=>f.evaluate(()=>({vis:!document.getElementById('u1').hidden,on:document.getElementById('u1_on').getAttribute('aria-checked'),k:localStorage.getItem('delocalc_mydef_v1'),s:document.getElementById('m_s').value,fe:document.getElementById('m_f').value,out:document.getElementById('m_out').textContent,h:document.getElementById('u1_on').getBoundingClientRect().height,fs:parseFloat(getComputedStyle(document.getElementById('u1_p')).fontSize),ov:document.documentElement.scrollWidth-document.documentElement.clientWidth}));
 let a=await st();ok(a.vis&&a.on==='false'&&a.k===null,w+' default off '+JSON.stringify(a));ok(a.h>=44&&a.fs>=16&&a.ov<=0,w+' size '+a.h+' '+a.fs+' '+a.ov);ok(a.out==='11,915원',w+' base out '+a.out);
 await f.click('#u1_on');a=await st();const k=JSON.parse(a.k||'{}');ok(a.on==='true'&&k.s==='3,000'&&k.f==='6'&&k.tax==='gen',w+' on saves '+a.k);
 await f.fill('#m_f','10.8');await f.fill('#m_s','3,500');await f.click('#m_tax button[data-v="none"]');await pg.waitForTimeout(50);a=await st();const k2=JSON.parse(a.k);ok(k2.f==='10.8'&&/^3,?500$/.test(k2.s)&&k2.tax==='none',w+' edits saved '+a.k);const out1=a.out;
 if(shots&&w===390){const el=await pg.$('iframe.calc');await el.scrollIntoViewIfNeeded();await f.evaluate(()=>document.getElementById('u1').scrollIntoView({block:'center'}));await pg.screenshot({path:shots+'/u1-on-390.png'})}
 await pg.reload();await pg.waitForTimeout(800);f=fr();a=await st();ok(a.on==='true'&&a.fe==='10.8'&&/^3,?500$/.test(a.s)&&a.out===out1,w+' restored '+JSON.stringify(a)+' vs '+out1);
 ok(await f.evaluate(()=>document.querySelector('#m_tax button[data-v="none"]').getAttribute('aria-pressed'))==='true',w+' tax restored');
 // 같은 값 수동 입력과 결과 같음
 {const c2=await br.newContext({viewport:{width:w,height:844}});const p2=await c2.newPage();await p2.goto(B+'/app/index.html?t=margin');await p2.waitForTimeout(300);await p2.fill('#m_f','10.8');await p2.fill('#m_s','3,500');await p2.click('#m_tax button[data-v="none"]');const o2=await p2.textContent('#m_out');ok(o2===out1,w+' same as manual '+o2+' '+out1);await c2.close();}
 // ?v= 링크 우선
 const v=await f.evaluate(()=>{document.getElementById('m_f').value='6';document.getElementById('m_s').value='3,000';return s1link()});
 await f.evaluate(()=>{});const p3=await ctx.newPage();await p3.goto(v.replace('https://delocalc.com',B));await p3.waitForTimeout(800);const f3=p3.frames().find(x=>/\/app\/index\.html/.test(x.url()))||p3.mainFrame();
 const a3=await f3.evaluate(()=>({fe:document.getElementById('m_f').value,s:document.getElementById('m_s').value}));ok(a3.fe==='6'&&a3.s==='3,000',w+' link wins '+JSON.stringify(a3)+' '+v);await p3.close();
 // 끄기 → 삭제 → 새로고침하면 기본값
 await pg.reload();await pg.waitForTimeout(800);f=fr();await f.click('#u1_on');a=await st();ok(a.on==='false'&&a.k===null,w+' off clears');
 await pg.reload();await pg.waitForTimeout(800);f=fr();a=await st();ok(a.on==='false'&&a.fe==='6'&&a.s==='3,000'&&a.out==='11,915원',w+' after off defaults '+JSON.stringify(a));
 ok(errs.length===0,w+' pageerror '+errs.join('|'));await ctx.close();}
// 저장소 막힘
{const ctx=await br.newContext({viewport:{width:390,height:844}});await ctx.addInitScript(fake(after));await ctx.addInitScript(()=>{Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/app/index.html?t=margin');await pg.waitForTimeout(300);await pg.click('#u1_on');const r=await pg.evaluate(()=>({on:document.getElementById('u1_on').getAttribute('aria-checked'),p:document.getElementById('u1_p').textContent,out:document.getElementById('m_out').textContent}));ok(r.on==='false'&&/저장할 수 없어요/.test(r.p)&&r.out==='11,915원','blocked storage '+JSON.stringify(r));ok(errs.length===0,'blocked err0 '+errs);await ctx.close();}
await br.close();console.log(`test-u1 ${pass}/${pass+fail}`);process.exit(fail?1:0)})();
