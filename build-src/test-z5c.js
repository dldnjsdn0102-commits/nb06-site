// test-z5c — 사용: node test-z5c.js <사이트 폴더>  (관점 ④ 계산기 30쪽 × 390·1280: 가로 넘침·iframe 안 이중 스크롤·14px 미만 글자·40px 미만 누름 칸·숫자 칸 inputmode·입력칸 16px 미만(아이폰 확대) 없음, pageerror 0)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8831);
const slugs=fs.readdirSync(path.join(root,'calc')).filter(d=>fs.statSync(path.join(root,'calc',d)).isDirectory()); // d2: /calc/index.html(목록) 제외
let T=0;(async()=>{const b=await chromium.launch();
for(const w of [390,1280]){const ctx=await b.newContext({viewport:{width:w,height:w==390?844:900}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
for(const s of slugs){await pg.goto(`http://localhost:8831/calc/${s}/`,{waitUntil:'load'});await pg.waitForTimeout(400);
 const outer=await pg.evaluate(()=>{const ifr=document.querySelector('iframe.calc');const r=ifr.getBoundingClientRect();const small=[...document.querySelectorAll('main *')].filter(e=>e.offsetParent&&e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<14).map(e=>e.tagName+'.'+e.className+':'+getComputedStyle(e).fontSize+':'+e.textContent.trim().slice(0,20));
  const sec=[...document.querySelectorAll('h2')].map(h=>h.textContent.trim());return {sw:document.documentElement.scrollWidth,ih:r.height,iw:r.width,small:small.slice(0,5),sec}});
 const fr=pg.frame({url:/\/app\/index\.html/});
 const inner=await fr.evaluate(()=>{const de=document.documentElement;const vis=e=>e.offsetParent!==null;
  const sm=[...document.querySelectorAll('body *')].filter(e=>vis(e)&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<14).map(e=>e.tagName+'.'+e.className+':'+getComputedStyle(e).fontSize+':'+e.textContent.trim().slice(0,18));
  const tap=[...document.querySelectorAll('button,input,select,a')].filter(e=>vis(e)&&e.type!=='hidden').map(e=>{const r=e.getBoundingClientRect();return {e,h:r.height,w:r.width}}).filter(o=>o.h<40||(o.e.tagName!=='A'&&o.w<40)).map(o=>o.e.tagName+'#'+o.e.id+'.'+o.e.className+':'+Math.round(o.w)+'x'+Math.round(o.h)+':'+(o.e.textContent||o.e.placeholder||'').trim().slice(0,12));
  const inp=[...document.querySelectorAll('input')].filter(e=>vis(e)&&e.type!=='checkbox'&&e.type!=='radio'&&e.type!=='search'&&!(e.inputMode==='decimal'||e.inputMode==='numeric'||e.type==='number'||e.type==='date'||e.type==='time')).map(e=>e.id+':'+e.type+':'+e.inputMode);
  const fsz=[...document.querySelectorAll('input,select')].filter(e=>vis(e)&&parseFloat(getComputedStyle(e).fontSize)<16).map(e=>e.id+':'+getComputedStyle(e).fontSize);
  return {sh:de.scrollHeight,cw:de.clientWidth,sw:de.scrollWidth,sm:sm.slice(0,6),tap:tap.slice(0,8),inp,fsz}});
 const flags=[];if(outer.sw>w)flags.push('PAGE-HSCROLL '+outer.sw);if(inner.sw>inner.cw+1)flags.push('IFR-HSCROLL '+inner.sw+'>'+inner.cw);if(inner.sh>outer.ih+2)flags.push('IFR-INNER-SCROLL '+inner.sh+'>'+Math.round(outer.ih));
 if(inner.sm.length)flags.push('SMALL '+inner.sm.join(' / '));if(outer.small.length)flags.push('OSMALL '+outer.small.join(' / '));if(inner.tap.length)flags.push('TAP '+inner.tap.join(' / '));if(inner.inp.length)flags.push('INPMODE '+inner.inp.join(','));if(inner.fsz.length)flags.push('ZOOMFONT '+inner.fsz.join(','));
 T+=flags.length;console.log(w,s,flags.length?flags.join(' | '):'ok');}
T+=errs.length;console.log(w,"pageerrors",errs.length);await ctx.close()}
await b.close();srv.close();console.log("test-z5c:",T?"실패 "+T:"통과");process.exit(T?1:0)})();
