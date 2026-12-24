// node test-n39.js <baseURL> — n39 관점 ⑩ 대출 상환: 만기일시·거치 기간·회차별 상환표
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const pg0=await br.newPage();await pg0.goto(B+'/app/index.html#loan');await pg0.waitForTimeout(300);
const r=await pg0.evaluate(()=>{const C=Calc,o={};
 // 예전 값(거치 0) 그대로: 1,000만·5%·36개월 원리금균등 299,709 / 총이자 789,523, 원금균등 첫 달 319,444 / 총이자 770,833
 o.eq=C.loan(10000000,5,36,'eq');o.pr=C.loan(10000000,5,36,'pr');o.bl=C.loan(10000000,5,36,'bl');
 o.g=C.loan(10000000,5,36,'eq',6);o.gp=C.loan(10000000,5,36,'pr',6);o.gbad=C.loan(10000000,5,36,'eq',36);o.blg=C.loan(10000000,5,36,'bl',6);
 o.pmt30=Math.round(10000000*(5/1200)/(1-Math.pow(1+5/1200,-30)));
 const S=(t,g)=>{const R=C.loanSchedule(10000000,5,36,t,g);return{n:R.length,p:Math.round(R.reduce((a,x)=>a+x[2],0)),i:Math.round(R.reduce((a,x)=>a+x[3],0)),end:Math.round(R[R.length-1][4]),r1:R[0].map(Math.round),r7:R[6].map(Math.round),neg:R.some(x=>x[2]<0||x[4]<0)}};
 o.S=S;o.s={eq:S('eq',0),pr:S('pr',0),bl:S('bl',0),g:S('eq',6),gp:S('pr',6)};
 // 무작위 300회: 거치 0이면 예전 식과 같음, 상환표 원금 합=대출금, 이자 합 ≈ 총이자(±회차 수 원)
 let bad=0;for(let k=0;k<300;k++){const P=1e6+Math.floor(Math.random()*5e8),rp=Math.floor(Math.random()*150)/10,n=1+Math.floor(Math.random()*360),t=['eq','pr','bl'][k%3],g=t==='bl'?0:Math.floor(Math.random()*Math.min(n,24));
  const L=C.loan(P,rp,n,t,g);if(g>=n&&t!=='bl'){if(L!==null&&g>0)bad++;continue}const R=C.loanSchedule(P,rp,n,t,g);const sp=R.reduce((a,x)=>a+x[2],0),si=R.reduce((a,x)=>a+x[3],0);
  if(R.length!==n||Math.abs(sp-P)>0.5||Math.abs(si-L.interest)>1||R.some(x=>x[2]<-0.5||x[4]<-0.5))bad++;
  if(g===0&&t!=='bl'){const O=C._loan0(P,rp,n,t);if(O.first!==L.first||O.interest!==L.interest)bad++}}
 o.bad=bad;return o});
