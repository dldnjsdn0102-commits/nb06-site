// test-z3ui — 사용: node test-z3ui.js <사이트 폴더>  (관점 ② 화면 경계값: 30개 계산기 입력칸에 빈칸·0·음수·아주 큰 수·소수·글자 → 결과에 NaN·Infinity·undefined·null 없음, 가로 넘침 없음, pageerror 0, '-0' 표시 없음, 음수 입력은 0으로)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8823);
const tabs=[...new Set(fs.readdirSync(path.join(root,'calc')).map(d=>{const f=path.join(root,'calc',d,'index.html');if(!fs.existsSync(f))return null;const m=/embed=1&amp;t=([a-z0-9-]+)/.exec(fs.readFileSync(f,'utf8'));return m&&m[1]}).filter(Boolean))];
const VALS=['','0','-5000','999999999999','0.5','abc','100'];
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:390,height:844}});let errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
 const report={};
 for(const tb of tabs){errs=[];await pg.goto(`http://localhost:8823/app/index.html?embed=1&t=${tb}`,{waitUntil:'load'});
  const ids=await pg.evaluate(()=>[...document.querySelectorAll('input')].filter(i=>i.offsetParent&&!['checkbox','radio','button','hidden','search'].includes(i.type)).map(i=>i.id).filter(Boolean));
  t(ids.length>0,`${tb} 입력칸 0개`);
  for(const v of VALS){
   for(const id of ids){await pg.fill('#'+id,v,{timeout:2000}).catch(()=>{});await pg.dispatchEvent('#'+id,'input').catch(()=>{})}
   const r=await pg.evaluate(()=>({txt:[...document.querySelectorAll('.out')].filter(o=>o.offsetParent).map(o=>o.innerText).join(' | '),ov:document.documentElement.scrollWidth>innerWidth+1}));
   const badw=/NaN|Infinity|undefined|null|\[object|-0(?![0-9.,])/.exec(r.txt);t(!badw,`${tb} 값 '${v}' → 결과에 ${badw&&badw[0]}: ${r.txt.slice(0,160)}`);t(!r.ov,`${tb} 값 '${v}' 가로 넘침`);
   (report[tb]??={})[v]=r.txt.replace(/\s+/g,' ').slice(0,140);
   // 한 칸씩 극단값(나머지는 기본값 다시 불러오기 없이 100)
  }
  for(const id of ids){for(const id2 of ids){await pg.fill('#'+id2,'100').catch(()=>{});}await pg.fill('#'+id,'0').catch(()=>{});await pg.dispatchEvent('#'+id,'input').catch(()=>{});
   const txt=await pg.evaluate(()=>[...document.querySelectorAll('.out')].filter(o=>o.offsetParent).map(o=>o.innerText).join(' | '));const bw=/NaN|Infinity|undefined|null|\[object|-0(?![0-9.,])/.exec(txt);t(!bw,`${tb} ${id}만 0 → ${bw&&bw[0]}: ${txt.slice(0,140)}`)}
  if(['vat','ins','itax','card','wht','oth','dwt'].includes(tb)){for(const id of ids){await pg.fill('#'+id,'-5000').catch(()=>{});await pg.dispatchEvent('#'+id,'input').catch(()=>{});await pg.dispatchEvent('#'+id,'blur').catch(()=>{})}
   const tx=await pg.evaluate(()=>[...document.querySelectorAll('.out')].filter(o=>o.offsetParent).map(o=>o.innerText).join(' '));t(!/-[0-9][0-9,]*원/.test(tx),`${tb} 음수 입력인데 음수 금액: ${tx.slice(0,120)}`)}
  t(errs.length===0,`${tb} pageerror ${errs.join(';')}`)}
 fs.writeFileSync('/home/claude/z3/ui-report.json',JSON.stringify(report,null,1));
 console.log(`test-z3ui: 계산기 ${tabs.length}개, 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
