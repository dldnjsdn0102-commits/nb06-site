// test-w22 — 사용: node test-w22.js <사이트 폴더>  (patch-w22: 소득세법 법률 제22151호 원천징수 2% — 시계 고정 12/31 23:59 KST → 3% 기본, 1/1 00:00 KST → 2% 기본,
//   1/1 이후에도 공유 링크의 3% 선택이 그대로 복원, 역산 978,000→1,000,000, 옛 문구('공포 확인 전'·'인하안'·'국회 통과') 0, 390·360 버튼 넘침 0, pageerror 0)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8825);
const files=['app/index.html','calc/withholding-3-3/index.html','guide/withholding-3-3-calculation/index.html'];
for(const f of files){const s=fs.readFileSync(path.join(root,f),'utf8');
 t(s.includes('22151'),`${f} 법률번호 없음`);
 for(const bad of ['공포 확인 전','공포가 확인되기','인하안','국회 본회의를 통과','국회 본회의 통과','공포된 법률 원문을 확인하면','공포된 법령 원문을 확인한 뒤','의결안 기준','2% 개정안','국회를 통과한'])t(!s.includes(bad),`${f} 옛 문구 남음: ${bad}`)}
const KST=(y,mo,d,h,mi)=>Date.UTC(y,mo-1,d,h-9,mi);
async function at(b,T,w){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.addInitScript(`{const off=${T}-Date.now();const n=Date.now.bind(Date);Date.now=()=>n()+off;}`);await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());return ctx}
async function open(ctx,url,errs){const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto(url,{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof s1link==='function');await pg.waitForTimeout(150);return {pg,fr}}
const state=fr=>fr.evaluate(()=>({r:document.querySelector('#w3_r [aria-pressed="true"]').dataset.v,out:document.getElementById('w3_out').textContent,rows:document.getElementById('w3_rows').innerText.replace(/\s+/g,' ')}));
(async()=>{const b=await chromium.launch();let errs=[];
 // 1) 12/31 23:59 KST — 3% 기본
 let ctx=await at(b,KST(2026,12,31,23,59),390);let {pg,fr}=await open(ctx,'http://localhost:8825/calc/withholding-3-3/',errs);
 let s=await state(fr);t(s.r==='3',`12/31 기본 세율 ${s.r}`);t(s.out==='33,000원',`12/31 100만 원 세금 ${s.out}`);await ctx.close();
 // 2) 1/1 00:00 KST — 2% 기본, 역산
 ctx=await at(b,KST(2027,1,1,0,0),390);({pg,fr}=await open(ctx,'http://localhost:8825/calc/withholding-3-3/',errs));
 s=await state(fr);t(s.r==='2',`1/1 기본 세율 ${s.r}`);t(s.out==='22,000원',`1/1 100만 원 세금 ${s.out}`);t(/978,000원/.test(s.rows),`1/1 실지급 ${s.rows}`);
 await fr.click('#w3_m [data-v="net"]');await fr.fill('#w3_a','978000');await fr.dispatchEvent('#w3_a','input');await pg.waitForTimeout(100);s=await state(fr);t(/1,000,000원/.test(s.rows),`1/1 역산 978,000 → ${s.rows}`);
 // 3) 1/1 이후, 공유 링크에 담긴 3% 선택이 기본값 2%에 덮이지 않는지
 await fr.click('#w3_m [data-v="gross"]');await fr.fill('#w3_a','2000000');await fr.dispatchEvent('#w3_a','input');await fr.click('#w3_r [data-v="3"]');await pg.waitForTimeout(100);
 const link=await fr.evaluate(()=>s1link());const a=await state(fr);
 const o2=await open(ctx,link.replace('https://delocalc.com','http://localhost:8825'),errs);const c=await state(o2.fr);t(c.r==='3'&&c.out===a.out&&c.out==='66,000원',`공유 링크 3% 복원 ${JSON.stringify(a)} → ${JSON.stringify(c)}`);
 await ctx.close();
 // 4) 390·360 버튼 넘침·글자 크기
 for(const w of [390,360,1280]){ctx=await at(b,KST(2026,12,22,13,0),w);({pg,fr}=await open(ctx,'http://localhost:8825/app/index.html?t=wht',errs));
  const m=await fr.evaluate(()=>{const seg=document.getElementById('w3_r');const bs=[...seg.children].map(x=>({sw:x.scrollWidth,cw:x.clientWidth,h:x.getBoundingClientRect().height,fs:parseFloat(getComputedStyle(x).fontSize)}));return {bs,over:document.documentElement.scrollWidth>innerWidth,segOver:seg.scrollWidth>seg.clientWidth+1}});
  t(!m.over&&!m.segOver,`${w} 넘침 ${JSON.stringify(m)}`);for(const x of m.bs){t(x.sw<=x.cw+1,`${w} 버튼 글자 잘림 ${JSON.stringify(x)}`);t(x.h>=40&&x.h<=64,`${w} 버튼 높이 ${x.h}(두 줄 넘음?)`);t(x.fs>=14,`${w} 글자 ${x.fs}`)}
  await pg.screenshot({path:`/tmp/claude-0/w22-${w}.png`,fullPage:false}).catch(()=>{});
  await fr.evaluate(()=>document.getElementById('wht').scrollIntoView());await pg.screenshot({path:`/tmp/claude-0/w22-${w}-wht.png`}).catch(()=>{});await ctx.close()}
 t(errs.length===0,'pageerror '+errs.join(';'));
 console.log(`test-w22: 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