ok(r.eq.first===299709&&r.eq.interest===789523,'eq 예전 값 '+JSON.stringify(r.eq));ok(r.pr.first===319444&&r.pr.interest===770833,'pr 예전 값');
ok(r.bl.first===41667&&r.bl.interest===1500000&&r.bl.last===10041667&&r.bl.total===11500000,'만기일시 손계산 '+JSON.stringify(r.bl));
ok(r.g.grace===41667&&r.g.first===r.pmt30&&r.g.g===6,'거치 6 원리금 '+JSON.stringify(r.g)+' pmt30 '+r.pmt30);
ok(Math.abs(r.g.interest-(250000+(r.pmt30*30-10000000)))<=30,'거치 총이자');
ok(r.gp.first===Math.round(10000000/30+10000000*5/1200)&&r.gp.interest===Math.round(250000+10000000*5/1200*31/2),'거치 6 원금균등 '+JSON.stringify(r.gp));
ok(r.gbad===null,'거치≥기간 null');ok(r.blg.g===0&&r.blg.interest===1500000,'만기일시는 거치 무시');
for(const k in r.s){const s=r.s[k];ok(s.n===36&&s.p===10000000&&s.end===0&&!s.neg,'상환표 '+k+' '+JSON.stringify(s))}
ok(r.s.g.r1[2]===0&&r.s.g.r1[3]===41667&&r.s.g.r7[2]>0,'거치 상환표 1회차 이자만·7회차부터 원금');
ok(r.s.bl.r1[1]===41667,'만기일시 1회차');ok(r.bad===0,'무작위 300회 불일치 '+r.bad);
await pg0.close();
for(const w of [390,1280]){const pg=await br.newPage({viewport:{width:w,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/calc/loan-payment/');await pg.waitForTimeout(800);const f=pg.frameLocator('iframe').first();const fr=pg.frames().find(x=>/app\//.test(x.url()));
 ok(!!fr,w+' iframe');
 await fr.fill('#ln_g','6');await fr.dispatchEvent('#ln_g','input');await pg.waitForTimeout(200);
 let t=await fr.evaluate(()=>({k:ln_k.textContent,o:ln_out.textContent,c:ln_cap.textContent}));
 ok(/6개월 거치 뒤/.test(t.k)&&/이자만 매달 41,667원/.test(t.c),w+' 거치 표시 '+JSON.stringify(t));
 await fr.click('#ln_schd summary');await pg.waitForTimeout(200);
 let s=await fr.evaluate(()=>({rows:document.querySelectorAll('#ln_sch tbody tr').length,foot:document.querySelector('#ln_sch tfoot').textContent,ov:document.documentElement.scrollWidth<=innerWidth+1,box:document.getElementById('ln_sch').scrollWidth<=document.getElementById('ln_sch').clientWidth+1}));
 ok(s.rows===36&&/10,000,000/.test(s.foot),w+' 상환표 '+JSON.stringify(s));ok(s.ov,w+' 가로 넘침');ok(s.box||w===390,w+' 표 가로 스크롤');
 await fr.locator('#ln_schd').scrollIntoViewIfNeeded();await pg.screenshot({path:(process.env.SHOT||'/tmp')+'/n39-sch-'+w+'.png'});
 await fr.click('#ln_t [data-v=bl]');await pg.waitForTimeout(200);
 t=await fr.evaluate(()=>({k:ln_k.textContent,o:ln_out.textContent,c:ln_cap.textContent,gh:ln_g.offsetParent===null,lh:ln_gl.offsetParent===null,rows:document.querySelectorAll('#ln_sch tbody tr').length,cp:window.n13copies.ln}));
 ok(t.k==='매달 내는 이자'&&t.o==='41,667원'&&/10,041,667원/.test(t.c),w+' 만기일시 '+JSON.stringify(t));ok(t.gh&&t.lh,w+' 만기일시면 거치 칸 숨김');ok(t.rows===36,w+' 만기일시 표');ok(/월 이자/.test(t.cp),w+' 엑셀 식');
 await fr.click('#ln_t [data-v=eq]');await fr.fill('#ln_g','36');await fr.dispatchEvent('#ln_g','input');await pg.waitForTimeout(200);
 t=await fr.evaluate(()=>ln_cap.textContent);ok(/거치 기간은 전체 기간보다 짧아야/.test(t),w+' 거치≥기간 안내 '+t);
 // 공유 링크 복원: 원금균등 + 거치 6
 await fr.click('#ln_t [data-v=pr]');await fr.fill('#ln_g','6');await fr.dispatchEvent('#ln_g','input');await pg.waitForTimeout(150);
 const link=await fr.evaluate(()=>s1link());const pg2=await br.newPage({viewport:{width:w,height:900}});pg2.on('pageerror',e=>errs.push(String(e)));
 await pg2.goto(link.replace('https://delocalc.com',B));await pg2.waitForTimeout(900);const fr2=pg2.frames().find(x=>/app\//.test(x.url()))||pg2.mainFrame();
 t=await fr2.evaluate(()=>({g:ln_g.value,k:ln_k.textContent,o:ln_out.textContent}));ok(t.g==='6'&&/6개월 거치 뒤 첫 달/.test(t.k)&&t.o==='375,000원',w+' 공유 복원 '+JSON.stringify(t));await pg2.close();
 ok(errs.length===0,w+' pageerror '+errs.join('|'));await pg.close()}
console.log('n39 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
