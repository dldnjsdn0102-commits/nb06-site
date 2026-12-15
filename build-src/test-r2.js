// test-r2: 홈 '함께 보기' 카드 검사. 사용: node test-r2.js <site 폴더> [shot.png]
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const root=process.argv[2];const shot=process.argv[3];
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,u);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}const ext=path.extname(f);r.writeHead(200,{'content-type':{'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml'}[ext]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0);
(async()=>{const port=srv.address().port;const b=await chromium.launch();let fail=0,ok=0;const chk=(c,m)=>{if(c)ok++;else{fail++;console.log('FAIL',m)}};
for(const w of [390,360,1280]){const pg=await b.newPage({viewport:{width:w,height:844}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/^https?:\/\/(?!127\.0\.0\.1)/,r=>r.abort());
await pg.goto(`http://127.0.0.1:${port}/`,{waitUntil:'load'});
const r=await pg.evaluate(()=>{const sec=document.getElementById('more');const out={has:!!sec,n:0,small:[],shortL:[],ow:document.documentElement.scrollWidth>innerWidth,links:[]};if(!sec)return out;const g=sec.nextElementSibling;out.n=g.querySelectorAll('a.card').length;
for(const el of [sec,...g.querySelectorAll('*')]){if(el.childNodes.length&&[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())){const fs=parseFloat(getComputedStyle(el).fontSize);if(fs<16)out.small.push(el.textContent.trim().slice(0,20)+':'+fs)}}
for(const a of g.querySelectorAll('a')){const h=a.getBoundingClientRect().height;if(h<44)out.shortL.push(h);out.links.push(a.getAttribute('href'))}
// 쪽 전체 16px 미만
let all=0;for(const el of document.querySelectorAll('body *')){if([...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(el).fontSize)<16&&el.offsetParent)all++}out.all=all;return out});
chk(r.has,w+' 함께 보기 있음');chk(r.n>=1,w+' 카드 수 '+r.n);chk(!r.small.length,w+' 16px 미만 '+r.small);chk(!r.shortL.length,w+' 44px 미만 '+r.shortL);chk(!r.ow,w+' 가로 넘침');chk(r.all===0,w+' 쪽 전체 16px 미만 '+r.all);chk(!errs.length,w+' pageerror '+errs);
for(const l of r.links){const st=await pg.evaluate(async u=>(await fetch(u)).status,l);chk(st===200,w+' 링크 '+l+' '+st)}
if(shot&&w===390){await pg.evaluate(()=>document.getElementById('more').scrollIntoView());await pg.screenshot({path:shot})}
await pg.close()}
console.log(`test-r2 ${ok}/${ok+fail}`);await b.close();srv.close();process.exit(fail?1:0)})();
