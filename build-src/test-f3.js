// test-f3 — 사용: node test-f3.js <사이트 폴더>  (patch-f3: 정수 칸 입력을 마치면 쉼표 형식으로: 3000000→3,000,000, 300만→3,000,000, 365 그대로, 0·빈칸·글자·음수 그대로, 결과 같음, 리스너 1개)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8834);
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');t((app.match(/\/\*f3\*\//g)||[]).length===1,'f3 표시 1개');t(!/function run\(\)\{[^\n]*\/\*f3\*\//.test(app),'run() 안에 리스너 없음');
(async()=>{const b=await chromium.launch();const errs=[];
 const ctx=await b.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
 const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto('http://localhost:8834/calc/four-insurance/',{waitUntil:'load'});
 const fr=pg.frame({url:/\/app\/index\.html/});await fr.waitForFunction(()=>typeof Calc==='object');
 const put=async(id,v)=>{await fr.fill('#'+id,v);await fr.dispatchEvent('#'+id,'input');await fr.dispatchEvent('#'+id,'change');await pg.waitForTimeout(80);return fr.evaluate(i=>[document.getElementById(i).value,(document.getElementById('j_out')||{}).textContent],id)};
 let r=await put('j_p','3000000');t(r[0]==='3,000,000'&&r[1]==='291,520원','3000000 → '+r);
 r=await put('j_p','300만');t(r[0]==='3,000,000'&&r[1]==='291,520원','300만 → '+r);
 r=await put('j_p','abc');t(r[0]==='abc','글자 그대로 '+r[0]);r=await put('j_p','');t(r[0]==='','빈칸 그대로');r=await put('j_p','-5');t(r[0]==='-5','음수 그대로');
 r=await put('j_e','0.9');t(r[0]==='0.9','소수 칸(decimal) 손대지 않음 '+r[0]);
 // 여러 번 계산해도 리스너가 늘지 않는지(값 바뀜 횟수로)
 const cnt=await fr.evaluate(()=>{let n=0;const el=document.getElementById('j_p');el.addEventListener('input',()=>n++);el.value='3000000';el.dispatchEvent(new Event('change',{bubbles:true}));return n});t(cnt===1,'input 다시 보냄 1번 '+cnt);
 await pg.goto('http://localhost:8834/calc/break-even/',{waitUntil:'load'});const fb=pg.frame({url:/\/app\/index\.html/});await fb.waitForFunction(()=>typeof Calc==='object');
 const pb=async(id,v)=>{await fb.fill('#'+id,v);await fb.dispatchEvent('#'+id,'input');await fb.dispatchEvent('#'+id,'change');await pg.waitForTimeout(80);return fb.evaluate(i=>document.getElementById(i).value,id)};
 t(await pb('b_d','30')==='30','일수 30 그대로');t(await pb('b_fx','1500000')==='1,500,000','고정비 쉼표');t(await pb('b_fx','150만')==='1,500,000','150만');
 // 공유 링크에 쉼표 값이 들어가도 복원 결과 같음
 const link=await fb.evaluate(()=>s1link());const p2=await ctx.newPage();p2.on('pageerror',e=>errs.push(e.message));await p2.goto(link.replace('https://delocalc.com','http://localhost:8834'));const f2=p2.frame({url:/\/app\/index\.html/})||p2.mainFrame();await f2.waitForFunction(()=>typeof Calc==='object');await p2.waitForTimeout(150);
 t(await f2.evaluate(()=>document.getElementById('b_fx').value)==='1,500,000','공유 링크 복원');
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-f3 ${ok}/${fail}`);process.exit(fail?1:0)})();
