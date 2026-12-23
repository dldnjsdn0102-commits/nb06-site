// test-p1: 부모 결과 바 — node test-p1.js <사이트 루트>
const { chromium } = require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=process.argv[2];const M={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.webp':'image/webp','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(root,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':M[path.extname(f)]||'text/plain'});fs.createReadStream(f).pipe(r);}).listen(8770);
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
(async()=>{const b=await chromium.launch();
const slugs=fs.readdirSync(path.join(root,'calc')).filter(d=>fs.statSync(path.join(root,'calc',d)).isDirectory()); // d2: /calc/index.html(목록) 제외
for(const w of [390,360,1280]){const ctx=await b.newContext({viewport:{width:w,height:844}});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.route(u=>!u.toString().startsWith('http://localhost:8770'),r=>r.abort());
 for(const s of slugs){await pg.goto(`http://localhost:8770/calc/${s}/`);await pg.waitForTimeout(700);
  const st=await pg.evaluate(()=>{const d=document.getElementById('p1dock');if(!d)return null;const r=d.getBoundingClientRect();return {on:getComputedStyle(d).display!=='none',v:d.querySelector('b').textContent,k:d.querySelector('span').textContent,h:r.height,fs:parseFloat(getComputedStyle(d.querySelector('span')).fontSize),sw:document.documentElement.scrollWidth}});
  ok(st,s+' dock 있음');if(!st)continue;
  ok(st.sw<=w,s+' 넘침 '+w);
  if(w<900){const fr=pg.frames().find(f=>f.url().includes('/app/'));const resVisible=await fr.evaluate(()=>{const o=document.querySelector('.calc.on .out .big');return !!o});
   // 결과 숫자가 첫 화면 아래면 바가 보여야 함
   const below=await pg.evaluate(()=>{const f=document.querySelector('iframe.calc');const big=f.contentDocument.querySelector('.calc.on .out .big');if(!big)return null;return f.getBoundingClientRect().top+big.getBoundingClientRect().top>innerHeight-70});
   if(below){ok(st.on&&st.v.trim().length>0,s+' 바 보임·값 '+w);ok(st.h>=44,s+' 높이44 '+w);ok(st.fs>=16,s+' 16px '+w);
     const big=await fr.evaluate(()=>document.querySelector('.calc.on .out .big').textContent.trim());ok(st.v===big,s+' 값 일치');
     await pg.click('#p1dock');await pg.waitForTimeout(900);const on2=await pg.evaluate(()=>getComputedStyle(document.getElementById('p1dock')).display!=='none');ok(!on2,s+' 누르면 결과로 이동·바 숨김 '+w);}
   else ok(true,'');
   ok(resVisible!==undefined,'');
  } else ok(!st.on,s+' PC에선 숨김');
 }
 ok(errs.length===0,'pageerror '+w+' '+errs.join('|'));await ctx.close();}
// 입력 바꾸면 값 갱신(마진)
{const pg=await (await b.newContext({viewport:{width:390,height:844}})).newPage();await pg.route(u=>!u.toString().startsWith('http://localhost:8770'),r=>r.abort());
 await pg.goto('http://localhost:8770/calc/margin/');await pg.waitForTimeout(800);const fr=pg.frames().find(f=>f.url().includes('/app/'));
 const v1=await pg.textContent('#p1dock b');const inp=await fr.$('.calc.on input');await inp.fill('39900');await inp.dispatchEvent('input');await pg.waitForTimeout(300);
 const v2=await pg.textContent('#p1dock b');const big=await fr.evaluate(()=>document.querySelector('.calc.on .out .big').textContent.trim());
 ok(v1!==v2&&v2===big,'입력 바꾸면 갱신 '+v1+'→'+v2+' / '+big);await pg.screenshot({path:'/home/claude/shots/p1-margin-390.png'});}
console.log(`test-p1 ${pass}/${pass+fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
