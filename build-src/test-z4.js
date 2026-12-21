// test-z4 — 사용: node test-z4.js <사이트 폴더>  (관점 ⑤ 결과 공유 링크 복원: 30개 계산기 페이지(/calc/<이름>/)에서 무작위 입력·선택 버튼 → s1link() 링크 → 새 창으로 열면 입력칸·선택·결과 글자가 똑같은지, 링크 길이, pageerror 0)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8824);
const pages=fs.readdirSync(path.join(root,'calc')).map(d=>{const f=path.join(root,'calc',d,'index.html');if(!fs.existsSync(f))return null;const m=/embed=1&amp;t=([a-z0-9-]+)/.exec(fs.readFileSync(f,'utf8'));return m&&{slug:d,tab:m[1]}}).filter(Boolean);
let seed=12345;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648;
const snap=()=>{const cur=s1dec(s1link().split('v=')[1]).t;const sec=document.getElementById(s1dec(s1link().split('v=')[1]).t);const i={};for(const el of sec.querySelectorAll('input[id],select[id]'))if(el.offsetParent||el.tagName==='SELECT')i[el.id]=el.value;
 const segs=[...sec.querySelectorAll('.seg')].map(s=>[...s.children].findIndex(x=>x.classList.contains('on')||x.getAttribute('aria-pressed')==='true'||x.getAttribute('aria-checked')==='true'));
 const out=[...sec.querySelectorAll('.out')].filter(o=>o.offsetParent).map(o=>o.innerText.replace(/결과 (링크 )?복사|엑셀 수식 복사|링크를 복사했습니다|복사했습니다[^\n]*/g,'')).join('|').replace(/\s+/g,' ');return {cur,i,segs,out}};
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:390,height:844}});const pg=await ctx.newPage();let errs=[];pg.on('pageerror',e=>errs.push(e.message));await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
 const rep=[];
 for(const {slug,tab} of pages){for(let round=0;round<3;round++){errs=[];
  await pg.goto(`http://localhost:8824/calc/${slug}/`,{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/});await fr.waitForFunction(()=>typeof s1link==='function');
  // 무작위 입력
  const ids=await fr.evaluate(()=>[...document.getElementById(s1dec(s1link().split('v=')[1]).t).querySelectorAll('input[id]')].filter(i=>i.offsetParent&&!['search','hidden'].includes(i.type)).map(i=>({id:i.id,v:i.value})));
  for(const {id,v} of ids){const base=parseFloat(String(v).replace(/,/g,''))||10;const nv=round===0?String(v):String(Math.max(0,Math.round(base*(0.3+rnd()*2)*(base<100?10:1))/(base<100?10:1)));await fr.fill('#'+id,nv).catch(()=>{});await fr.dispatchEvent('#'+id,'input').catch(()=>{});await fr.dispatchEvent('#'+id,'blur').catch(()=>{})}
  // 선택 버튼 무작위
  const nseg=await fr.evaluate(()=>document.getElementById(s1dec(s1link().split('v=')[1]).t).querySelectorAll('.seg').length);
  for(let k=0;k<nseg;k++){const n=await fr.evaluate(k=>document.getElementById(s1dec(s1link().split('v=')[1]).t).querySelectorAll('.seg')[k].children.length,k);const j=Math.floor(rnd()*n);if(round>0)await fr.evaluate(([k,j])=>document.getElementById(s1dec(s1link().split('v=')[1]).t).querySelectorAll('.seg')[k].children[j].click(),[k,j]).catch(()=>{})}
  // select 무작위
  await fr.evaluate(r=>{for(const s of document.getElementById(s1dec(s1link().split('v=')[1]).t).querySelectorAll('select[id]')){if(r>0&&s.options.length>1){s.selectedIndex=(s.selectedIndex+r)%s.options.length;s.dispatchEvent(new Event('change',{bubbles:true}))}}},round);
  const a=await fr.evaluate(`(${snap})()`);const link=await fr.evaluate(()=>s1link());
  t(link.startsWith(`https://delocalc.com/calc/${slug}/?v=`),`${slug} 링크 주소가 계산기 페이지가 아님: ${link.slice(0,80)}`);t(link.length<1800,`${slug} 링크 길이 ${link.length}`);
  const pg2=await ctx.newPage();pg2.on('pageerror',e=>errs.push(e.message));await pg2.goto(link.replace('https://delocalc.com','http://localhost:8824'),{waitUntil:'load'});const fr2=pg2.frame({url:/\/app\/index\.html/});await fr2.waitForFunction(()=>typeof s1link==='function');await pg2.waitForTimeout(150);
  const c=await fr2.evaluate(`(${snap})()`);
  t(c.cur===a.cur,`${slug} 탭 다름 ${a.cur}→${c.cur}`);t(JSON.stringify(c.i)===JSON.stringify(a.i),`${slug} r${round} 입력 다름 ${JSON.stringify(a.i)} → ${JSON.stringify(c.i)}`);t(JSON.stringify(c.segs)===JSON.stringify(a.segs),`${slug} r${round} 선택 다름 ${a.segs}→${c.segs}`);
  t(c.out===a.out,`${slug} r${round} 결과 다름\n  원래: ${a.out.slice(0,300)}\n  복원: ${c.out.slice(0,300)}`);
  rep.push({slug,round,len:link.length});await pg2.close();t(errs.length===0,`${slug} pageerror ${errs.join(';')}`)}}
 if(fs.existsSync('/home/claude/z4'))fs.writeFileSync('/home/claude/z4/report.json',JSON.stringify(rep));
 console.log(`test-z4: 계산기 ${pages.length}쪽 × 3회, 통과 ${ok} / 실패 ${fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
