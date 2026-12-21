// test-q2: 홈 바로 가기 칩·검색 검사. 사용: node build-src/test-q2.js <사이트 루트>
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');let pass=0,fail=0;const ok=(c,m)=>{c?pass++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.webp':'image/webp','.svg':'image/svg+xml','.xml':'application/xml'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,u);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0);
(async()=>{const port=srv.address().port,b=await chromium.launch();const shots=process.env.SHOTS;
for(const [w,h] of [[390,844],[360,740],[1280,800]]){const pg=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:shots?2:1});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/fonts\.(googleapis|gstatic)/,r=>r.abort());
await pg.goto(`http://localhost:${port}/`);await pg.waitForTimeout(300);
const r=await pg.evaluate(()=>{const q=document.querySelector('.q2'),inp=document.getElementById('q2_in');const chips=[...document.querySelectorAll('#q2_ul a')];const bb=inp.getBoundingClientRect();
const small=[...document.querySelectorAll('.q2 *')].filter(e=>e.offsetParent&&e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<16).length;
return{chips:chips.length,chipH:Math.min(...chips.map(a=>a.getBoundingClientRect().height)),chipBottom:Math.max(...chips.map(a=>a.getBoundingClientRect().bottom)),inpH:bb.height,inpFs:parseFloat(getComputedStyle(inp).fontSize),small,over:document.documentElement.scrollWidth-innerWidth,cards:document.querySelectorAll('main .grid a.card').length,hrefs:chips.map(a=>a.getAttribute('href'))}});
ok(r.chips===4,w+' chips 4');ok(r.chipH>=44,w+' chip h '+r.chipH);ok(r.inpH>=44,w+' input h');ok(r.inpFs>=16,w+' input fs');ok(r.small===0,w+' small text '+r.small);ok(r.over<=0,w+' overflow '+r.over);
ok(r.chipBottom<=h,w+' chips in first screen '+r.chipBottom);
for(const hr of r.hrefs)ok(fs.existsSync(path.join(root,hr,'index.html')),'chip target '+hr);
if(shots&&w!==360)await pg.screenshot({path:`${shots}/q2-home-${w}.png`});
const vis=async()=>pg.evaluate(()=>[...document.querySelectorAll('main .grid a.card')].filter(a=>a.offsetParent).map(a=>a.getAttribute('href')));
const cases=[['쿠팡',['/calc/market-fee/']],['부가세',null],['주휴',['/calc/wage/']],['4대',['/calc/four-insurance/']],['퇴직 금',['/calc/severance-pay/']],['3.3',['/calc/withholding-3-3/']],['ROAS',['/calc/roas/']],['쿠팡 수수료',['/calc/market-fee/']],['스마트스토어 수수료 계산기',['/calc/market-fee/']],['알바 주휴수당 계산',['/calc/wage/']],['프리랜서 3.3 계산',['/calc/withholding-3-3/']],['택배 부피무게',['/calc/volume-weight/']],['카드 수수료',['/calc/card-fee/']],['부가세 계산기',null],['퇴직금 계산법',['/calc/severance-pay/']]];
for(const [q,exp] of cases){await pg.fill('#q2_in',q);const v=await vis();if(exp)ok(exp.every(e=>v.includes(e))&&v.length>=1,w+' '+q+' -> '+v.join(','));else ok(v.length>=2&&v.includes('/calc/vat/'),w+' '+q+' '+v.length);
const st=await pg.evaluate(()=>({ul:document.getElementById('q2_ul').offsetParent===null,cnt:!document.getElementById('q2_cnt').hidden,x:!document.getElementById('q2_x').hidden}));ok(st.ul&&st.cnt&&st.x,w+' '+q+' state');}
await pg.fill('#q2_in','계산기');{const va=await vis();ok(va.length===r.cards,w+' 계산기만 -> '+va.length)}
 await pg.fill('#q2_in','부가세');if(shots&&w===390)await pg.screenshot({path:`${shots}/q2-search-390.png`});
await pg.fill('#q2_in','없는말zzz');const nz=await pg.evaluate(()=>({v:[...document.querySelectorAll('main .grid a.card')].filter(a=>a.offsetParent).length,nr:!document.getElementById('q2_nr').hidden,h2:[...document.querySelectorAll('main h2')].filter(e=>e.offsetParent).length}));ok(nz.v===0&&nz.nr&&nz.h2===0,w+' no result '+JSON.stringify(nz));
if(shots&&w===390)await pg.screenshot({path:`${shots}/q2-none-390.png`});
await pg.click('#q2_x');const back=await pg.evaluate(()=>({v:[...document.querySelectorAll('main .grid a.card')].filter(a=>a.offsetParent).length,ul:document.getElementById('q2_ul').offsetParent!==null,val:document.getElementById('q2_in').value}));ok(back.v===r.cards&&back.ul&&back.val==='',w+' clear '+JSON.stringify(back));
await pg.fill('#q2_in','쿠팡');await Promise.all([pg.waitForNavigation(),pg.press('#q2_in','Enter')]);ok(pg.url().endsWith('/calc/market-fee/'),w+' enter single -> '+pg.url());
const ls=await pg.evaluate(()=>{try{return Object.keys(localStorage).filter(k=>/q2/.test(k)).length}catch(e){return 0}});ok(ls===0,'no storage');
ok(errs.length===0,w+' pageerror '+errs.join('|'));await pg.close();}
await b.close();srv.close();console.log(`test-q2 ${pass}/${pass+fail}`);process.exit(fail?1:0)})();
