// test-n29 — 사용: node test-n29.js <사이트 폴더> [캡처 폴더]  (patch-n29: 해설 '연장근로수당 계산법' + 노동절 문장)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);const shot=process.argv[3]||'';let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8849);
const rd=p=>fs.readFileSync(path.join(root,p),'utf8');
const G=rd('guide/overtime-pay-calculation/index.html');
t(G.includes('rel="canonical" href="https://delocalc.com/guide/overtime-pay-calculation/"')&&(G.match(/<h1>/g)||[]).length===1,'머리·h1 1개');
const desc=(G.match(/name="description" content="([^"]*)"/)||[])[1]||'';t(desc.length>=50&&desc.length<=160,'설명 길이 '+desc.length);
const title=(G.match(/<title>([^<]*)<\/title>/)||[])[1]||'';t(/^연장근로수당 계산법/.test(title),'제목 검색어 앞');
for(const m of G.matchAll(/<script type="application\/ld\+json">(.*?)<\/script>/gs)){try{JSON.parse(m[1]);ok++}catch(e){t(false,'JSON-LD '+e.message)}}
t(G.includes('확인일 2026-12-24')&&G.includes('참고용')&&G.includes('제56조')&&G.includes('제6조')&&G.includes('easylaw.go.kr'),'출처·확인일·참고용');
const body=G.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ');const text=body.split('바로 계산하기')[0];t(text.replace(/\s/g,'').length>=1500,'본문 길이 '+text.replace(/\s/g,'').length);
for(const s of ['16,050원','5,350원','21,400원','139,482원','278,964원','418,446원','557,928원','836,892원','92,988원','185,976원','371,952원','46,494원','64,200원','85,600원','171,200원','53,500원','86,124원','374,231원','14,354원'])t(G.includes(s),'숫자 '+s);
t(!G.includes('근로자의 날)도 유급휴일'),'옛 문장 없음');
t(rd('guide/index.html').includes('href="/guide/overtime-pay-calculation/"')&&rd('guide/index.html').includes('<span class="badge">81개</span>'),'해설 목록 카드·개수');
const gn=(rd('guide/index.html').match(/<a class="card" href="\/guide\//g)||[]).length;t(gn===fs.readdirSync(path.join(root,'guide')).filter(d=>fs.existsSync(path.join(root,'guide',d,'index.html'))).length,'목록 카드 수 = 해설 폴더 수 '+gn);
t(rd('index.html').includes('해설 81개'),'홈 설명 개수');
t(rd('sitemap.xml').includes('<loc>https://delocalc.com/guide/overtime-pay-calculation/</loc>'),'sitemap');
t(rd('calc/index.html').includes('href="/guide/overtime-pay-calculation/"'),'/calc/ 목록 연결');
const C=rd('calc/overtime-pay/index.html');t(C.includes('href="/guide/overtime-pay-calculation/"')&&C.includes('노동절(5월 1일, 예전 이름 근로자의 날)')&&!C.includes('근로자의 날(5월 1일)도 유급휴일'),'계산기 쪽 연결·노동절');
t(rd('calc/wage/index.html').includes('/guide/overtime-pay-calculation/')&&rd('calc/four-insurance/index.html').includes('/guide/overtime-pay-calculation/'),'l1 역링크');
// 해설 안 링크가 모두 실제 파일
for(const m of G.matchAll(/href="(\/[^"#?]*)"/g)){const f=path.join(root,m[1]);t(fs.existsSync(f)&&(fs.statSync(f).isFile()||fs.existsSync(path.join(f,'index.html'))),'링크 '+m[1])}
(async()=>{const b=await chromium.launch();const errs=[];
 // 계산기 식과 해설 숫자 대조
 const ctx=await b.newContext({viewport:{width:390,height:844}});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8849/calc/overtime-pay/',{waitUntil:'load'});const fr=pg.frame({url:/\/app\/index\.html/})||pg.mainFrame();await fr.waitForFunction(()=>typeof Calc==='object'&&Calc.ovt);
 const c=await fr.evaluate(()=>{const O=Calc.ovt;const r={};for(const e of [2,4,6,8,12]){r['b'+e]=O(10700,e,0,0,0,'5','w');r['s'+e]=O(10700,e,0,0,0,'4','w')}r.en=O(10700,5,1,0,0,'5','w');r.h=O(10700,0,0,8,2,'5','w');r.sm=O(10700,5,0,0,0,'4','w');r.mo=O(3000000/209,4,0,0,0,'5','w');return r});
 const want={2:[32100,139482,92988],4:[64200,278964,185976],6:[96300,418446,278964],8:[128400,557928,371952],12:[192600,836892,557928]};
 for(const e in want){const [w,m,s]=want[e];t(c['b'+e].total===w&&c['b'+e].month===m&&c['s'+e].month===s&&c['b'+e].monthPrem===m-s,`표 ${e}시간 `+JSON.stringify([c['b'+e].total,c['b'+e].month,c['s'+e].month,c['b'+e].monthPrem]))}
 t(c.en.total===85600&&c.h.total===171200&&c.sm.total===53500,'예시 3개');t(c.mo.total===86124&&c.mo.month===374231,'월급 300만 예시 '+[c.mo.total,c.mo.month]);
 await ctx.close();
 for(const w of [390,1280]){const p2=await b.newPage({viewport:{width:w,height:900}});p2.on('pageerror',e=>errs.push(e.message));await p2.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
  await p2.goto('http://localhost:8849/guide/overtime-pay-calculation/',{waitUntil:'load'});
  const ov=await p2.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);t(ov<=0,`넘침 ${w} ${ov}`);
  if(shot){fs.mkdirSync(shot,{recursive:true});await p2.screenshot({path:`${shot}/n29-guide-${w}.png`,fullPage:true})}
  await p2.goto('http://localhost:8849/guide/',{waitUntil:'load'});const ov3=await p2.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);t(ov3<=0,`목록 넘침 ${w}`);
  await p2.close()}
 t(errs.length===0,'pageerror '+errs.join(' | '));
 await b.close();srv.close();console.log(`test-n29: ${ok} 통과 / ${fail} 실패`);process.exit(fail?1:0)})();
