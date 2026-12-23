// node test-n32.js <baseURL> — n32 연장수당 '시급/월급(통상임금)': 시급 모드 기본값 그대로(336,321)·월급 2,500,000 손계산(÷209)·칸 이름·엑셀 식 첫 줄·결과 링크 복원·390/1280 넘침·pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8765';
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
for(const w of [390,1280]){const ctx=await br.newContext({viewport:{width:w,height:900}});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/calc/overtime-pay/');await pg.waitForTimeout(700);const f=pg.frames().find(x=>x.url().includes('/app/index.html'));
 ok(await f.textContent('#ov_out')==='336,321원',w+' 시급 기본 '+await f.textContent('#ov_out'));
 await f.click('#ov_u button[data-v=m]');await f.fill('#ov_h','2,500,000');await f.waitForTimeout(150);
 const H=2500000/209,wk=Math.floor(H*5*1.5+1e-6),exp=Math.floor(H*5*1.5*365/84+1e-6);
 await f.evaluate(()=>{const d=document.querySelector('#ovt details.n13');d.open=true});await f.waitForTimeout(200);const r=await f.evaluate(()=>({out:ov_out.textContent,rows:ov_rows.innerText,lab:ov_hl.firstChild.nodeValue,cp:(document.querySelector('#ovt details.n13 pre')||{textContent:''}).textContent.split('\n')[0]}));
 ok(r.out===exp.toLocaleString('ko-KR')+'원',w+' 월급 금액 '+r.out+' 기대 '+exp);ok(r.rows.includes('월 통상임금')&&r.rows.includes('11,962원')&&r.rows.includes(wk.toLocaleString('ko-KR')+'원'),'행 '+r.rows.slice(0,120));
 ok(r.lab==='월 통상임금','칸 이름 '+r.lab);ok(r.cp==='시급: =월통상임금/209','엑셀 '+r.cp);
 const link=await f.evaluate(()=>s1link());const p2=await ctx.newPage();p2.on('pageerror',e=>errs.push(String(e)));await p2.goto(link.replace('https://delocalc.com',B));await p2.waitForTimeout(700);
 const f2=p2.frames().find(x=>x.url().includes('/app/index.html'))||p2.mainFrame();ok(await f2.textContent('#ov_out')===r.out,'링크 복원 '+await f2.textContent('#ov_out'));
 ok(await f2.evaluate(()=>document.querySelector('#ov_u [aria-pressed=true]').dataset.v)==='m','선택 복원');await p2.close();
 await f.click('#ov_u button[data-v=h]');await f.fill('#ov_h','10,320');await f.waitForTimeout(100);ok(await f.textContent('#ov_out')==='336,321원','시급으로 되돌림');
 ok(await f.evaluate(()=>ov_hl.firstChild.nodeValue)==='시급 (통상시급)','칸 이름 되돌림');
 const m=await f.evaluate(()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,h:Math.min(...[...document.querySelectorAll('#ov_u button')].map(b=>b.getBoundingClientRect().height))}));ok(m.sw<=m.cw,w+' 넘침');ok(m.h>=44,w+' 버튼 '+m.h);
 ok(errs.length===0,w+' pageerror '+errs.join('|'));await ctx.close()}
console.log('n32 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
