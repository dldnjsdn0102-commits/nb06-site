// node test-n17.js <baseURL> — 카드 769 부가세 '여러 금액 한 번에 나누기'
// 손계산 대조(합계·공급가 기준), 끝수 차이, 못 읽은 줄, 탭 줄, 비우면 1건 그대로, 결과 링크 복원, 근거 상자 'N줄', 계산기 쪽(iframe) 동작, 390·1280 넘침 0, pageerror 0
const {chromium}=require('playwright');
const B=process.argv[2]||'http://localhost:8765';
(async()=>{const br=await chromium.launch();let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
 const W=n=>n.toLocaleString('ko-KR')+'원';
 for(const w of [390,1280]){
  const pg=await br.newPage({viewport:{width:w,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
  await pg.goto(B+'/app/index.html?t=vat');await pg.waitForTimeout(200);
  // 기본: 접힘, 1건 그대로
  ok(await pg.$eval('#v_md',d=>!d.open),'기본 접힘');
  ok(await pg.textContent('#v_out')===W(10000),'1건 기본 10,000원');
  ok(await pg.$eval('#v_mo',e=>e.hidden),'표 숨김');
  await pg.click('#v_md summary');
  // 합계 기준: 10,001 / 10,001 / 10,001 → 건별 공급가 9,092×3=27,276 부가세 909×3=2,727 ; 한 번에 30,003 → 27,275, 2,728 → 차이 -1
  await pg.fill('#v_list','10,001\n10001원\n\n1만 1\n메모\n');await pg.waitForTimeout(100);
  ok(await pg.textContent('#v_out')===W(2727),'건별 부가세 2,727 '+await pg.textContent('#v_out'));
  const rows=await pg.innerText('#v_rows');
  ok(rows.includes('27,276')&&rows.includes('30,003')&&rows.includes('2,728')&&/-1원|−1원/.test(rows),'합계 줄 '+rows.replace(/\n/g,' '));
  ok(await pg.textContent('#vat .out .cap')==='부가세 합계(3건)','cap');
  const mn=await pg.textContent('#v_mn');ok(mn.includes('1원 차이')&&mn.includes('1개는 뺐습니다'),'안내 '+mn);
  ok(await pg.$$eval('#v_ml li',l=>l.length)===3,'표 3줄');
  ok(!(await pg.$eval('#v_mo',e=>e.hidden)),'표 보임');
  // 공급가 기준 + 탭 줄(이름\t금액): 12,345→1,234 / 9,999→999 ; 한 번에 22,344→2,234 → 차이 -1
  await pg.click('#v_mode [data-v=supply]');
  await pg.fill('#v_list','상품A\t12,345\n상품B\t9,999');await pg.waitForTimeout(100);
  ok(await pg.textContent('#v_out')===W(2233),'공급가 건별 2,233 '+await pg.textContent('#v_out'));
  const r2=await pg.innerText('#v_rows');ok(r2.includes('24,577')&&r2.includes('2,234'),'공급가 합계 '+r2.replace(/\n/g,' '));
  const cp=await pg.evaluate(()=>window.n13copies.v);ok(cp.includes('ROUNDDOWN(A2*0.1,0)')&&cp.includes('SUM'),'수식 '+cp);
  ok(await pg.evaluate(()=>window.n17tsv.split('\n').length)===3&&await pg.evaluate(()=>window.n17tsv.includes('12345\t12345\t1234\t13579')),'tsv');
  // 근거 상자
  await pg.click('#vat details.n13 summary');await pg.waitForTimeout(120);
  const dl=await pg.innerText('#vat details.n13 dl');ok(dl.includes('2줄'),'근거 N줄 '+dl.replace(/\n/g,' '));
  // 결과 링크 복원
  const link=await pg.evaluate(()=>s1link());const u=link.replace('https://delocalc.com',B);
  const p2=await br.newPage({viewport:{width:w,height:900}});p2.on('pageerror',e=>errs.push(String(e)));await p2.goto(u);await p2.waitForTimeout(250);
  ok(await p2.textContent('#v_out')===W(2233)&&await p2.$eval('#v_md',d=>d.open),'링크 복원 '+await p2.textContent('#v_out'));await p2.close();
  // 비우면 1건
  await pg.fill('#v_list','');await pg.waitForTimeout(100);ok(await pg.textContent('#vat .out .cap')==='부가세(세액)'&&await pg.$eval('#v_mo',e=>e.hidden),'비우면 1건');
  // 접으면 1건
  await pg.fill('#v_list','110000');await pg.click('#v_md summary');await pg.waitForTimeout(100);ok(await pg.$eval('#v_mo',e=>e.hidden),'접으면 1건');
  // 넘침·글자
  await pg.click('#v_md summary');const lines=Array.from({length:30},(_,i)=>String(1234567+i*777)).join('\n');await pg.fill('#v_list',lines);await pg.waitForTimeout(100);
  const m=await pg.evaluate(()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,ta:parseFloat(getComputedStyle(document.getElementById('v_list')).fontSize),li:parseFloat(getComputedStyle(document.querySelector('#v_ml li')).fontSize),sum:document.querySelector('#v_md summary').getBoundingClientRect().height}));
  ok(m.sw<=m.cw+1,w+' 넘침 '+m.sw);ok(m.ta>=16,'textarea 글자 '+m.ta);ok(m.li>=15,'표 글자');ok(m.sum>=44,'summary '+m.sum);ok(await pg.$$eval('#v_ml > li',l=>l.length)===11&&await pg.$$eval('#v_ml li.n17m ol li',l=>l.length)===20,'10건+나머지 20건 접힘');
  await pg.screenshot({path:'/tmp/claude-0/n17-'+w+'.png',fullPage:true});
  // 계산기 쪽(iframe)
  const p3=await br.newPage({viewport:{width:w,height:900}});p3.on('pageerror',e=>errs.push(String(e)));await p3.goto(B+'/calc/vat/');await p3.waitForTimeout(500);
  const fr=p3.frames().find(f=>/app\/index\.html/.test(f.url()));ok(!!fr,'iframe');
  if(fr){await fr.click('#v_md summary');await fr.fill('#v_list','22,000\n33,000');await p3.waitForTimeout(150);ok(await fr.textContent('#v_out')===W(5000),'iframe 5,000');await fr.fill('#v_list',Array.from({length:12},(_,i)=>String(10000+i)).join('\n'));await p3.waitForTimeout(600);const sc=await p3.evaluate(()=>{const f=document.querySelector('iframe.calc');const d=f.contentDocument;return d.documentElement.scrollHeight-d.defaultView.innerHeight});ok(sc<=4,'iframe 이중 스크롤 '+sc);}
  await p3.close();
  ok(errs.length===0,w+' pageerror '+errs.slice(0,2));await pg.close();
 }
 console.log('test-n17',pass+'/'+fail);await br.close();process.exit(fail?1:0)})();
