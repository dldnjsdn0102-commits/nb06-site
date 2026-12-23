// node test-n31.js <baseURL> — n31 연장·야간·휴일수당 '출퇴근 시각으로 시간 채우기': 손계산 6종·오류 안내·한 달 모드→한 주 전환·결과 링크/입력 줄에 도우미 값 안 섞임·390/1280 넘침·글자 크기·버튼 44px·pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8765';
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
for(const w of [390,1280]){const ctx=await br.newContext({viewport:{width:w,height:900}});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
 await pg.goto(B+'/calc/overtime-pay/');await pg.waitForTimeout(700);const f=pg.frames().find(x=>x.url().includes('/app/index.html'));
 ok(await f.evaluate(()=>!document.getElementById('ov_tm').open),w+' 기본 접힘');
 await f.click('#ov_tm summary');await f.waitForTimeout(150);
 const fill=async(t1,t2,b,wd,hd)=>{await f.fill('[data-n31=t1]',t1);await f.fill('[data-n31=t2]',t2);await f.fill('[data-n31=b]',String(b));await f.fill('[data-n31=wd]',String(wd));await f.fill('[data-n31=hd]',String(hd));await f.click('#ov_tf');await f.waitForTimeout(150);
  return f.evaluate(()=>({e:ov_e.value,n:ov_n.value,d:ov_d.value,x:ov_x.value,note:ov_tn.textContent,bad:ov_tn.classList.contains('bad'),out:ov_out.textContent,p:document.querySelector('#ov_p [aria-pressed=true]').dataset.v}))};
 // 한 달 모드로 바꿔 두고 시작 → 채우면 한 주로
 await f.click('#ov_p button[data-v=m]');
 const C=[['09:00','20:00',60,5,0,[10,0,0,0]],['13:00','23:30',30,5,0,[10,7.5,0,0]],['22:00','07:00',60,5,0,[0,40,0,0]],['09:00','18:00',60,6,0,[8,0,0,0]],['09:00','21:00',60,5,1,[15,0,8,3]],['18:00','03:00',0,3,0,[3,15,0,0]]];
 for(const [a,b,c,d,e,x] of C){const r=await fill(a,b,c,d,e);const got=[+r.e,+r.n,+r.d,+r.x];ok(JSON.stringify(got)===JSON.stringify(x),w+' '+a+'~'+b+' 휴게'+c+' 평일'+d+' 휴일'+e+' → '+got+' (기대 '+x+')');ok(!r.bad&&r.note.length>20,'안내 '+r.note);ok(r.p==='w','한 주로 전환 '+r.p)}
 // 5번 경우 결과 금액 손계산: 시급 10,320 5인 이상 → 한 주 15×15,480 + 8×15,480 + 3×20,640 = 417,960 → 한 달 ROUNDDOWN(×365/84)
 const r5=await fill('09:00','21:00',60,5,1);ok(r5.out===Math.floor(417960*365/84).toLocaleString('ko-KR')+'원','금액 '+r5.out);
 const bad1=await fill('09:00','18:00',700,5,0);ok(bad1.bad&&/휴게/.test(bad1.note),'휴게 과다 안내');
 const bad2=await fill('09:00','18:00',60,6,2);ok(bad2.bad&&/1~7/.test(bad2.note),'일수 합계 안내');
 const bad3=await fill('','18:00',60,5,0);ok(bad3.bad,'시각 빈칸 안내');
 // 결과 링크·입력 줄에 도우미 값이 섞이지 않음
 await fill('09:00','21:00',60,5,1);
 const lk=await f.evaluate(()=>s1dec(s1link().split('v=')[1]));ok(!JSON.stringify(lk).includes('21:00')&&lk.i.ov_e==='15','링크 '+JSON.stringify(lk.i));
 const ii=await f.evaluate(()=>n28inputs(document.getElementById('ovt')));ok(!/출근|21:00/.test(ii),'입력 줄 '+ii);
 // 화면
 const m=await f.evaluate(()=>{const bx=document.getElementById('ov_tm');const R=[];for(const el of bx.querySelectorAll('input,button,summary,p,label')){const r=el.getBoundingClientRect();if(!r.width)continue;R.push({t:el.tagName,right:r.right,h:r.height,fs:parseFloat(getComputedStyle(el).fontSize)})}return {R,cw:document.documentElement.clientWidth,sw:document.documentElement.scrollWidth}});
 ok(m.sw<=m.cw,w+' 가로 넘침 '+m.sw+'>'+m.cw);ok(m.R.every(x=>x.right<=m.cw+1),w+' 상자 밖');ok(m.R.every(x=>x.fs>=15),w+' 글자 15px');ok(m.R.filter(x=>/INPUT|BUTTON|SUMMARY/.test(x.t)).every(x=>x.h>=44),w+' 누르는 곳 44px '+JSON.stringify(m.R.filter(x=>/INPUT|BUTTON|SUMMARY/.test(x.t)).map(x=>x.h)));
 await f.evaluate(()=>document.getElementById('ov_tm').scrollIntoView());await pg.waitForTimeout(200);await pg.screenshot({path:(process.env.SHOT||'.')+'/n31-'+w+'.png'});
 ok(errs.length===0,w+' pageerror '+errs.join('|'));await ctx.close()}
console.log('n31 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
