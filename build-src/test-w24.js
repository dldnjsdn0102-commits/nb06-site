// test-w24 — 사용: node test-w24.js <사이트 폴더>  (patch-w24: 4대보험 해설 2027 표·수식이 app Calc와 같은지, 엑셀 수식 복사가 고른 연도 요율로 나오는지, 문장 고침)
const fs=require('fs'),path=require('path'),vm=require('vm'),http=require('http');
const root=path.resolve(process.argv[2]||'.');let ok=0,fail=0;const t=(c,m)=>{if(c)ok++;else{fail++;console.log('FAIL',m)}};
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');const i0=app.indexOf('var Calc={'),j0=app.indexOf('\n};',i0);
const ctx={};vm.createContext(ctx);vm.runInContext(app.slice(i0,j0+3)+';this.Calc=Calc;',ctx);const C=ctx.Calc;
const g=fs.readFileSync(path.join(root,'guide/four-insurance-calculation/index.html'),'utf8');
const sec=g.slice(g.indexOf('id="w24-2027"'),g.indexOf('<h2>근거</h2>'));t(sec.length>100,'2027 절 있음');
const rows=[...sec.matchAll(/<tr><td>([\d,]+)원[^<]*<\/td>((?:<td>[\d,]+<\/td>){6})<\/tr>/g)];t(rows.length===4,'2027 표 4줄 '+rows.length);
const n=s=>+s.replace(/,/g,'');
for(const r of rows){const p=n(r[1]);const v=[...r[2].matchAll(/<td>([\d,]+)<\/td>/g)].map(x=>n(x[1]));const c=C.ins(p,'2027',1.0,0);
 t(JSON.stringify(v)===JSON.stringify([c.np,c.hi,c.lt,c.ei,c.emp,c.er]),'2027 표 '+p+' '+v+' vs '+[c.np,c.hi,c.lt,c.ei,c.emp,c.er]);}
t(C.MINWAGE[2027]*209===2236300,'2027 최저임금 월급 2,236,300');
t(sec.includes('302,840')&&C.ins(3000000,'2027',1.0,0).emp===302840&&C.ins(3000000,'2027',1.0,0).emp-C.ins(3000000,'2026',0.9,0).emp===11320&&sec.includes('11,320'),'300만 302,840·11,320 (n56 1.0%)');
t(sec.includes('*10%/2')&&sec.includes('*13.9%'),'2027 수식');
t((g.match(/<h1>/g)||[]).length===1,'h1 하나');
const fi=fs.readFileSync(path.join(root,'calc/four-insurance/index.html'),'utf8');t(!fi.includes('14,990원로')&&fi.includes('14,990원으로'),'원으로');
// 화면: 연도별 복사 수식
const srv=http.createServer((q,s)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':''});s.end(fs.readFileSync(f))}).listen(0,async()=>{
 const port=srv.address().port;const {chromium}=require('playwright');const b=await chromium.launch();const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.addInitScript(()=>{const T=Date.UTC(2026,11,22,13);const D=Date;Date.now=()=>T});
 await pg.goto(`http://localhost:${port}/app/#ins`);await pg.waitForTimeout(400);
 const get=async y=>pg.evaluate(y=>{const b=document.querySelector('#j_y button[data-v="'+y+'"]');b.click();const p=document.getElementById('j_p');p.value='3,000,000';p.dispatchEvent(new Event('input',{bubbles:true}));return [typeof copies!=='undefined'?null:null,document.getElementById('j_out').textContent]},y);
 const r26=await get('2026'),r27=await get('2027');t(r26[1].includes('291,520')&&r27[1].includes('302,840'),'화면 2026/2027 '+r26[1]+' '+r27[1]);
 const src=app.slice(app.indexOf("copies.j="),app.indexOf("copies.j=")+500);const sim=y=>{const st={jy:y},Calc=C,$=()=>({value:'0.9'}),N=Number;return eval(src.slice(src.indexOf('=')+1,src.indexOf("';")+2))};
 const s26=sim('2026'),s27=sim('2027');t(s26.includes('*9.5%/2')&&s26.includes('*13.14%')&&s26.includes('2026년'),'복사 2026 '+s26);t(s27.includes('*10%/2')&&s27.includes('*13.9%')&&s27.includes('2027년')&&!s27.includes('w24'),'복사 2027 '+s27);
 for(const w of [390,1280]){const p2=await b.newPage({viewport:{width:w,height:900}});p2.on('pageerror',e=>errs.push(e.message));await p2.goto(`http://localhost:${port}/guide/four-insurance-calculation/`);
  const ov=await p2.evaluate(()=>document.documentElement.scrollWidth-innerWidth);t(ov<=0,'해설 가로 넘침 '+w+' '+ov);
  if(process.env.SHOT)await p2.screenshot({path:`${process.env.SHOT}/w24-${w}.png`,fullPage:true});await p2.close()}
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-w24 ${ok}/${ok+fail}`);process.exit(fail?1:0)});
