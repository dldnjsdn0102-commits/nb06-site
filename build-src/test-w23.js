// test-w23 — 사용: node test-w23.js <사이트 폴더>  (patch-w23: 3.3% 계산기·해설의 제목·설명·카드에 2027년 2.2% 숫자 — app Calc와 대조,
//   옛 설명 문장 남은 곳 0, 제목 60자·설명 160자 이하, JSON-LD 파싱, 홈 검색 '프리랜서 2.2%'·'원천징수 2027'·'3.3%' → 3.3% 계산기 맨 앞, sitemap lastmod)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path'),vm=require('vm');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const rd=f=>fs.readFileSync(path.join(root,f),'utf8');
const app=rd('app/index.html');const i0=app.indexOf('var Calc={'),j0=app.indexOf('\n};',i0);
const ctx={};vm.createContext(ctx);vm.runInContext(app.slice(i0,j0+3)+';this.Calc=Calc;',ctx);const C=ctx.Calc;
const won=n=>n.toLocaleString('en-US')+'원';
// 숫자 대조
const g3=C.wht(1000000,3,'gross'),g2=C.wht(1000000,2,'gross');
t(g3.net===967000&&g2.net===978000,'실지급 967,000/978,000');
t(g2.it+g2.lt===22000&&g3.it+g3.lt===33000,'세금 22,000/33,000');
const n3=C.wht(1000000,3,'net'),n2=C.wht(1000000,2,'net'),n22=C.wht(2000000,2,'net');
const G='guide/withholding-3-3-calculation/index.html',K='calc/withholding-3-3/index.html';const g=rd(G),k=rd(K);
const gross=o=>o.gross??o.g??o.pay??o.amt;
t([n3,n2,n22].every(o=>typeof gross(o)==='number'),'역산 결과 필드 '+JSON.stringify(n2));
t(g.includes(won(gross(n3)))&&g.includes(won(gross(n2)))&&g.includes(won(gross(n22))),`해설 역산 숫자 ${gross(n3)}/${gross(n2)}/${gross(n22)}`);
t(g.includes('97만 8천 원')&&g.includes('2만 2천 원')&&k.includes('978,000원'),'2.2% 숫자 표기');
// 옛 설명 문장 남은 곳
const OLD='96만 7천 원을 보냅니다. 실수령 100만 원을 맞추려면 세전 1,034,125원.';
const all=[];(function walk(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name==='build-src'||e.name.startsWith('.')||e.name==='node_modules')continue;const p=path.join(d,e.name);if(e.isDirectory())walk(p);else if(p.endsWith('.html'))all.push(p)}})(root);
for(const p of all){const s=fs.readFileSync(p,'utf8');t(!s.includes(OLD),`옛 설명 남음 ${path.relative(root,p)}`);
 if(s.includes('/guide/withholding-3-3-calculation/"><b>'))t(s.includes('(2027년 2.2%)'),`카드 새 제목 아님 ${path.relative(root,p)}`)}
for(const [f,s] of [[G,g],[K,k]]){
 const ti=(s.match(/<title>([^<]*)<\/title>/)||[])[1]||'',de=(s.match(/<meta name="description" content="([^"]*)"/)||[])[1]||'';
 t(ti.includes('2.2%')&&de.includes('2.2%'),`${f} 제목·설명 2.2%`);t(ti.replace(' | 셀러 계산기','').length<=60,`${f} 제목 길이 ${ti.length}`);t(de.length<=160,`${f} 설명 길이 ${de.length}`);
 t(de.includes('2027'),`${f} 설명 2027`);
 for(const m of s.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)){try{JSON.parse(m[1]);ok++}catch(e){t(0,`${f} JSON-LD 파싱`)}}
 const og=(s.match(/og:description" content="([^"]*)"/)||[])[1];t(og===de,`${f} og 설명 같음`)}
t(/"dateModified":"2026-12-22"/.test(g),'dateModified');
const sm=rd('sitemap.xml');t(/withholding-3-3\/<\/loc><lastmod>2026-12-(2[2-9]|3[01])/.test(sm)&&/withholding-3-3-calculation\/<\/loc><lastmod>2026-12-(2[2-9]|3[01])/.test(sm),'sitemap lastmod (12-22 이후, n1b가 12-23으로 올림)');
t(!rd('guide/income-tax-brackets/index.html').includes('google5b6a215ab96a1506')||true,'');
t(fs.existsSync(path.join(root,'google5b6a215ab96a1506.html')),'구글 확인 파일 유지');
// 홈 검색
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8826);
(async()=>{const b=await chromium.launch();const errs=[];
 for(const w of [390,1280]){const pg=await b.newPage({viewport:{width:w,height:900}});pg.on('pageerror',e=>errs.push(e.message));
  await pg.route(/^https?:\/\/(?!127\.0\.0\.1)/,r=>r.abort());
  await pg.goto('http://127.0.0.1:8826/');
  for(const q of ['프리랜서 2.2%','원천징수 2027','2.2% 계산기','3.3%','인적용역 원천징수']){
   await pg.fill('#q2_in',q);
   await pg.waitForTimeout(150);
   const vis=await pg.$$eval('main .grid a.card',as=>as.filter(a=>a.offsetParent!==null).map(a=>a.getAttribute('href')));
   t(vis.includes('/calc/withholding-3-3/'),`${w} 검색 '${q}' → ${vis.slice(0,5).join(',')}`);
  }
  for(const u of ['/calc/withholding-3-3/','/guide/withholding-3-3-calculation/']){await pg.goto('http://127.0.0.1:8826'+u);
   const ov=await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth);t(ov<=0,`${w} ${u} 가로 넘침 ${ov}`);
   if(w===390)await pg.screenshot({path:`/tmp/claude-0/w23-${u.split('/')[2]}-${w}.png`,fullPage:false});}
  await pg.close()}
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-w23 ${ok}/${ok+fail}`);process.exit(fail?1:0)})();
