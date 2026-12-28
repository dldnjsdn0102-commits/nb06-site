// test-x1 — 사용: node test-x1.js <사이트 폴더>  ('자세히 풀어 보기' 고유 본문: 분량·중복·예시 숫자=app Calc·390/1280 넘침·pageerror)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path'),vm=require('vm');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const SL=['vat','roas','cost-ratio','break-even','discount','four-insurance','wage','severance-pay','income-tax','withholding-3-3','annual-leave','loan-payment','vat-payable','supply-price','target-price','volume-weight','unit-price','sales-target','inventory-turnover','card-fee','other-income','daily-worker-tax','overtime-pay','late-filing-penalty'];
// app Calc 직접 실행
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');const i0=app.indexOf('var Calc={'),j0=app.indexOf('\n};',i0);t(i0>=0&&j0>0,'app Calc 찾기');
const ctx={};vm.createContext(ctx);vm.runInContext(app.slice(i0,j0+3)+';this.Calc=Calc;',ctx);const C=ctx.Calc;
const W=n=>(n<0?'-':'')+Math.abs(Math.round(n)).toLocaleString('ko-KR')+'원';
const expect={vat:[W(C.vatFromTotal(33000).supply),W(C.vatFromSupply(1234567).vat),W(C.vatFromSupply(1234567).total)],
 roas:[Math.round(C.roas(300000,1200000))+'%',Math.round(C.roas(1000000,3500000))+'%',(Math.round(C.beRoas(35)*10)/10)+'%'],
 'cost-ratio':[W(C.markup(18000,30000,40).price),(Math.round(C.markup(4500,12900,40).markup*10)/10)+'%'],
 'break-even':[C.bep(800000,3200,0,30).be+'개',C.bep(4500000,6500,3000000,26).goal.toLocaleString('ko-KR')+'개',C.bep(4500000,7500,3000000,26).goal.toLocaleString('ko-KR')+'개'],
 'four-insurance':[W(C.ins(3000000,2026,0.9,1.05).emp),W(C.ins(3000000,2026,0.9,1.05).cost),W(C.ins(3000000,2027,0.9,1.05).emp),W(C.ins(8000000,2027,0.9,1.05).np)],
 wage:[W(C.wage(10700,40,2027).month),W(C.wage(10320,40,2026).month),W(C.wage(11000,20,2027).month),W(C.wage(11000,20,2027).minMonth),W(C.wage(11000,14,2027).month),W(C.wage(10700,15,2027).month)],
 'severance-pay':[W(C.sev('2024-03-01','2026-12-31',7500000,3000000,400000).pay),C.sev('2024-03-01','2026-12-31',7500000,3000000,400000).days.toLocaleString('ko-KR')+'일',W(C.sev('2025-11-01','2026-12-01',6300000,0,0).pay),W(C.sev('2016-12-01','2026-12-01',9000000,0,0).pay)],
 'income-tax':[W(C.itax(36000000,8000000,0).total),W(C.itax(80000000,20000000,700000).total),W(C.itax(80000000,20000000,700000).due),W(C.itax(100000000,0,0).total)],
 'withholding-3-3':[W(C.wht(1000000,3,'gross').net),W(C.wht(1000000,3,'net').gross),W(C.wht(330000,3,'gross').net),W(C.wht(1000000,2,'gross').net),W(C.wht(5000000,2,'gross').net)],
 'annual-leave':[C.leave('2026-03-02','2026-12-21',85600,5).days+'일',W(C.leave('2026-03-02','2026-12-21',85600,5).pay),C.leave('2022-03-02','2026-12-21',0,0).days+'일',C.leave('2005-01-03','2026-12-21',0,0).days+'일'],
 'loan-payment':[W(C.loan(30000000,5,36,'eq').first),W(C.loan(30000000,5,36,'eq').interest),W(C.loan(30000000,5,36,'pr').first),W(C.loan(30000000,5,36,'pr').last),W(C.loan(100000000,4.5,120,'eq').interest),W(C.loan(30000000,8,36,'eq').first),W(C.loan(30000000,5,60,'eq').interest)],
 'vat-payable':[W(C.vatDue(66000000,38500000).due),W(C.vatDue(66000000,38500000).out),W(-C.vatDue(22000000,33000000).due)+' 환급',W(C.vatDue(55000000,44000000).due)],
 'supply-price':[W(C.maxSupply(29900,3000,5.5,20).cost),W(C.maxSupply(29900,3000,5.5,20).costEx),W(C.maxSupply(19800,0,10.8,15).cost),W(C.margin(29900,19270,3000,5.5,true).profit),W(C.maxSupply(29900,3000,5.5,30).cost)],
 'target-price':[W(C.tprice(5000,12000,3000,5.5).price),W(C.tprice(5000,12000,3000,5.5).profit),W(C.tprice(3000,6000,3500,10.8).price),W(C.tprice(0,12000,3000,5.5).price),W(C.tprice(7000,12000,3000,5.5).price)],
 'volume-weight':[C.volWeight(40,30,30,3,6000).bill+'kg',C.volWeight(60,40,40,5,5000).vw+'kg',C.volWeight(30,20,10,4,6000).bill+'kg',C.volWeight(50,40,30,0,6000).vw+'kg'],
 'unit-price':[W(C.unitPrice(4980,6,7900,10,1).a),W(C.unitPrice(4980,6,7900,10,1).b),W(C.unitPrice(9900,1000,16900,1800,100).b),W(C.unitPrice(12900,500,21900,1000,100).b)],
 'sales-target':[C.goal(5000000,32000,1.5,250,30).orders+'건',C.goal(5000000,32000,1.5,250,30).visits.toLocaleString('ko-KR')+'명',W(C.goal(5000000,32000,1.5,250,30).ad),C.goal(5000000,32000,1.5,250,30).day+'명',C.goal(5000000,40000,1.5,250,30).visits.toLocaleString('ko-KR')+'명',W(C.goal(10000000,25000,3,300,30).ad)],
 'inventory-turnover':[W(C.turn(36000000,5000000,7000000,365).avg),(Math.round(C.turn(36000000,5000000,7000000,365).days*10)/10)+'일',(Math.round(C.turn(9000000,4000000,2000000,90).days*10)/10)+'일',(Math.round(C.turn(12000000,5000000,7000000,365).days*10)/10)+'일',(Math.round(C.turn(36000000,9000000,9000000,365).days*10)/10)+'일'],
 'card-fee':[W(C.card(15000000,0,40).credit),W(C.card(15000000,0,40).fee),W(C.card(15000000,0,40).year),W(C.card(33000000,1,30).check),W(C.card(33000000,1,30).fee),W(C.card(20000000,0,30).fee),W(C.card(20000000,3,30).year)],
 'daily-worker-tax':[W(C.dwt(200000,5,'gross',0,'1','once').it),W(C.dwt(200000,5,'gross',0,'1','once').lt),W(C.dwt(200000,5,'gross',0,'1','once').net),W(C.dwt(180000,5,'gross',0,'0','once').it),W(C.dwt(180000,5,'gross',0,'0','once').lt),W(C.dwt(250000,1,'gross',0,'1','once').it),W(C.dwt(250000,1,'gross',0,'1','once').ei),W(C.dwt(250000,1,'gross',0,'1','once').net),W(C.dwt(200000,1,'net',0,'1','once').day),W(C.dwt(200000,1,'net',0,'1','once').it),W(C.dwt(200000,1,'net',0,'1','once').ei),W(C.dwt(200000,1,'net',0,'0','once').day),W(C.dwt(300000,1,'gross',0,'0','daily').it),W(C.dwt(300000,1,'gross',0,'0','daily').lt),W(C.dwt(200000,1,'gross',0,'0','daily').lt)],
 'overtime-pay':[W(C.ovt(10320,5,0,0,0,'5','w').total),W(C.ovt(10320,5,0,0,0,'5','w').month),W(C.ovt(10320,5,0,0,0,'4','w').month),W(C.ovt(10320,0,40,0,0,'5','w').month),W(C.ovt(10320,5,1,0,0,'5','w').total),W(C.ovt(10320,0,0,8,2,'5','w').total),W(C.ovt(10700,1,0,0,0,'5','w').rate.ext),W(C.ovt(10700,0,0,0,1,'5','w').rate.holx)],
 'late-filing-penalty':[W(C.lpt(1e6,'2027-01-25','2027-02-04',0,'vat').total),W(C.lpt(1e6,'2027-01-25','2027-02-04',0,'vat').pay),W(C.lpt(1e6,'2027-01-25','2027-02-04',0,'vat').later),W(C.lpt(1e6,'2027-01-25','2027-03-06',0,'vat').total),W(C.lpt(3e6,'2027-05-31','2027-06-30',0,'inc').total),W(C.lpt(5e5,'2027-01-25','2027-08-25',0,'vat').total),W(C.lpt(5e5,'2027-05-31','2027-06-10',1e9,'inc').total),W(C.lpt(1e6,'2027-01-25','2027-02-25',0,'vat').total),W(C.lpt(1e6,'2027-01-25','2027-04-25',0,'vat').total),W(C.lpt(1e6,'2027-01-25','2027-05-05',0,'vat').total),W(C.lpt(1e6,'2027-01-25','2027-07-25',0,'vat').total),W(C.lpt(1e6,'2027-01-25','2027-08-25',0,'vat').total)],
 'other-income':[W(C.oth(1000000,'60','gross').net),W(C.oth(1000000,'60','gross').tax),W(C.oth(1000000,'60','net').gross),W(C.oth(300000,'60','gross').net),W(C.oth(130000,'60','gross').tax),W(C.oth(500000,'0','gross').net),W(C.oth(2000000,'real','gross',1500000).net),W(C.oth(200000,'60','gross').net),W(C.oth(3000000,'60','gross').tax)],
 discount:[W(C.discount(25000,20,0,9000,3000,5.5).after),W(C.discount(25000,20,0,9000,3000,5.5).before),C.discount(25000,20,0,9000,3000,5.5).mult.toFixed(2)+'배',W(C.discount(15900,0,2000,6000,3000,5.5).after)]};
