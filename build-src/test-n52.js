// test-n52 — 사용: node test-n52.js <사이트 폴더>  (patch-n52: 3.3% 엑셀 식 소수 찌꺼기, 퇴직금 산정 시작일 식 = 계산기 결과)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':({'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml'})[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8860);
// 엑셀 EDATE(말일 맞춤)·DAY 흉내
const EDATE=(t,k)=>{const d=new Date(t),y=d.getUTCFullYear(),m=d.getUTCMonth()+k,last=new Date(Date.UTC(y,m+1,0)).getUTCDate();return Date.UTC(y,m,Math.min(d.getUTCDate(),last))};
const DAY=t=>new Date(t).getUTCDate();const xlStart=e=>DAY(EDATE(e,-3))<DAY(e)?EDATE(e,-3)+864e5:EDATE(e,-3);
(async()=>{const b=await chromium.launch();const errs=[];const p=await b.newPage({viewport:{width:390,height:844}});p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://localhost:8860/app/index.html');await p.waitForFunction(()=>typeof Calc==='object'&&window.n13copies);
 // ① 3.3% 식
 await p.evaluate(()=>document.querySelector('[role=tab][data-t="wht"]').click());await p.waitForTimeout(150);
 const segs=['3','2'];
 for(const v of segs.filter(v=>/^[0-9.]+$/.test(v))){const has=await p.evaluate(v=>{const x=document.querySelector('#w3_r [data-v="'+v+'"]');if(x)x.click();return !!x},v);t(has,'버튼 '+v);await p.waitForTimeout(120);
  const cp=await p.evaluate(()=>window.n13copies.w3||'');const m=/\(1-([0-9.]+)%\)/.exec(cp);t(m&&m[1]===String(Math.round(v*11)/10),'w3 '+v+' → '+(m&&m[1]));t(!/\d\.\d{4,}/.test(cp),'w3 소수 찌꺼기 '+v)}
 const all=await p.evaluate(()=>JSON.stringify(window.n13copies));t(!/\d\.\d{6,}/.test(all),'다른 식 소수 찌꺼기 없음');
 // ② 퇴직금 산정 기간: 엑셀 식 = Calc.sev p3 (2024~2029 모든 날)
 const days=[];for(let x=Date.UTC(2024,0,1);x<=Date.UTC(2029,11,31);x+=864e5)days.push(x);
 const js=await p.evaluate(ds=>ds.map(e=>{const f=v=>new Date(v).toISOString().slice(0,10);const r=Calc.sev('2020-01-01',f(e),9e6,0,0,0);return r?r.p3:null}),days);
 let bad=[];days.forEach((e,i)=>{const xl=Math.round((e-xlStart(e))/864e5);if(xl!==js[i])bad.push(new Date(e).toISOString().slice(0,10)+' xl'+xl+' js'+js[i])});t(bad.length===0,'산정 기간 '+days.length+'일 중 불일치 '+bad.slice(0,5));
 const sp=d=>Math.round((Date.UTC(...d)-xlStart(Date.UTC(...d)))/864e5);t(sp([2027,4,31])===91&&sp([2027,4,30])===90&&sp([2026,11,31])===91&&sp([2027,2,15])===90,'손계산 5/31 91·5/30 90·12/31 91·3/15 90');
 await p.evaluate(()=>document.querySelector('[role=tab][data-t="sev"]').click());await p.waitForTimeout(150);const cs=await p.evaluate(()=>window.n13copies.sv);t(cs.includes('산정 시작일: =IF(DAY(EDATE(퇴직일,-3))<DAY(퇴직일),EDATE(퇴직일,-3)+1,EDATE(퇴직일,-3))')&&cs.includes('/(퇴직일-산정시작일)'),'sv 식');
 const g=fs.readFileSync(path.join(root,'guide/severance-pay-formula/index.html'),'utf8');t(g.includes('산정 시작일: =IF(DAY(EDATE(퇴직일,-3))&lt;DAY(퇴직일)')&&!g.includes('(퇴직일-EDATE(퇴직일,-3))')&&!g.includes('(계산기에는 없음)'),'해설 식·문장');
 for(const w of [390,1280]){const q=await b.newPage({viewport:{width:w,height:844}});q.on('pageerror',e=>errs.push(e.message));await q.goto('http://localhost:8860/guide/severance-pay-formula/');const el=await q.$('pre');await el.scrollIntoViewIfNeeded();
  const ov=await q.evaluate(()=>document.documentElement.scrollWidth-innerWidth);t(ov<=0,w+' 넘침 '+ov);await q.screenshot({path:'/tmp/claude-0/-home-claude/5e310a3a-e49c-596f-b96e-765456a8d5f0/scratchpad/n52-'+w+'.png'});await q.close()}
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-n52 ${ok}/${fail}`);process.exit(fail?1:0)})();
