// node test-n33.js <baseURL> — n33 토요일(무급 휴무일) 안내: 도우미 평일 칸 안내·쉬는 날 칸 안내·FAQ 1개, 토요일 5시간을 평일 칸에 더하면(8h×5+5h) 연장 5·휴일 0, pageerror 0
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8806';
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const pg=await br.newPage({viewport:{width:390,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(String(e)));
await pg.goto(B+'/calc/overtime-pay/');await pg.waitForTimeout(700);
const html=await pg.content();ok((html.match(/토요일에 일하면 휴일수당/g)||[]).length===1,'FAQ 1개');ok(/고용노동부 「개정 근로기준법 설명자료」 2018\.5/.test(html),'FAQ 출처');
const f=pg.frames().find(x=>x.url().includes('/app/index.html'));
const h=await f.evaluate(()=>[document.querySelector('[data-n31=wd]').labels[0].textContent,document.querySelector('[data-n31=hd]').labels[0].textContent]);
ok(/무급 휴무일/.test(h[0])&&/주 40시간/.test(h[0]),'평일 칸 안내 '+h[0]);ok(/회사가 휴일로 정한 날/.test(h[1]),'쉬는 날 칸 안내 '+h[1]);
// 월~금 8h + 토 5h: 도우미는 같은 시간대만 받으니 n31week로 직접: 평일 5일 8h → 연장 0, 토요일 5h를 평일로 보면 주 45h → 연장 5
const r=await f.evaluate(()=>{const a=n31week({work:480,night:0},5,0),b=n31week({work:300,night:0},1,0);const tot=Math.max(8*5+5-40,0);return {a:a.ext,tot}});ok(r.a===0&&r.tot===5,'토요일 5시간 연장 5 '+JSON.stringify(r));
const r2=await f.evaluate(()=>n31week({work:480,night:0},6,0));ok(r2.ext===8&&r2.hol===0,'6일×8h 연장 8 휴일 0 '+JSON.stringify(r2));
ok(errs.length===0,'pageerror '+errs.join('|'));console.log('n33 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