const txt=h=>h.replace(/<[^>]+>/g,' ').replace(/&[a-z#0-9]+;/g,' ');
const sents={};
for(const s of SL){const h=fs.readFileSync(path.join(root,'calc',s,'index.html'),'utf8');const b=(h.match(/<!--x1-->([\s\S]*?)<!--\/x1-->/g)||[]);
 t(b.length===1,`${s} x1 블록 ${b.length}개`);if(!b.length)continue;const x=txt(b[0]);const n=x.replace(/\s/g,'').length;t(n>=2000,`${s} 고유 본문 ${n}자 < 2000`);
 console.log(`  ${s}: x1 ${n}자, 쪽 전체 ${txt(h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g,'')).replace(/\s/g,'').length}자`);
 for(const e of expect[s])t(x.includes(e),`${s} 예시 숫자 ${e} 없음(app Calc와 다름)`);
 t((h.match(/id="x1-css"/g)||[]).length===1,`${s} css 중복`);t(!/NaN|undefined|None/.test(x),`${s} NaN/undefined`);
 t(/참고용/.test(x),`${s} 참고용 표기`);
 for(const q of x.split(/(?<=[.?!])\s+/).map(z=>z.trim()).filter(z=>z.length>=40)){(sents[q]??=new Set()).add(s)}}
for(const [q,ss] of Object.entries(sents))t(ss.size===1,`같은 문장이 여러 쪽에: ${[...ss]} — ${q.slice(0,40)}`);
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');
 if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8819);
(async()=>{const b=await chromium.launch();
 for(const w of [390,1280]){const pg=await b.newPage({viewport:{width:w,height:900}});let errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
  for(const s of SL){errs=[];await pg.goto(`http://localhost:8819/calc/${s}/`,{waitUntil:'load'});await pg.waitForTimeout(300);
   const r=await pg.evaluate(()=>{const x=document.querySelector('.x1');const fs=[...x.querySelectorAll('p,li')].map(e=>parseFloat(getComputedStyle(e).fontSize));
    const over=[...x.querySelectorAll('*')].some(e=>e.getBoundingClientRect().right>innerWidth+1);return{ov:document.documentElement.scrollWidth>innerWidth+1,over,min:Math.min(...fs)}});
   t(!r.ov&&!r.over,`${s} ${w} 가로 넘침`);t(r.min>=14,`${s} ${w} 글씨 ${r.min}`);t(errs.length===0,`${s} ${w} pageerror ${errs}`);
   if(['vat','cost-ratio'].includes(s)){const el=await pg.$('.x1');await el.scrollIntoViewIfNeeded();await pg.screenshot({path:`/home/claude/x1/x1-${s}-${w}.png`,fullPage:false});
    const h3=await pg.$(s==='cost-ratio'?'.x1 table':'.x1 h3');await h3.scrollIntoViewIfNeeded();await pg.evaluate(()=>scrollBy(0,-60));await pg.screenshot({path:`/home/claude/x1/x1-${s}-${w}b.png`})}}
  await pg.close()}
 console.log(`test-x1: 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
