// test-m4: 마진 계산기 '이 값으로 이어서 계산'. 사용: node test-m4.js <사이트 폴더> (자체 서버 8834)
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const root=path.resolve(process.argv[2]||'.');let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.xml':'text/xml'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,u);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8834);
const B='http://localhost:8834';
(async()=>{const b=await chromium.launch();
 for(const w of [390,360,1280]){
  const pg=await b.newPage({viewport:{width:w,height:844}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(B+'/app/index.html?t=margin');await pg.waitForTimeout(300);
  await pg.fill('#m_p','35,000');await pg.fill('#m_c','14,000');await pg.waitForTimeout(100);
  const out=(await pg.textContent('#m_out')).replace(/[^0-9]/g,'');ok(out.length>0,w+' out');
  const hb=await pg.getAttribute('#m4_bep','href');ok(/^\/app\/index\.html\?t=bep&v=/.test(hb),w+' bep href '+hb);
  // 따라가면 값이 채워짐
  for(const [id,t,chk] of [['#m4_bep','bep',[['#b_u',Number(out).toLocaleString('ko-KR')]]],['#m4_cmp','cmp',[['#x_p','35,000'],['#x_c','14,000'],['#x_s','3,000'],['#x_a','6']]],['#m4_vat','vat',[['#v_a','35,000']]]]){
   const h=await pg.getAttribute(id,'href');const p2=await b.newPage({viewport:{width:w,height:844}});p2.on('pageerror',e=>errs.push(e.message));
   await p2.goto(B+h);await p2.waitForTimeout(250);
   ok(await p2.$eval('#'+t,e=>e.classList.contains('on')),w+' '+t+' tab on');
   for(const [sel,v] of chk){const got=await p2.inputValue(sel);ok(got===v,`${w} ${t} ${sel} ${got} vs ${v}`)}
   await p2.close();
  }
  // 손해면 손익분기 링크 숨김
  await pg.fill('#m_p','5,000');await pg.waitForTimeout(100);ok(await pg.$eval('#m4_bep',e=>e.hidden),w+' bep hidden on loss');
  ok(await pg.$eval('#m4_bep',e=>getComputedStyle(e).display==='none'),w+' bep display none');
  await pg.fill('#m_p','29,900');await pg.waitForTimeout(100);
  const sz=await pg.$$eval('.m4 a',a=>a.map(e=>[e.getBoundingClientRect().height,parseFloat(getComputedStyle(e).fontSize),e.scrollWidth<=e.clientWidth+1]));
  ok(sz.length===3&&sz.every(([h,f,nw])=>h>=44&&f>=16&&nw),w+' link size '+JSON.stringify(sz));
  ok(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),w+' no h-overflow');
  if(w===390){await pg.evaluate(()=>{const e=document.querySelector('.m4');window.scrollTo(0,e.getBoundingClientRect().top+scrollY-420)});await pg.waitForTimeout(150);await pg.screenshot({path:'/home/claude/m4/m4-390.png'})}
  ok(errs.length===0,w+' pageerror '+errs.join('|'));await pg.close();
 }
 // 계산기 쪽(iframe): /calc/... 링크 + target _top, 따라가면 받는 쪽 iframe에 값
 const pg=await b.newPage({viewport:{width:390,height:844}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(B+'/calc/margin/');await pg.waitForTimeout(600);
 const fr=pg.frames().find(f=>f.url().includes('/app/index.html'));ok(!!fr,'iframe');
 if(fr){const h=await fr.getAttribute('#m4_vat','href');ok(/^\/calc\/vat\/\?v=/.test(h),'embed vat href '+h);ok((await fr.getAttribute('#m4_vat','target'))==='_top','target _top');
  await fr.click('#m4_vat');await pg.waitForURL(/\/calc\/vat\/\?v=/);await pg.waitForTimeout(700);
  const f2=pg.frames().find(f=>f.url().includes('t=vat'));ok(!!f2,'vat iframe');if(f2)ok((await f2.inputValue('#v_a'))==='29,900','embed vat v_a '+(await f2.inputValue('#v_a')));
  const ttl=await pg.title();ok(/부가세/.test(ttl),'vat page title '+ttl);}
 ok(errs.length===0,'calc pageerror '+errs.join('|'));
 await b.close();srv.close();console.log(`test-m4 ${pass}/${pass+fail}`);process.exit(fail?1:0)})();
