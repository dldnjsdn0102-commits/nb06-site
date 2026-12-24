// test-m2: node test-m2.js <사이트 폴더>  — 스마트스토어 공식 요율 자동 채움 검사
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.webp':'image/webp','.svg':'image/svg+xml','.xml':'text/xml','.png':'image/png'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u.endsWith('/'))u+='index.html';const f=path.join(root,u);
 if(!f.startsWith(root)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8823);
let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const enc=o=>Buffer.from(JSON.stringify(o)).toString('base64').replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
(async()=>{const b=await chromium.launch();
for(const w of [390,360,1280]){
 const pg=await b.newPage({viewport:{width:w,height:844}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8823/app/index.html?t=fee');await pg.waitForTimeout(500);
 ok(await pg.$eval('#f_ss',e=>e.hidden),w+' 처음엔 숨김');
 await pg.selectOption('#f_mk','ss');await pg.waitForTimeout(200);
 const g=async()=>pg.evaluate(()=>({h:document.getElementById('f_ss').hidden,r1:f_r1.value,r2:f_r2.value,out:f_out.textContent,vx:document.querySelector('#f_vx [aria-pressed=true]').dataset.v,note:f_mknote.textContent}));
 let s=await g();ok(!s.h&&s.r1==='1.77'&&s.r2==='2.73'&&s.vx==='ex',w+' 영세·일반 '+JSON.stringify(s));ok(s.out==='21,861원',w+' 정산 both '+s.out);ok(/2026-12-24/.test(s.note)&&/스마트스토어센터/.test(s.note),w+' 출처·확인일');
 await pg.click('#f_sh button[data-v=pay]');s=await g();ok(s.out==='21,951원',w+' 정산 pay '+s.out);
 await pg.click('#f_sh button[data-v=both]');await pg.selectOption('#f_ssg','g');await pg.selectOption('#f_ssi','bsm');s=await g();ok(s.r1==='3.3'&&s.r2==='1.82'&&s.out==='21,705원',w+' 일반·브랜드링크 '+JSON.stringify(s));
 const m=await pg.evaluate(()=>{const W=document.documentElement.clientWidth;const r=[];for(const id of ['f_ssg','f_ssi']){const e=document.getElementById(id);const c=e.getBoundingClientRect();r.push({h:c.height,fs:parseFloat(getComputedStyle(e).fontSize),right:c.right<=W+0.5})}
   const ls=[...document.querySelectorAll('#f_ss label, #f_ss .hint')].map(e=>parseFloat(getComputedStyle(e).fontSize));return {r,minL:Math.min(...ls),over:document.documentElement.scrollWidth>W}});
 ok(m.r.every(x=>x.h>=44&&x.fs>=16&&x.right),w+' select 44px·16px '+JSON.stringify(m.r));ok(m.minL>=13,w+' 라벨 글씨 '+m.minL);ok(!m.over,w+' 가로 넘침');
 const fit=await pg.evaluate(()=>{const c=document.createElement('canvas').getContext('2d');const bad=[];for(const id of ['f_ssg','f_ssi']){const e=document.getElementById(id);const cs=getComputedStyle(e);c.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;const inner=e.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight)-4;for(const o of e.options){if(c.measureText(o.text).width>inner)bad.push(o.text)}}return bad});
 ok(fit.length===0,w+' 선택지 글자 잘림 '+fit.join('|'));
 if(w===390)await pg.screenshot({path:'/home/claude/m2/m2-390.png',clip:{x:0,y:0,width:390,height:844}}),await pg.evaluate(()=>f_mk.scrollIntoView()),await pg.waitForTimeout(100),await pg.screenshot({path:'/home/claude/m2/m2-390b.png'});
 await pg.selectOption('#f_mk','toss');s=await g();ok(s.h&&s.r2==='8',w+' 토스로 바꾸면 숨김');
 await pg.selectOption('#f_mk','own');s=await g();ok(s.h,w+' 직접 입력 숨김');
 // 결과 링크 복원
 const v=enc({t:'fee',i:{f_mk:'ss',f_ssg:'m1',f_ssi:'ss',f_p:'20,000',f_s:'3,000',f_r1:'2.33',f_r2:'2.73'},s:{fvx:'ex',fsh:'both'}});
 await pg.goto('http://localhost:8823/app/index.html?t=fee&v='+v);await pg.waitForTimeout(500);s=await g();
 const gsel=await pg.$eval('#f_ssg',e=>e.value);ok(!s.h&&gsel==='m1'&&s.r1==='2.33'&&/스마트스토어 공식/.test(s.note),w+' 링크 복원 '+JSON.stringify(s));
 // 계산기 쪽(iframe)
 await pg.goto('http://localhost:8823/calc/market-fee/');await pg.waitForTimeout(800);const fr=pg.frames().find(f=>/app\/index/.test(f.url()));
 ok(!!fr,w+' iframe');if(fr){await fr.selectOption('#f_mk','ss');await pg.waitForTimeout(200);ok(await fr.$eval('#f_out',e=>e.textContent)==='21,861원',w+' iframe 정산')}
 ok((await pg.content()).includes('스마트스토어·쿠팡 수수료는 어떻게 넣나요?'),w+' FAQ 갱신');
 ok(errs.length===0,w+' pageerror '+errs.join('|'));await pg.close()}
await b.close();srv.close();console.log('test-m2',pass+'/'+(pass+fail));process.exit(fail?1:0)})();
