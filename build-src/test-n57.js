// node build-src/test-n57.js <사이트폴더> — n57 수정신고(적게 신고함) 모드: 계산식 경계·화면·공유 링크·기존 모드 그대로
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');const PORT=8857;
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u.endsWith('/'))u+='index.html';const f=path.join(root,u);
 fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':f.endsWith('.js')?'text/javascript':f.endsWith('.css')?'text/css':'application/octet-stream'});r.end(b)})}).listen(PORT);
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
 const ctx=await br.newContext({viewport:{width:390,height:844}});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 const B='http://localhost:'+PORT;await pg.goto(B+'/app/index.html?t=lpt');await pg.waitForTimeout(400);
 const C=(a)=>pg.evaluate(a=>Calc.lpt(...a),a);
 // 경계: 기한 2027-01-25 → 1개월 2/25, 3개월 4/25, 6개월 7/25, 1년 2028-01-25, 1년6개월 2028-07-25, 2년 2029-01-25
 const cases=[['2027-02-25',0.9],['2027-02-26',0.75],['2027-04-25',0.75],['2027-04-26',0.5],['2027-07-25',0.5],['2027-07-26',0.3],['2028-01-25',0.3],['2028-01-26',0.2],['2028-07-25',0.2],['2028-07-26',0.1],['2029-01-25',0.1],['2029-01-26',0]];
 for(const [f,r] of cases){const o=await C([1000000,'2027-01-25',f,0,'vat','uf']);const days=Math.round((Date.parse(f)-Date.parse('2027-01-25'))/864e5);
  const nf=Math.floor(100000*(1-r)+1e-6),lp=Math.floor(1000000*(days-1)*22/100000+1e-6);
  ok(o.red===r,'red '+f+' '+o.red+'≠'+r);ok(o.base===100000,'base '+f);ok(o.nf===nf,'nf '+f+' '+o.nf+'≠'+nf);ok(o.lp===lp,'lp '+f);ok(o.total===nf+lp,'total '+f)}
 // 기본 예시: 100만 원, 2/4 → 10,000 + 1,980 = 11,980
 let o=await C([1000000,'2027-01-25','2027-02-04',0,'vat','uf']);ok(o.total===11980&&o.nf===10000&&o.lp===1980,'예시 11,980 '+o.total);
 // 월말 경계(민법 160조): 기한 2027-05-31 → 1개월 6/30
 o=await C([500000,'2027-05-31','2027-06-30',0,'inc','uf']);ok(o.red===0.9&&o.m1==='2027-06-30','5/31 1개월 '+o.m1);
 o=await C([500000,'2027-05-31','2027-07-01',0,'inc','uf']);ok(o.red===0.75,'7/1 75%');
 // 수정신고는 수입금액 무시
 o=await C([1000000,'2027-05-31','2027-06-10',900000000,'inc','uf']);ok(o.base===100000&&!o.useRev,'uf 수입금액 무시');
 // 기존 모드 그대로(인자 없음·nf): 102,200→101,980 예시
 o=await C([1000000,'2027-01-25','2027-02-04',0,'vat']);const o2=await C([1000000,'2027-01-25','2027-02-04',0,'vat','nf']);
 ok(o.total===101980&&o2.total===101980,'기존 무신고 101,980 '+o.total+'/'+o2.total);
 o=await C([1000000,'2027-05-31','2027-06-10',900000000,'inc']);ok(o.useRev&&o.base===630000,'기존 수입금액 0.07%');
 // 기한 안
 o=await C([1000000,'2027-01-25','2027-01-25',0,'vat','uf']);ok(!o.late&&o.total===0,'기한 안 0');
 // 화면: 기본은 신고 안 함, 버튼 누르면 라벨·결과 바뀜
 ok(await pg.$eval('#lp_out',e=>e.textContent)==='101,980원','화면 기본 101,980원 '+await pg.$eval('#lp_out',e=>e.textContent));
 await pg.click('#lp_m button[data-v=uf]');await pg.waitForTimeout(150);
 ok(await pg.$eval('#lp_out',e=>e.textContent)==='11,980원','화면 수정신고 11,980원');
 ok(await pg.$eval('#lp_tl',e=>e.textContent)==='더 내야 할 세금','라벨');ok(await pg.$eval('#lp_r',e=>e.offsetParent===null),'수입금액 칸 숨김');
 const rows=await pg.$eval('#lp_rows',e=>e.innerText);ok(/과소신고가산세 \(10%\)/.test(rows)&&/수정신고 감면 \(90%\)/.test(rows)&&/2027-02-25/.test(rows),'줄 '+rows.replace(/\n/g,' / '));
 const cp=await pg.evaluate(()=>window.n13copies.lp);ok(/0\.9,IF/.test(cp)&&/더낼세금\*0\.1/.test(cp)&&/과소신고가산세\+납부지연/.test(cp),'엑셀 식');
 // 글씨 16px 이상·버튼 44px·넘침
 const chk=await pg.evaluate(()=>{const b=[...document.querySelectorAll('#lp_m button')].map(x=>x.getBoundingClientRect().height);return{b:Math.min(...b),ow:document.documentElement.scrollWidth}});
 ok(chk.b>=44,'버튼 높이 '+chk.b);ok(chk.ow<=390,'넘침 '+chk.ow);
 await pg.screenshot({path:'/home/claude/w/n57-390.png',fullPage:false});
 // 공유 링크 복원
 const link=await pg.evaluate(()=>s1link());const p2=await ctx.newPage();p2.on('pageerror',e=>errs.push(String(e)));await p2.goto(link.replace('https://delocalc.com',B));await p2.waitForTimeout(300);
 ok(await p2.$eval('#lp_out',e=>e.textContent)==='11,980원','공유 링크 복원');
 // 옛 링크(lpm 없음) → 신고 안 함
 await pg.click('#lp_m button[data-v=nf]');await pg.waitForTimeout(150);const old=await pg.evaluate(()=>s1link());const p3=await ctx.newPage();await p3.goto(old.replace('https://delocalc.com',B));await p3.waitForTimeout(300);ok(await p3.$eval('#lp_out',e=>e.textContent)==='101,980원','신고 안 함 링크');
 // 계산기 쪽(iframe) 열림
 const p4=await ctx.newPage();p4.on('pageerror',e=>errs.push(String(e)));await p4.goto(B+'/calc/late-filing-penalty/');await p4.waitForTimeout(800);
 await p4.screenshot({path:'/home/claude/w/n57-calc-390.png',fullPage:false});
 ok(errs.length===0,'pageerror '+errs.join(';'));
 console.log('test-n57',pass+'/'+fail);await br.close();srv.close();process.exit(fail?1:0)})();
