// test-n25 — 사용: node test-n25.js <사이트 폴더>
// 관점 ⑨ '기준·출처' 최신성: /sources/ 표의 출처 주소마다 계산기 화면(app·calc/*)에 같은 주소가 있으면
// 그 화면의 가장 늦은 확인일 = 표의 확인일, 첫 문장이 스마트스토어를 '공식 요율표 없음'으로 적지 않음,
// 계산기가 공식 요율을 채우는 마켓(스마트스토어·토스쇼핑)과 퇴직금·연차 근거가 표에 있음, 390·1280 가로 넘침 0·pageerror 0
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const S=fs.readFileSync(path.join(root,'sources/index.html'),'utf8');
const ent=s=>s.replace(/&amp;/g,'&');
const rows=[...S.matchAll(/<div class="src"><b>([^]*?)<\/b><span>([^]*?)<\/span><a href="([^"]+)"/g)].map(m=>({t:m[1],meta:m[2],url:ent(m[3]),d:(m[2].match(/확인일 (\d{4}-\d\d-\d\d)/)||[])[1]}));
ok(rows.length>=20,'표 줄 수 '+rows.length);rows.forEach(r=>ok(!!r.d,'확인일 없음 '+r.t));
const lead=(S.match(/<p class="lead">([^]*?)<\/p>/)||[])[1]||'';
ok(!/요율표가 없는 마켓\(스마트스토어/.test(lead)&&!/찾지 못한 마켓\([^)]*스마트스토어/.test(lead),'첫 문장 스마트스토어 모순');
['sell.smartstore.naver.com','shopping-docs.toss.im','faqView.do?seqRepeat=89','newsId=148940502','kakaobusiness'].forEach(k=>ok(rows.some(r=>r.url.includes(k)),'표에 없음 '+k));
// 계산기 화면 쪽 (주소 → 확인일들): 출처 줄 한 덩어리(.src / srcline / 마켓 안내 문자열) 안의 a href 와 '확인일'
const pages=['app/index.html',...fs.readdirSync(path.join(root,'calc')).filter(d=>fs.existsSync(path.join(root,'calc',d,'index.html'))).map(d=>'calc/'+d+'/index.html')];
const seen={};
for(const p of pages){const h=fs.readFileSync(path.join(root,p),'utf8');
 for(const m of h.matchAll(/확인일 (\d{4}-\d\d-\d\d)/g)){const seg=h.slice(Math.max(0,m.index-1500),m.index);const cut=Math.max(seg.lastIndexOf('class="src"'),seg.lastIndexOf('class="srcline"'),seg.lastIndexOf("',\n"),seg.lastIndexOf('확인일 '));
  const part=seg.slice(cut<0?0:cut);for(const a of part.matchAll(/href="([^"]+)"/g)){const u=ent(a[1]);(seen[u]=seen[u]||[]).push(m[1]+' '+p)}}}
let cmp=0;for(const r of rows){const s=seen[r.url];if(!s)continue;cmp++;const mx=s.map(x=>x.slice(0,10)).sort().pop();ok(mx===r.d,'확인일 다름 '+r.url+' 표 '+r.d+' / 화면 '+mx+' ('+s.filter(x=>x.startsWith(mx))[0]+')')}
ok(cmp>=12,'비교한 주소 수 '+cmp);
// 화면에서 표보다 늦은 확인일 / 표에 같은 출처가 있는데 화면이 더 이른 날짜(오래된 표시) 찾기
for(const r of rows){const s=seen[r.url];if(!s)continue;for(const x of s)ok(x.slice(0,10)<=r.d,'화면이 표보다 늦음 '+x)}
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end('nf')}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,async()=>{
 const port=srv.address().port;const b=await chromium.launch();const errs=[];
 for(const w of [390,1280]){const pg=await b.newPage({viewport:{width:w,height:900}});pg.on('pageerror',e=>errs.push(String(e)));
  await pg.goto('http://localhost:'+port+'/sources/');const ov=await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth);ok(ov<=0,w+' 가로 넘침 '+ov);
  const n=await pg.$$eval('.src',e=>e.length);ok(n===rows.length,w+' 화면 줄 수');
  if(process.env.SHOT)await pg.screenshot({path:process.env.SHOT+'/n25-'+w+'.png',fullPage:true});
  for(const u of ['/calc/card-fee/','/app/']){await pg.goto('http://localhost:'+port+u);await pg.waitForTimeout(300)}
  await pg.close()}
 ok(errs.length===0,'pageerror '+errs.join(' | '));await b.close();srv.close();console.log('test-n25',pass+'/'+fail);process.exit(fail?1:0)});
