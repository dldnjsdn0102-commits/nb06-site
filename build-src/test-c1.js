// test-c1 — 사용: node test-c1.js <사이트 폴더>  (카드 604 1차: 짧은 해설 4편 보강, 12/23)
// ① 4편 본문(머리~'바로 계산하기', 공백 제외) 1,500자 이상 ② 구매대행 예시: 4,800만 원 미만 면제 반영, 옛 '4천만 원 → 60만 원' 문구 사이트 전체 0
// ③ 예시 숫자 재계산 ④ dateModified·sitemap lastmod 2026-12-23 ⑤ 새 내부 링크가 모두 있는 페이지 ⑥ 시각 390·1280 가로 넘침 0·pageerror 0
const fs=require('fs'),path=require('path'),http=require('http');const root=path.resolve(process.argv[2]||'.');let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const G=['overseas-purchasing-agent-vat','where-to-check-market-fees','margin-excel-formulas','which-calculator'];
const rd=p=>fs.readFileSync(path.join(root,p),'utf8');const txt=s=>s.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g,'').replace(/<[^>]+>/g,' ').replace(/&[a-z#0-9]+;/g,'x');
const sm=rd('sitemap.xml');
for(const g of G){const h=rd(`guide/${g}/index.html`);const a=h.indexOf('<h1>'),b=h.indexOf('<h2>바로 계산하기</h2>');const n=txt(h.slice(a,b>0?b:h.length)).replace(/\s/g,'').length;ok(n>=1500,g+' 본문 '+n+'자');console.log(g,n);
 ok(h.includes('"dateModified":"2026-12-23"'),g+' dateModified');{const m=sm.match(new RegExp(`guide/${g}/</loc><lastmod>([0-9-]+)<`));ok(m&&m[1]>='2026-12-23',g+' sitemap');} // n38: 이후 본문 변경일로 올라갈 수 있음
 for(const [,u] of h.matchAll(/href="(\/(?:calc|guide)\/[^"#?]*)"/g))ok(fs.existsSync(path.join(root,u,'index.html')),g+' 깨진 링크 '+u);
 ok(!/이원우/.test(h),g+' 대표 이름');const hs=[...h.matchAll(/<h2>([^<]*)<\/h2>/g)].map(m=>m[1]);ok(new Set(hs).size===hs.length,g+' 같은 소제목 두 번');}
const ov=rd('guide/overseas-purchasing-agent-vat/index.html');ok(ov.includes('4,800만 원 미만이라 납부 면제')&&ov.includes('<b>0원</b>'),'면제 줄');
(function walk(d){for(const f of fs.readdirSync(d)){if(f==='.git'||f==='build-src')continue;const p=path.join(d,f);if(fs.statSync(p).isDirectory())walk(p);else if(f.endsWith('.html'))ok(!fs.readFileSync(p,'utf8').includes('연 매출 4천만 원이면 매출세액 60만 원'),'옛 문구 '+p)}})(root);
// ③ 숫자
const R=Math.round;ok(8e7*.15*.1===1200000&&1200000-6e7*.005===900000&&1e8*.15*.1-7e7*.005===1150000&&4e7*.15*.1===600000,'구매대행 표');
ok(R(29900*.12)===3588&&R(29900*.12*1.1)===3947&&(3947-3588)*300===107700&&R(27000*.08*1.1)===2376&&R(30000*.08*1.1)===2640&&(352000/3e6*100).toFixed(2)==='11.73','마켓 수수료 예시');
const F=R(29900*.06*1.1),H=R((29900-12000-3000-F)*10/11),Gx=R(29900*10/11);ok(F===1973&&H===11752&&(H/Gx*100).toFixed(1)==='43.2','엑셀 VAT 별도 F·H·I');
const K=Math.ceil(15000/(1-.06*1.1-.3)/10)*10;ok(K===23660,'K '+K);const F2=R(K*.066),H2=R((K-15000-F2)*10/11),G2=R(K*10/11);ok((H2/G2*100).toFixed(1)==='30.0','K 검산 '+(H2/G2));
for(const s of ['1,973원','23,660원','11,752원','43.2%','3,947원','107,700원','2,376원','11.73%','1,200,000원','900,000원','1,150,000원'])ok(G.some(g=>rd(`guide/${g}/index.html`).includes(s)),'숫자 표시 '+s);
// ⑥ 화면
const {chromium}=require('playwright');const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8841);
(async()=>{const b=await chromium.launch();const shot=process.env.SHOT;
 for(const w of [390,1280]){const p=await b.newPage({viewport:{width:w,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  for(const g of G){await p.goto(`http://localhost:8841/guide/${g}/`);await p.waitForTimeout(150);const ov=await p.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);ok(ov<=0,`${g} ${w} 가로 넘침 ${ov}`);
   if(shot)await p.screenshot({path:`${shot}/${g}-${w}.png`,fullPage:true});}
  ok(errs.length===0,w+' pageerror '+errs.join('|'));await p.close()}
 await b.close();srv.close();console.log(`test-c1: 통과 ${pass} / 실패 ${fail}`);process.exit(fail?1:0)})();
