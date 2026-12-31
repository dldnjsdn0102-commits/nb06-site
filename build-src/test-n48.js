// test-n48 — 사용: node test-n48.js <사이트 폴더>  (patch-n47: 새 계산기 '기한 후 신고 가산세' /calc/late-filing-penalty/, app 탭 lpt)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8858);
const rd=p=>fs.readFileSync(path.join(root,p),'utf8');const page=rd('calc/late-filing-penalty/index.html');
t(/<title>기한 후 신고 가산세 계산기/.test(page)&&page.includes('rel="canonical" href="https://delocalc.com/calc/late-filing-penalty/"')&&page.includes('t=lpt"'),'쪽 머리');
t(page.includes('law.go.kr')&&page.includes('확인일 2026-12-28')&&/참고용/.test(page)&&page.includes('제47조의2')&&page.includes('제48조'),'출처·확인일·참고용');
t(!/t=vdue|부가세 납부액 계산기/.test(page),'틀 흔적 없음');
for(const [,j] of page.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)){let o=null;try{o=JSON.parse(j)}catch(e){}t(o,'JSON-LD')}
t(rd('sitemap.xml').match(/\/calc\/late-filing-penalty\/<\/loc><lastmod>2026-12-(28|31)/),'sitemap');
const home=rd('index.html');t(home.includes('href="/calc/late-filing-penalty/"')&&home.includes('계산기 34개'),'홈 카드·개수');
t(rd('sources/index.html').includes('기한 후 신고 가산세'),'기준·출처 줄');
for(const s of ['vat-payable','simplified-vat'])t(rd(`calc/${s}/index.html`).includes('href="/calc/late-filing-penalty/"'),s+'에서 연결');
const sv=fr=>fr.evaluate(()=>({out:document.getElementById('lp_out').textContent,cap:document.getElementById('lp_cap').textContent,rows:document.getElementById('lp_rows').innerText.replace(/\s+/g,' ')}));
async function open(b,url,w,errs){const ctx=await b.newContext({viewport:{width:w,height:844}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));await pg.goto(url,{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof s1link==='function');await pg.waitForTimeout(200);return {ctx,pg,fr}}
const setv=async(fr,id,v)=>{await fr.fill('#'+id,v);await fr.dispatchEvent('#'+id,'input');await fr.dispatchEvent('#'+id,'change');await fr.waitForTimeout(80)};

// 독립 기준: 민법 제157조·160조 — 기한 다음 날부터, 마지막 달에 해당일 있으면 그 전날, 없으면 그 달 말일
function ref(due,k){const [y,m,d]=due.split('-').map(Number);const s=new Date(Date.UTC(y,m-1,d+1));const Y=s.getUTCFullYear(),M=s.getUTCMonth()+k,D=s.getUTCDate();const last=new Date(Date.UTC(Y,M+1,0)).getUTCDate();const e=D>last?new Date(Date.UTC(Y,M,last)):new Date(Date.UTC(Y,M,D-1));return e.toISOString().slice(0,10)}
(async()=>{const b=await chromium.launch();const errs=[];
 let {ctx,pg,fr}=await open(b,'http://localhost:8858/calc/late-filing-penalty/',390,errs);
 // 손으로 정한 값(민법 기간 계산)
 const hand=[['2027-06-30',1,'2027-07-31'],['2027-06-30',3,'2027-09-30'],['2027-06-30',6,'2027-12-31'],['2027-02-28',1,'2027-03-31'],['2028-02-29',1,'2028-03-31'],
  ['2027-01-25',1,'2027-02-25'],['2027-05-31',1,'2027-06-30'],['2027-05-31',3,'2027-08-31'],['2027-05-31',6,'2027-11-30'],['2027-01-30',1,'2027-02-28'],['2027-03-31',1,'2027-04-30'],['2027-08-30',1,'2027-09-30'],['2027-12-31',1,'2028-01-31'],['2027-07-25',6,'2028-01-25']];
 for(const [due,k,exp] of hand){t(ref(due,k)===exp,'기준식 '+due+'+'+k+' '+ref(due,k)+'≠'+exp);
  const r=await fr.evaluate(([d])=>Calc.lpt(1e6,d,d,0,'vat'),[due]);const got=k===1?r.m1:k===3?r.m3:r.m6;t(got===exp,'lpt '+due+'+'+k+' '+got+'≠'+exp)}
 // 6/30 기한 → 7/31 신고는 50%, 8/1은 30%
 const x=await fr.evaluate(()=>[Calc.lpt(3e6,'2027-06-30','2027-07-31',0,'inc'),Calc.lpt(3e6,'2027-06-30','2027-08-01',0,'inc'),Calc.lpt(3e6,'2027-02-28','2027-03-31',0,'vat')]);
 t(x[0].red===0.5&&x[0].days===31&&x[0].total===300000+Math.floor(3e6*30*22/1e5),'6/30→7/31 50% '+JSON.stringify(x[0]));
 t(x[1].red===0.3,'6/30→8/1 30%');t(x[2].red===0.5,'2/28→3/31 50%');
 // 무작위 3,000건: 기한 2026~2029 아무 날 × 늦은 날 1~250일 → 감면율이 기준식과 같은지
 const cases=[];let seed=7;const rnd=n=>{seed=(seed*1103515245+12345)%2147483648;return seed%n};
 for(let i=0;i<3000;i++){const d0=Date.UTC(2026,0,1)+rnd(1460)*864e5,f0=d0+(1+rnd(250))*864e5;const fm=v=>new Date(v).toISOString().slice(0,10);const due=fm(d0),fd=fm(f0);
  const red=fd<=ref(due,1)?0.5:fd<=ref(due,3)?0.3:fd<=ref(due,6)?0.2:0;cases.push([due,fd,red])}
 const bad=await fr.evaluate(cs=>cs.filter(([d,f,r])=>Calc.lpt(1e6,d,f,0,'vat').red!==r).slice(0,5),cases);t(bad.length===0,'무작위 3000 감면율 '+JSON.stringify(bad));
 // 엑셀 식 문구
 await setv(fr,'lp_d','2027-06-30');await setv(fr,'lp_f','2027-07-31');
 const cp=await fr.evaluate(()=>{const v=document.getElementById('lp_rows').innerText;return v});t(/7-31|07-31/.test(cp)||cp.includes('2027-07-31'),'화면 마지막 날 7/31: '+cp.replace(/\s+/g,' '));
 const html=fs.readFileSync(path.join(root,'app/index.html'),'utf8');t(html.includes('감면 1개월 마감: =IF(DAY(EDATE(기한+1,1))<DAY(기한+1),EDATE(기한+1,1),EDATE(기한+1,1)-1)')&&!html.includes('신고일<=EDATE(기한,1)'),'엑셀 식');
 t(html.includes('종합소득세 5월 31일(성실신고확인대상자 6월 30일)'),'n50 칸 안내 6/30');
 t(fs.readFileSync(path.join(root,'calc/late-filing-penalty/index.html'),'utf8').includes('7월 1일부터 세어 한 달이 7월 31일에 끝납니다'),'본문 한 줄');
 await ctx.close();
 for(const w of [390,1280]){const o=await open(b,'http://localhost:8858/calc/late-filing-penalty/',w,errs);await o.pg.screenshot({path:'/tmp/claude-0/-home-claude/5e310a3a-e49c-596f-b96e-765456a8d5f0/scratchpad/n48-'+w+'.png',fullPage:false});await o.ctx.close()}
 t(errs.length===0,'pageerror '+errs.join('|'));
 await b.close();srv.close();console.log(`test-n48 ${ok}/${fail}`);process.exit(fail?1:0)})();
