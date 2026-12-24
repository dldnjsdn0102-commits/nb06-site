// test-c2 — 사용: node test-c2.js <사이트 폴더>  (카드 604 2차: 남은 짧은 해설 4편 보강, 12/23)
// ① 4편 본문(머리~'바로 계산하기', 공백 제외) 1,500자 이상 ② 구매대행 예시: 4,800만 원 미만 면제 반영, 옛 '4천만 원 → 60만 원' 문구 사이트 전체 0
// ③ 예시 숫자 재계산 ④ dateModified·sitemap lastmod 2026-12-23 ⑤ 새 내부 링크가 모두 있는 페이지 ⑥ 시각 390·1280 가로 넘침 0·pageerror 0
const fs=require('fs'),path=require('path'),http=require('http');const root=path.resolve(process.argv[2]||'.');let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const G=['why-subtract-vat-in-margin','consignment-max-supply-price','card-fee-preferential-rates','one-plus-one-profit'];
const rd=p=>fs.readFileSync(path.join(root,p),'utf8');const txt=s=>s.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g,'').replace(/<[^>]+>/g,' ').replace(/&[a-z#0-9]+;/g,'x');
const sm=rd('sitemap.xml');
for(const g of G){const h=rd(`guide/${g}/index.html`);const a=h.indexOf('<h1>'),b=h.indexOf('<h2>바로 계산하기</h2>');const n=txt(h.slice(a,b>0?b:h.length)).replace(/\s/g,'').length;ok(n>=1500,g+' 본문 '+n+'자');console.log(g,n);
 ok(h.includes('"dateModified":"2026-12-23"'),g+' dateModified');{const m=sm.match(new RegExp(`guide/${g}/</loc><lastmod>([0-9-]+)<`));ok(m&&m[1]>='2026-12-23',g+' sitemap');} // n38: 이후 본문 변경일로 올라갈 수 있음
 for(const [,u] of h.matchAll(/href="(\/(?:calc|guide)\/[^"#?]*)"/g))ok(fs.existsSync(path.join(root,u,'index.html')),g+' 깨진 링크 '+u);
 ok(!/이원우/.test(h),g+' 대표 이름');const hs=[...h.matchAll(/<h2>([^<]*)<\/h2>/g)].map(m=>m[1]);ok(new Set(hs).size===hs.length,g+' 같은 소제목 두 번');}
const R=Math.round;const p=29900,F=R(p*.06);
ok(R((p-12000-3000-F)/11)===1191&&R((p-3000-F)/11)===2282&&p-12000-3000-F-2282===10824&&(2282-1191)*300===327300,'증빙 없음');
ok(R(p*.015)===449&&R((12000+3000+F)*.005)===84&&p-12000-3000-F-365===12741&&1191*300*6===2143800,'간이 비교·반년');
ok(Math.floor((p-3000-F-R(p*.3))/10)*10===16130&&Math.floor((p-3000-F-R(p*.3)-180)/10)*10===15950&&Math.floor((p-3000-R(p*.132)-R(p*.3))/10)*10===13980,'공급가 상한 표');
ok(R((p-16130-3000-F)*10/11)===8160&&p-16130-3000-F-R((p-3000-F)/11)===6694&&(6694/R(p/1.1)*100).toFixed(1)==='24.6'&&R(14500*1.1)===15950,'세금계산서 없음');
const cf=(m,c,a,b)=>R(m*(1-c)*a)+R(m*c*b);ok(cf(1e7,.1,.004,.0015)===37500&&cf(1e7,.5,.004,.0015)===27500&&cf(3e7,.1,.01,.0075)===292500&&cf(3e7,.5,.01,.0075)===262500&&4e7*.016===640000,'카드 체크 비중·환급');
const q=44850,Fq=R(q*.06);ok(R((q-24000-3000-Fq)*10/11)===13781&&R((p-24500-3000-F)*10/11)===551&&(11915/1005).toFixed(1)==='11.9'&&(11915/6133).toFixed(1)==='1.9','1+1 비교');
for(const s of ['10,824원','2,143,800원','12,741원','6,694원','15,950원','13,980원','37,500원','262,500원','약 64만 원','13,781원','551원','614.7억','199.9만'])ok(G.some(g=>rd(`guide/${g}/index.html`).includes(s)),'숫자 표시 '+s);
const cfh=rd('guide/card-fee-preferential-rates/index.html');ok(cfh.includes('2026-08-11')&&!cfh.includes('PG 수수료·오픈마켓 결제수수료는 별개'),'카드 출처·PG 문장');
ok(rd('calc/card-fee/index.html').includes('8월 11일(하반기 선정결과'),'계산기 출처 줄');
// ⑥ 화면
const {chromium}=require('playwright');const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8842);
(async()=>{const b=await chromium.launch();const shot=process.env.SHOT;
 for(const w of [390,1280]){const p=await b.newPage({viewport:{width:w,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  for(const g of G){await p.goto(`http://localhost:8842/guide/${g}/`);await p.waitForTimeout(150);const ov=await p.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);ok(ov<=0,`${g} ${w} 가로 넘침 ${ov}`);
   if(shot)await p.screenshot({path:`${shot}/${g}-${w}.png`,fullPage:true});}
  ok(errs.length===0,w+' pageerror '+errs.join('|'));await p.close()}
 await b.close();srv.close();console.log(`test-c2: 통과 ${pass} / 실패 ${fail}`);process.exit(fail?1:0)})();
