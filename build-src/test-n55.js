// test-n55 — 사용: node test-n55.js <사이트 폴더>  (patch-n55: 납부지연가산세 날수 — 2026-07-01 시행 개정 '납부일 전날까지')
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path'),cp=require('child_process');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8862);
const rd=p=>fs.readFileSync(path.join(root,p),'utf8');const page=rd('calc/late-filing-penalty/index.html');
t(!page.includes('납부일까지)')||page.includes('그 전 납부는 납부일까지'),'출처 줄 개정 문구');
t(page.includes('납부일의 전날까지')&&page.includes('2026년 7월 1일 시행'),'계산식 단락');
for(const old of ['102,200','148,800','319,800','123,320','351,100','106,820','159,800','182,000','199,820','246,640']) t(!page.includes(old),'옛 숫자 '+old);
t(rd('updates/index.html').includes('납부지연가산세 날수를 납부한 날까지'),'고친 기록');
t(rd('sources/index.html').includes('납부일 전날까지, 2026-07-01 시행 개정'),'기준·출처');
t(/바뀐 파일 0/.test(cp.execFileSync('python3',[path.join(__dirname,'patch-n55.py'),root]).toString()),'멱등');
(async()=>{const b=await chromium.launch();const errs=[];const p=await b.newPage({viewport:{width:390,height:844}});p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://localhost:8862/app/index.html');await p.waitForFunction(()=>typeof Calc==='object');
 const c=await p.evaluate(()=>{const L=Calc.lpt;return{one:L(1e6,'2027-01-25','2027-01-26',0,'vat'),two:L(1e6,'2027-01-25','2027-01-27',0,'vat'),
  old:L(1e6,'2026-05-31','2026-06-10',0,'inc'),old30:L(1e6,'2026-05-31','2026-06-30',0,'inc'),span:L(1e6,'2026-06-25','2026-07-01',0,'vat'),j1:L(1e6,'2026-07-01','2026-07-11',0,'vat'),ex:L(1e6,'2027-01-25','2027-02-04',0,'vat')}});
 t(c.one.ld===0&&c.one.lp===0&&c.one.days===1&&c.one.total===100000,'다음 날 납부: 납부지연 0일 '+JSON.stringify(c.one));
 t(c.two.ld===1&&c.two.lp===220,'이틀 뒤: 1일 220원');
 t(c.old.ld===10&&c.old.lp===2200&&!c.old.span,'2026-06-10 납부(개정 전): 납부일 포함 10일');
 t(c.old30.ld===30&&c.old30.lp===6600,'2026-06-30 납부: 종전');
 t(c.span.span&&c.span.ld===5&&c.span.days===6,'6/25→7/1 걸침 표시 '+JSON.stringify(c.span));
 t(!c.j1.span&&c.j1.ld===9,'7/1 기한 이후: 새 방식');
 t(c.ex.ld===9&&c.ex.total===101980&&c.ex.later===1540,'예시1');
 // 무작위 2,000건: 새 규칙 손계산과 대조
 const bad=await p.evaluate(()=>{const out=[];let s=7;const R=()=>(s=(s*48271)%2147483647)/2147483647;const f=t=>new Date(t).toISOString().slice(0,10);
  for(let i=0;i<2000;i++){const d=Date.UTC(2026,0,1)+Math.floor(R()*1100)*864e5,ff=d+Math.floor(R()*400)*864e5,T=Math.floor(R()*5e7);const r=Calc.lpt(T,f(d),f(ff),0,'vat');const days=Math.round((ff-d)/864e5);
   const ld=days<=0?0:(ff>=Date.UTC(2026,6,1)?days-1:days);const lp=Math.floor(T*ld*22/1e5+1e-6);if(r.lp!==lp||(days>0&&r.ld!==ld))out.push([f(d),f(ff),T,r.lp,lp])}return out.slice(0,5)});
 t(bad.length===0,'무작위 2000 '+JSON.stringify(bad));
 // 쪽 본문 숫자 = 계산기
 const v=await p.evaluate(()=>{const L=Calc.lpt;return[['2027-02-25',1e6],['2027-03-06',1e6],['2027-04-25',1e6],['2027-05-05',1e6],['2027-07-25',1e6],['2027-08-25',1e6]].map(([x,T])=>L(T,'2027-01-25',x,0,'vat').total).concat([L(3e6,'2027-05-31','2027-06-30',0,'inc').total,L(5e5,'2027-01-25','2027-08-25',0,'vat').total,L(5e5,'2027-05-31','2027-06-10',1e9,'inc').total])});
 for(const x of v){const s=x.toLocaleString('en-US')+'원';t(page.includes(s),'본문에 '+s)}
 // 화면: 기본값·걸침 안내·엑셀 식
 for(const w of [390,1280]){const q=await b.newPage({viewport:{width:w,height:900}});q.on('pageerror',e=>errs.push(e.message));await q.goto('http://localhost:8862/calc/late-filing-penalty/');
  const fr=q.frameLocator('iframe.calc');await fr.locator('#lp_out').waitFor();await q.waitForTimeout(500);const fh=q.frames().find(x=>x.url().includes('/app/'));
  const out=await fh.evaluate(()=>document.getElementById('lp_out').textContent),rows=await fh.evaluate(()=>document.getElementById('lp_rows').textContent);
  t(out==='101,980원'&&/납부지연\(9일\)1,980원/.test(rows.replace(/\s+/g,'')),w+' 기본 '+out+' '+rows.slice(0,80));
  if(w===390){await fh.evaluate(()=>{const s=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))};s('lp_d','2026-06-25');s('lp_f','2026-07-03')});await q.waitForTimeout(200);
   const cap=await fh.evaluate(()=>document.getElementById('lp_cap').textContent);t(/하루치 다를 수 있어/.test(cap),'걸침 안내 '+cap);
   const cps=await fh.evaluate(()=>window.n13copies?window.n13copies.lp||'':'');t(!cps||/납부일-기한-1/.test(cps),'엑셀 식');
   await fh.evaluate(()=>{const e=document.getElementById('lp_d');e.value='2027-01-25';e.dispatchEvent(new Event('input',{bubbles:true}));const f=document.getElementById('lp_f');f.value='2027-02-04';f.dispatchEvent(new Event('input',{bubbles:true}))});await q.waitForTimeout(200)}
  const ov=await q.evaluate(()=>document.documentElement.scrollWidth-innerWidth);t(ov<=0,w+' 넘침');await q.screenshot({path:'/tmp/claude-0/-home-claude/7a7255dc-f239-5740-ae6c-af66f65e9986/scratchpad/n55-'+w+'.png',fullPage:false});}
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-n55 ${ok}/${fail}`);process.exit(fail?1:0)})();
