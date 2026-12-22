// test-a5b — 사용: node test-a5b.js <사이트 폴더>  (patch-a5: 참고 상자가 연 탭의 가정만 보이는지, 접기 안에 전체가 남았는지, 끼워 넣기에서 접기 숨김, pageerror 0)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8827);
const expect={wht:['3.3% 원천징수 탭','기타소득 8.8% 탭에서'],oth:['기타소득 8.8% 탭은','300만 원'],ins:['4대보험 탭은','모의계산'],margin:['부가세 10%','플랫폼 수수료율은'],imp:['수입 원가 탭은','관세율 기본값'],wage:['주휴시간','연장·야간']};
const forbid={wht:['4대보험 탭','수입 원가'],oth:['시급·월급','카드수수료 탭'],ins:['3.3% 원천징수','관세율'],margin:['퇴직금 탭','연차 탭'],imp:['대출 상환'],wage:['부가세 10%']};
(async()=>{const b=await chromium.launch();for(const w of [390,1280]){const ctx=await b.newContext({viewport:{width:w,height:900}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8827/app/index.html');await pg.waitForTimeout(200);
 const tabs=await pg.evaluate(()=>[...document.querySelectorAll('.calc')].map(s=>s.id));t(tabs.length===31,'탭 31');
 for(const tb of tabs){await pg.evaluate(x=>show(x),tb);const v=await pg.evaluate(()=>({cur:document.getElementById('a5cur').textContent,vis:document.getElementById('a5note').innerText,all:document.querySelector('.a5all').textContent.length,open:document.querySelector('.a5all').open}));
  t(!v.open&&v.all>1800,`${tb} 접기 전체 ${v.all}`);t(v.vis.length<1400,`${tb} 보이는 글 ${v.vis.length}자`);
  for(const s of expect[tb]||[])t(v.cur.includes(s),`${tb} '${s}' 없음`);for(const s of forbid[tb]||[])t(!v.cur.includes(s),`${tb} '${s}' 보임`)}
 t(!(await pg.evaluate(()=>document.body.innerText.includes('근로소득·기타소득·일용직'))),'옛 문장');
 await pg.click('.a5all summary');t(await pg.evaluate(()=>document.querySelector('.a5all').open),'접기 열림');
 await pg.goto('http://localhost:8827/app/index.html#oth');await pg.waitForTimeout(200);t((await pg.evaluate(()=>document.getElementById('a5cur').textContent)).includes('기타소득 8.8% 탭은'),'#oth 해시로 열기');
 await pg.goto('http://localhost:8827/app/index.html?embed=1&t=oth');await pg.waitForTimeout(200);const e=await pg.evaluate(()=>({d:getComputedStyle(document.querySelector('.a5all')).display,c:document.getElementById('a5cur').textContent}));t(e.d==='none','끼워 넣기 접기 숨김');t(e.c.includes('기타소득 8.8% 탭은'),'끼워 넣기 oth 가정');
 t(errs.length===0,`pageerror ${errs}`);await ctx.close()}
 await b.close();srv.close();console.log(`test-a5b: 통과 ${ok} / 실패 ${fail}`);process.exit(fail?1:0)})();
