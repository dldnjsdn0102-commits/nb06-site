// test-n28 — 사용: node test-n28.js <사이트 폴더>  (patch-n28: 엔터=다음 칸/마지막은 자판 닫고 결과로·enterkeyhint, '결과 복사'에 입력·다시 보기 링크 두 줄)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
let fail=0,pass=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8848);
(async()=>{const b=await chromium.launch();const errs=[];
const ctx=await b.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,permissions:['clipboard-read','clipboard-write']});
const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8848/calc/margin/');await p.waitForTimeout(1500);
let f=p.frames().find(x=>x.url().includes('/app/'));
await f.tap('#m_p');ok(await f.getAttribute('#m_p','enterkeyhint')==='next','hint next');
await f.fill('#m_p','15900');await f.press('#m_p','Enter');ok(await f.evaluate(()=>document.activeElement.id)==='m_c','enter->m_c');
ok(await f.evaluate(()=>{const e=document.activeElement;return e.selectionStart===0&&e.selectionEnd===e.value.length}),'selected');
await p.keyboard.type('7000');await f.press('#m_c','Enter');ok(await f.evaluate(()=>document.activeElement.id)==='m_s','->m_s');
await f.focus('#m_t');ok(await f.getAttribute('#m_t','enterkeyhint')==='done','last done');
const y0=await p.evaluate(()=>scrollY);await f.press('#m_t','Enter');await p.waitForTimeout(700);
const ae=await f.evaluate(()=>document.activeElement.tagName+'#'+document.activeElement.id);ok(ae.startsWith('BODY'),'blurred '+ae);const y1=await p.evaluate(()=>scrollY);console.log('scroll',y0,'->',y1);
const big=await f.evaluate(()=>document.querySelector('.calc.on .out .big').getBoundingClientRect().top);const fr=await p.evaluate(()=>document.querySelector('iframe.calc').getBoundingClientRect().top);console.log('result top in viewport',fr+big);ok(fr+big>=0&&fr+big<844,'result visible');
await f.click('text=결과 복사');await p.waitForTimeout(200);const t=await p.evaluate(()=>navigator.clipboard.readText());console.log(t);
ok(/입력: 판매가 15,900 · 매입 원가 7,000/.test(t),'inputs line');ok(/일반과세자/.test(t),'seg');ok(/다시 보기: https:\/\/delocalc\.com\/calc\/margin\/\?v=/.test(t),'link');
ok(!/수수료율 불러오기/.test(t),'empty select skipped');
// all calcs: copy works, enter on each input no error
for(const slug of fs.readdirSync(path.join(root,'calc')).filter(x=>!x.includes('.'))){
 await p.goto('http://localhost:8848/calc/'+slug+'/');await p.waitForTimeout(1500);f=p.frames().find(x=>x.url().includes('/app/'));
 const n=await f.evaluate(()=>[...document.querySelectorAll('.calc.on input')].filter(e=>e.offsetParent&&!e.closest('details:not([open])')&&e.type!=='checkbox'&&e.type!=='radio').length);
 const ids=await f.evaluate(()=>[...document.querySelectorAll('.calc.on input')].filter(e=>e.offsetParent&&!e.closest('details:not([open])')&&e.type!=='checkbox'&&e.type!=='radio').map(e=>e.id));
 if(ids.length&&ids[0]){await f.evaluate(()=>{window.__n28k=[];document.addEventListener('keydown',e=>__n28k.push(e.target.id),true);document.addEventListener('focusout',e=>__n28k.push('out:'+e.target.id+'>'+(e.relatedTarget?e.relatedTarget.id:'-')),true)});await f.focus('#'+ids[0]);for(let i=0;i<ids.length-1;i++){await p.keyboard.press('Enter');await p.waitForTimeout(60);}
  const a=await f.evaluate(()=>document.activeElement.id);if(a!==ids[ids.length-1])console.log('  dbg',slug,await f.evaluate(()=>document.hasFocus()),await p.evaluate(()=>document.activeElement.tagName),await f.evaluate(()=>(window.__n28k||[]).join(' ')));ok(a===ids[ids.length-1],slug+' chain '+a+' vs '+ids[ids.length-1]);}
 const txt=await f.evaluate(()=>{const o=document.querySelector('.calc.on .out');return resultText(o)});
 ok(/\n입력: .+/.test(txt)&&/다시 보기: https:\/\/delocalc\.com\/calc\/[a-z0-9-]+\/\?v=/.test(txt),slug+' copy '+txt.slice(-200));
 if(slug==='volume-weight'||slug==='four-insurance'||slug==='wage')console.log(slug,'::',txt.split('\n').filter(l=>l.startsWith('입력')).join(''));
 ok(!/undefined|null|NaN/.test(txt),slug+' bad token');
}
// 1280 pc direct app page
const p2=await b.newPage({viewport:{width:1280,height:800}});p2.on('pageerror',e=>errs.push(e.message));await p2.goto('http://localhost:8848/app/index.html#vat');await p2.waitForTimeout(500);
const t2=await p2.evaluate(()=>resultText(document.querySelector('.calc.on .out')));ok(/app\/index\.html\?t=vat/.test(t2),'app link');
ok(errs.length===0,'pageerror '+errs.join(';'));console.log('pass',pass,'fail',fail);await b.close();srv.close();process.exit(fail?1:0)})();
