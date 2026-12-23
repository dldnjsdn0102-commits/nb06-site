// node test-n13.js <baseURL> — n13 '계산 근거 펼쳐 보기': 계산기 32개 × 390·1280
// 상자 있음·접힘 기본·펼치면 넣은 값(보이는 칸 수만큼)·식(copies와 같음)·값 바꾸면 따라 바뀜·가로 넘침 0·글자 15px 이상·summary 44px·pageerror 0
const {chromium}=require('playwright');
const B=process.argv[2]||'http://localhost:8765';
(async()=>{const br=await chromium.launch();let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
 for(const w of [390,1280,360]){
  const pg=await br.newPage({viewport:{width:w,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
  await pg.goto(B+'/app/index.html');await pg.waitForTimeout(300);
  const ids=await pg.evaluate(()=>[...document.querySelectorAll('section.calc')].map(s=>s.id));
  for(const t of ids){
   await pg.goto(B+'/app/index.html?t='+t);await pg.waitForTimeout(120);
   const r=await pg.evaluate(async t=>{const sec=document.getElementById(t);const d=sec.querySelectorAll('details.n13');if(d.length!==1)return {n:d.length};const x=d[0];const closed=!x.open;
    x.querySelector('summary').click();await new Promise(r=>setTimeout(r,80));
    const dts=[...x.querySelectorAll('dt')].length;const vis=[...sec.querySelectorAll('.inp input[id],.inp select[id],.inp .seg')].filter(e=>e.offsetParent!==null).length;
    const pre=x.querySelector('pre');const f=window.n13copies[x.dataset.k]||'';
    const inp=[...sec.querySelectorAll('.inp input[id]')].find(e=>e.offsetParent!==null&&e.type!=='date');let follow=true;
    if(inp){const v0=x.querySelector('dl').innerText;inp.value=String((Number(inp.value.replace(/[^0-9.]/g,''))||5)*3+1);inp.dispatchEvent(new Event('input',{bubbles:true}));await new Promise(r=>setTimeout(r,120));follow=x.querySelector('dl').innerText!==v0&&x.querySelector('dl').innerText.includes(inp.value)}
    const bx=x.getBoundingClientRect();const fs=Math.min(...[...x.querySelectorAll('dt,dd,pre,p,summary,h4')].map(e=>parseFloat(getComputedStyle(e).fontSize)));
    return {n:1,closed,dts,vis,preOk:!!pre&&pre.textContent===f&&f.length>5,follow,right:bx.right,sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,fs,sh:x.querySelector('summary').getBoundingClientRect().height}},t);
   ok(r.n===1,t+' 상자 수 '+r.n);if(r.n!==1)continue;
   ok(r.closed,t+' 기본 접힘');ok(r.dts>=1&&r.dts===r.vis,t+' 넣은 값 '+r.dts+'/'+r.vis);ok(r.preOk,t+' 식');ok(r.follow,t+' 값 따라 바뀜');
   ok(r.sw<=r.cw+1&&r.right<=w+1,t+' '+w+' 넘침');ok(r.fs>=15,t+' 글자 '+r.fs);ok(r.sh>=44,t+' summary '+r.sh);
  }
  ok(errs.length===0,w+' pageerror '+errs.slice(0,2));await pg.close();
 }
 console.log('test-n13',pass+'/'+fail);await br.close();process.exit(fail?1:0)})();
