// node test-n19.js <baseURL> — 관점 ② 경계값·이상 입력: 계산기 32개 × 칸마다 [빈칸, 0, 음수, 아주 큰 수, 글자, 소수, 쉼표 섞인 값]
// 결과 영역에 NaN·Infinity·undefined·null·'-0'·[object 이 없어야 하고, pageerror 0
const {chromium}=require('playwright');
const B=process.argv[2]||'http://localhost:8765';
const BAD=['','0','-5000','99999999999999','abc','0.5','1,234,567.89','  ','1e5'];
(async()=>{const br=await chromium.launch();let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;if(fail<=40)console.log('FAIL',m)}};
 const ctx=await br.newContext({viewport:{width:390,height:844}});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/app/index.html');await pg.waitForTimeout(400);
 const ids=await pg.evaluate(()=>[...document.querySelectorAll('section.calc')].map(s=>s.id));
 ok(ids.length>=32,'calc count '+ids.length);
 for(const t of ids){
  await pg.goto(B+'/app/index.html?t='+t);await pg.waitForTimeout(150);
  const inputs=await pg.evaluate(t=>[...document.getElementById(t).querySelectorAll('input[id]')].filter(e=>e.offsetParent!==null&&e.type!=='date'&&e.type!=='checkbox'&&e.type!=='radio').map(e=>e.id),t);
  for(const id of inputs){for(const v of BAD){
   const out=await pg.evaluate(([t,id,v])=>{const el=document.getElementById(id);const old=el.value;el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));
     const o=[...document.getElementById(t).querySelectorAll('.out')].map(x=>x.innerText).join('|');el.value=old;el.dispatchEvent(new Event('input',{bubbles:true}));return o},[t,id,v]);
   const m=out.match(/NaN|Infinity|undefined|\bnull\b|\[object|(^|[^0-9,.])-0(원|%|개|일|\b)/);
   ok(!m,`${t} ${id}='${v}' → '${m&&m[0]}' : ${out.replace(/\n/g,' / ').slice(0,200)}`);
  }}
 }

 // 안내 한 줄: (%) 칸 100 초과·음수 → 보임, 관세율 150 → 없음, 되돌리면 숨김, 390 넘침 0
 for(const [t,id,v,want] of [['margin','m_f','150',true],['margin','m_p','-5000',true],['margin','m_f','10.8',false],['imp','q_r','150',false],['disc','d_r','120',true],['loan','ln_r','-3',true],['fee','f_r1','3.63',false]]){
  await pg.goto(B+'/app/index.html?t='+t);await pg.waitForTimeout(150);
  const r=await pg.evaluate(([id,v])=>{const el=document.getElementById(id);const old=el.value;el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));
   const w=document.querySelector('.iw[data-for="'+id+'"]');const vis=!!(w&&!w.hidden&&w.offsetParent!==null&&w.textContent);const txt=w?w.textContent:'';
   const fs=w?parseFloat(getComputedStyle(w).fontSize):15;const ov=document.documentElement.scrollWidth>innerWidth+1;
   el.value=old;el.dispatchEvent(new Event('input',{bubbles:true}));const back=!!(w&&!w.hidden&&w.offsetParent!==null);return {vis,txt,fs,ov,back}},[id,v]);
  ok(r.vis===want,`안내 ${t} ${id}='${v}' 보임=${r.vis} (${r.txt})`);ok(r.fs>=15,`안내 글자 ${r.fs}`);ok(!r.ov,`안내 넘침 ${id}`);ok(!r.back,`안내 되돌림 ${id}`);
 }

 // n20: 결과 표 값 칸이 상자 밖으로 나가지 않음(긴 안내 '불가(…)' 포함), 숫자는 한 줄
 for(const W of [390,1280]){await pg.setViewportSize({width:W,height:900});
  for(const [t,id,v] of [['margin','m_f','150'],['margin','m_f','10.8'],['supply','s_m','99'],['ret','t_r','50']]){
   await pg.goto(B+'/app/index.html?t='+t);await pg.waitForTimeout(150);
   const r=await pg.evaluate(([t,id,v])=>{const el=document.getElementById(id);el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));const bad=[],num=[];
    for(const d of document.getElementById(t).querySelectorAll('.rows div')){const b=d.querySelector('b');if(!b||d.offsetParent===null)continue;const db=d.getBoundingClientRect(),bb=b.getBoundingClientRect();if(bb.right>db.right+1)bad.push(b.textContent);
     if(/^[-0-9,.]+(원|%|개|일|건|명)$/.test(b.textContent.trim())&&b.getClientRects().length&&bb.height>parseFloat(getComputedStyle(b).lineHeight||'30')*1.6)num.push(b.textContent)}
    return {bad,num}},[t,id,v]);
   ok(r.bad.length===0,`n20 ${W} ${t} ${id}=${v} 값 칸 넘침 ${r.bad.join(' | ')}`);ok(r.num.length===0,`n20 ${W} ${t} 숫자 줄바꿈 ${r.num.join(' | ')}`);
  }}
 ok(errs.length===0,'pageerror '+errs.slice(0,3).join(' ; '));
 console.log('test-n19',pass+'/'+fail);await br.close();process.exit(fail?1:0)})();
