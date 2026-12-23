// test-f2 — 사용: node test-f2.js <사이트 폴더>  (patch-f2: 금액 칸에 '300만'·'3백만'·'2억 3천만'·전각 숫자 → 한국식 단위로 읽기)
//   손계산: 300만=3,000,000 / 3백만=3,000,000 / 2억 3천만=230,000,000 / 1.5만=15,000 / 1억5000만=150,000,000 / 만5천=15,000 / ３００００００=3,000,000
//   단위 없는 입력은 예전과 같음(무작위 2,000개 대조), 화면: 4대보험 '300만' → 291,520원, 마진 판매가 '2만9900' → 29,900과 같은 결과, 390·360 pageerror 0
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8833);
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');t(app.includes('/*f2*/'),'f2 표시');
const old=s=>{const n=parseFloat(String(s).replace(/[^0-9.\-]/g,''));return isFinite(n)&&n>0?n:0};
(async()=>{const b=await chromium.launch();const errs=[];
 for(const w of [390,360]){
 const ctx=await b.newContext({viewport:{width:w,height:800},isMobile:true,hasTouch:true});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
 const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto('http://localhost:8833/calc/four-insurance/',{waitUntil:'load'});
 const fr=pg.frame({url:/\/app\/index\.html/});await fr.waitForFunction(()=>typeof Calc==='object');
 if(w===390){
 const cases=[['300만',3e6],['300만원',3e6],['300 만 원',3e6],['3백만',3e6],['2억 3천만',2.3e8],['2억3천만원',2.3e8],['1.5만',15000],['1억5000만',1.5e8],['만5천',15000],['3천',3000],['5백',500],['３００００００',3e6],['２９，９００',29900],['１．５',1.5],['29,900원',29900],['0.9%',0.9],['',0],['abc',0],['-300만',0],['-5',0],[null,0],['12개',12],['3만 개',30000],['1,234,567',1234567],['300만 5천',3005000]];
 const got=await fr.evaluate(c=>c.map(x=>Calc.num(x[0])),cases);
 cases.forEach((c,i)=>t(Math.abs(got[i]-c[1])<1e-9,'num '+JSON.stringify(c[0])+' → '+got[i]+' (기대 '+c[1]+')'));
 // 단위 없는 입력은 예전 식과 같은지 무작위 대량 대조
 const R=[];const ch='0123456789.,-원% 개abc';for(let i=0;i<2000;i++){let s='';const L=1+Math.floor(Math.random()*9);for(let j=0;j<L;j++)s+=ch[Math.floor(Math.random()*ch.length)];R.push(s)}
 const g2=await fr.evaluate(a=>a.map(x=>Calc.num(x)),R);let bad=0;R.forEach((s,i)=>{const e=old(s);if(!(g2[i]===e||(isNaN(g2[i])&&isNaN(e))))bad++});t(bad===0,'단위 없는 무작위 2,000개 예전과 다름 '+bad);
 }
 const rd=()=>fr.evaluate(()=>document.getElementById('j_out').textContent+'|'+document.getElementById('j_cap').textContent);
 await fr.fill('#j_p','300만');await fr.dispatchEvent('#j_p','input');await pg.waitForTimeout(120);const a=await rd();
 await fr.fill('#j_p','3000000');await fr.dispatchEvent('#j_p','input');await pg.waitForTimeout(120);const c=await rd();
 t(a===c&&a.startsWith('291,520원'),w+' 4대보험 300만 = 3000000 '+a+' / '+c);
 await pg.goto('http://localhost:8833/calc/margin/',{waitUntil:'load'});const fm=pg.frame({url:/\/app\/index\.html/});await fm.waitForFunction(()=>typeof Calc==='object');
 const mo=()=>fm.evaluate(()=>{const s=[...document.querySelectorAll('section')].find(x=>!x.hidden&&x.offsetParent);const o=s&&s.querySelector('.big');return o?o.textContent:''});
 const first=await fm.evaluate(()=>{const s=[...document.querySelectorAll('section')].find(x=>!x.hidden&&x.offsetParent);return s.querySelector('input[inputmode]').id});
 await fm.fill('#'+first,'2만9900');await fm.dispatchEvent('#'+first,'input');await pg.waitForTimeout(120);const m1=await mo();
 await fm.fill('#'+first,'29900');await fm.dispatchEvent('#'+first,'input');await pg.waitForTimeout(120);const m2=await mo();
 t(m1===m2&&m1!=='','마진 첫 칸('+first+') 2만9900 = 29900 '+m1+' / '+m2);
 await ctx.close();}
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-f2 ${ok}/${fail}`);process.exit(fail?1:0)})();
