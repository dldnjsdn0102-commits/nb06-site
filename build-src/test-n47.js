// test-n47 — 사용: node test-n47.js <사이트 폴더>  (patch-n47: 새 계산기 '기한 후 신고 가산세' /calc/late-filing-penalty/, app 탭 lpt)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8857);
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
(async()=>{const b=await chromium.launch();const errs=[];
 let {ctx,pg,fr}=await open(b,'http://localhost:8857/calc/late-filing-penalty/',390,errs);
 const c=await fr.evaluate(()=>{const L=Calc.lpt;return {a:L(1e6,'2027-01-25','2027-02-04',0,'vat'),b31:L(1e6,'2027-01-25','2027-02-25',0,'vat'),b32:L(1e6,'2027-01-25','2027-02-26',0,'vat'),c:L(1e6,'2027-01-25','2027-03-06',0,'vat'),d:L(1e6,'2027-01-25','2027-04-25',0,'vat'),e:L(1e6,'2027-01-25','2027-05-05',0,'vat'),f:L(1e6,'2027-01-25','2027-07-25',0,'vat'),g:L(1e6,'2027-01-25','2027-08-25',0,'vat'),
  i:L(3e6,'2027-05-31','2027-06-30',0,'inc'),i2:L(3e6,'2027-05-31','2027-07-01',0,'inc'),r:L(5e5,'2027-05-31','2027-06-10',1e9,'inc'),rv:L(5e5,'2027-05-31','2027-06-10',1e9,'vat'),h:L(5e5,'2027-01-25','2027-08-25',0,'vat'),
  on:L(1e6,'2027-01-25','2027-01-25',0,'vat'),early:L(1e6,'2027-01-25','2027-01-10',0,'vat'),bad:L(1e6,'','2027-01-10',0,'vat'),neg:L(-5,'2027-01-25','2027-02-04',-3,'inc'),z:L(0,'2027-01-25','2027-02-04',0,'vat'),leap:L(1e6,'2028-01-31','2028-02-29',0,'vat'),leap2:L(1e6,'2028-01-31','2028-03-01',0,'vat')}});
 t(c.a.nf===100000&&c.a.lp===1980&&c.a.total===101980&&c.a.pay===1101980&&c.a.ld===9&&c.a.days===10&&c.a.later===1540,'예시1 '+JSON.stringify(c.a));
 t(c.b31.total===106600&&c.b31.red===0.5&&c.b32.red===0.3,'1개월 경계(2/25 50%, 2/26 30%)');
 t(c.c.total===148580&&c.d.total===159580&&c.d.red===0.3&&c.e.total===181780&&c.f.total===199600&&c.f.red===0.2&&c.g.total===246420&&c.g.red===0,'표 '+[c.c.total,c.d.total,c.e.total,c.f.total,c.g.total]);
 t(c.i.red===0.5&&c.i.total===319140&&c.i2.red===0.3,'5/31→6/30 한 달(말일 처리)');
 t(c.r.base===700000&&c.r.nf===350000&&c.r.total===350990&&c.r.useRev&&c.rv.base===100000&&!c.rv.useRev,'수입금액 비교(종소세만)');
 t(c.h.days===212&&c.h.total===123210,'예시4');
 t(!c.on.late&&c.on.total===0&&!c.early.late&&c.bad===null,'기한 안·날짜 없음');
 t(c.neg.total===0&&c.z.total===0,'음수·0');
 t(c.leap.red===0.5&&c.leap2.red===0.3,'윤년 1/31→2/29');
 let s=await sv(fr);t(s.out==='101,980원'&&/기한 뒤 10일/.test(s.cap)&&/50% 감면/.test(s.cap)&&/1,540원 더/.test(s.cap)&&/납부지연 \(9일\) 1,980원/.test(s.rows)&&/세금\+가산세 함께 1,101,980원/.test(s.rows)&&/50% 감면 마지막 날 2027-02-25/.test(s.rows),'기본 화면 '+JSON.stringify(s));
 await setv(fr,'lp_f','2027-01-25');s=await sv(fr);t(s.out==='0원'&&/기한 안/.test(s.cap),'기한 안 화면 '+JSON.stringify(s));
 await setv(fr,'lp_f','2027-06-10');await setv(fr,'lp_d','2027-05-31');await setv(fr,'lp_t','50만');await setv(fr,'lp_r','10억');s=await sv(fr);t(s.out==='50,990원','부가세면 수입금액 무시 '+s.out);
 await fr.click('#lp_k [data-v="inc"]');await pg.waitForTimeout(100);s=await sv(fr);t(s.out==='350,990원'&&/수입금액 0.07%/.test(s.rows),'종소세 수입금액 '+JSON.stringify(s));
 const link=await fr.evaluate(()=>s1link());const o2=await open(b,link.replace('https://delocalc.com','http://localhost:8857'),390,errs);const s2=await sv(o2.fr);t(s2.out===s.out&&s2.rows===s.rows&&s2.cap===s.cap,'공유 복원 '+JSON.stringify(s2));await o2.ctx.close();
 const cp=rd('app/index.html');t(/EDATE\(기한\+1,1\)/ /*n48: 민법 기간 계산 식으로 바뀜*/.test(cp)&&cp.includes("수입금액*0.0007"),'엑셀 수식');
 await ctx.close();
 for(const w of [390,1280]){const o=await open(b,'http://localhost:8857/calc/late-filing-penalty/',w,errs);const ov=await o.pg.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);t(ov<=0,`넘침 ${w} ${ov}`);
  const ov2=await o.fr.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);t(ov2<=0,`계산기 넘침 ${w} ${ov2}`);
  const D='/tmp/claude-0/n47';fs.mkdirSync(D,{recursive:true});await o.pg.screenshot({path:`${D}/n47-${w}.png`}).catch(()=>{});await o.fr.evaluate(()=>document.getElementById('lp_rows').scrollIntoView({block:'center'}));await o.pg.waitForTimeout(100);await o.pg.screenshot({path:`${D}/n47-${w}-rows.png`}).catch(()=>{});
  await o.pg.evaluate(()=>document.querySelector('.x1 table').scrollIntoView({block:'center'}));await o.pg.waitForTimeout(100);await o.pg.screenshot({path:`${D}/n47-${w}-table.png`}).catch(()=>{});await o.ctx.close()}
 t(errs.length===0,'pageerror '+errs.join(';'));
 await b.close();srv.close();console.log(`test-n47 ${ok}/${fail}`);process.exit(fail?1:0)})();
