// test-m3: 마진 계산기 스마트스토어 요율 불러오기. 사용: node test-m3.js <사이트 폴더>  (자체 서버 8830)
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const root=path.resolve(process.argv[2]||'.');let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.xml':'text/xml','.json':'application/json'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,u);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8830);
const G={y:1.77,m1:2.33,m2:2.48,m3:2.73,g:3.3},I={ss:2.73,ssm:0.91,bs:3.64,bsm:1.82};
(async()=>{const b=await chromium.launch();
 for(const w of [390,360,1280]){
  const pg=await b.newPage({viewport:{width:w,height:844}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('http://localhost:8830/app/index.html?t=margin');await pg.waitForTimeout(300);
  ok(await pg.$eval('#m_ssbox',e=>e.hidden),w+' box hidden at start');
  ok((await pg.inputValue('#m_f'))==='6',w+' default 6 kept');
  await pg.selectOption('#m_mk','ss');
  ok(!(await pg.$eval('#m_ssbox',e=>e.hidden)),w+' box shown');
  for(const g in G)for(const i in I){
   await pg.selectOption('#m_ssg',g);await pg.selectOption('#m_ssi',i);
   const exp=String(Math.round(Math.round((G[g]+I[i])*100)/100*110)/100);
   const v=await pg.inputValue('#m_f');ok(v===exp,`${w} ${g}/${i} ${v} vs ${exp}`);
   const out=await pg.textContent('#m_out');
   const p2=await b.newPage();await p2.goto('http://localhost:8830/app/index.html?t=margin');await p2.fill('#m_f',exp);await p2.waitForTimeout(50);
   const out2=await p2.textContent('#m_out');await p2.close();ok(out===out2,`${w} ${g}/${i} result ${out} vs manual ${out2}`);
   if(w!==390)break;
  }
  const note=await pg.textContent('#m_ssn');ok(/확인일 2026-12-24/.test(note)&&/참고용/.test(note)&&/× 1.1/.test(note),w+' note');
  ok(await pg.$eval('#m_ssn a',a=>a.href.startsWith('https://sell.smartstore.naver.com')),w+' source link');
  // 직접 입력하면 '직접 입력'으로 돌아감
  await pg.fill('#m_f','7.5');ok((await pg.inputValue('#m_mk'))==='',w+' manual resets select');ok(await pg.$eval('#m_ssbox',e=>e.hidden),w+' box hidden after manual');
  // 크기: select 높이·글씨·가로 넘침
  await pg.selectOption('#m_mk','ss');
  const sz=await pg.$$eval('.m3 select',a=>a.map(e=>[e.getBoundingClientRect().height,parseFloat(getComputedStyle(e).fontSize)]));
  ok(sz.every(([h,f])=>h>=44&&f>=16),w+' select 44px/16px '+JSON.stringify(sz));
  ok(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),w+' no h-overflow');
  if(w===390){await pg.selectOption('#m_ssg','y');await pg.selectOption('#m_ssi','ss');await pg.locator('#m_mk').scrollIntoViewIfNeeded();await pg.screenshot({path:'/home/claude/m3/m3-390.png'})}
  ok(errs.length===0,w+' pageerror '+errs.join('|'));await pg.close();
 }
 // 결과 링크(s1)로 열면 고른 등급·유입과 상자 복원
 {const pg=await b.newPage({viewport:{width:390,height:844}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('http://localhost:8830/app/index.html?t=margin');await pg.selectOption('#m_mk','ss');await pg.selectOption('#m_ssg','g');await pg.selectOption('#m_ssi','bs');
  const link=await pg.evaluate(()=>s1link());const u=link.replace('https://delocalc.com','http://localhost:8830');
  const p2=await b.newPage({viewport:{width:390,height:844}});p2.on('pageerror',e=>errs.push(e.message));await p2.goto(u);await p2.waitForTimeout(300);
  ok((await p2.inputValue('#m_f'))==='7.63','s1 restore f 7.63 got '+(await p2.inputValue('#m_f')));
  ok((await p2.inputValue('#m_ssg'))==='g'&&(await p2.inputValue('#m_ssi'))==='bs','s1 restore selects');
  ok(!(await p2.$eval('#m_ssbox',e=>e.hidden)),'s1 restore box shown');ok(/7\.63%/.test(await p2.textContent('#m_ssn')),'s1 restore note');
  ok(errs.length===0,'s1 pageerror '+errs.join('|'));await pg.close();await p2.close();}
 // 계산기 쪽(iframe) 확인
 const pg=await b.newPage({viewport:{width:390,height:844}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8830/calc/margin/');await pg.waitForTimeout(600);
 const fr=pg.frames().find(f=>f.url().includes('/app/index.html'));ok(!!fr,'iframe');
 if(fr){await fr.selectOption('#m_mk','ss');ok((await fr.inputValue('#m_f'))==='4.95','iframe fill 4.95');}
 ok(errs.length===0,'calc page pageerror '+errs.join('|'));
 await b.close();srv.close();console.log(`test-m3 ${pass}/${pass+fail}`);process.exit(fail?1:0)})();
