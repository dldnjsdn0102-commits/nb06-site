// test-z5 — 사용: node test-z5.js <사이트 폴더>  (관점 ④ 화면: 홈·소개·해설 67쪽 × 360·390·1280 — 가로 넘침·화면 밖으로 나가는 요소(표 상자 제외)·본문 14px 미만 글자·40px 미만 단독 링크/버튼, pageerror 0. 실패 0이어야 통과)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8833);
const pages=['/','/guide/','/about/','/contact/','/sources/','/privacy/','/apps/'].concat(fs.readdirSync(path.join(root,'guide')).filter(d=>fs.statSync(path.join(root,'guide',d)).isDirectory()).map(d=>'/guide/'+d+'/'));
let T=0;(async()=>{const b=await chromium.launch();
for(const w of [360,390,1280]){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));let bad=0;
for(const p of pages){await pg.goto('http://localhost:8833'+p,{waitUntil:'domcontentloaded'});
 const o=await pg.evaluate(()=>{const de=document.documentElement;const vis=e=>e.offsetParent!==null;
  const wide=[...document.querySelectorAll('body *')].filter(e=>vis(e)&&e.getBoundingClientRect().right>de.clientWidth+1&&!e.closest('.tbl,.scroll,table')).map(e=>e.tagName+'.'+e.className).slice(0,3);
  const sm=[...document.querySelectorAll('main *')].filter(e=>vis(e)&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<14).map(e=>e.tagName+'.'+e.className+':'+getComputedStyle(e).fontSize).slice(0,3);
  const tap=[...document.querySelectorAll('main a,main button,header a')].filter(e=>vis(e)&&!e.closest('p,li,td')&&e.getBoundingClientRect().height<40).map(e=>e.tagName+':'+Math.round(e.getBoundingClientRect().height)+':'+e.textContent.trim().slice(0,10)).slice(0,3);
  return {sw:de.scrollWidth,cw:de.clientWidth,wide,sm,tap}});
 const f=[];if(o.sw>o.cw)f.push('HSCROLL '+o.sw);if(o.wide.length)f.push('WIDE '+o.wide);if(o.sm.length)f.push('SMALL '+o.sm);if(o.tap.length)f.push('TAP '+o.tap);
 if(f.length){bad++;if(bad<15)console.log(w,p,f.join(' | '))}}
console.log(w,"pages",pages.length,"bad",bad,"errs",errs.length);T+=bad+errs.length;await ctx.close()}
await b.close();srv.close();console.log("test-z5:",T?"실패 "+T:"통과");process.exit(T?1:0)})();
