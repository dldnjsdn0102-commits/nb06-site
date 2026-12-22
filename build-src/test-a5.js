// test-a5 — 사용: node test-a5.js <사이트 폴더>  (관점 ⑤ 공유 링크 복원 × 2027-01-01 연도 전환: 시계를 바꿔 기본값과 공유 링크 우선순위 확인)
// ① 2026-12-31 23:59:30 KST 새로 열기 → 3.3% 탭 3%, 최저임금·4대보험 2026 ② 2027-01-01 00:00:30 KST 새로 열기 → 2%·2027·10,700원
// ③ 2026년에 만든 공유 링크(3%·2026 선택)를 2027년에 열면 링크의 선택이 그대로(결과 글자 같음) ④ 2027년에 만든 링크를 열어도 같음 ⑤ pageerror 0
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.json':'application/json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let f=path.join(root,p);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8825);
const T26=new Date('2026-12-31T23:59:30+09:00'),T27=new Date('2027-01-01T00:00:30+09:00');
const tabs=[['wht','w3_r'],['wage','w_y'],['ins','j_y']];
async function open(b,when,url){const ctx=await b.newContext({viewport:{width:390,height:844}});await ctx.clock.install({time:when});await ctx.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.goto(url);await pg.waitForTimeout(300);return {ctx,pg,errs}}
const state=(pg,tab,segId)=>pg.evaluate(([tab,segId])=>{const s=document.getElementById(segId);const on=[...s.children].find(x=>x.getAttribute('aria-pressed')==='true');const sec=document.getElementById(tab);const out=[...sec.querySelectorAll('.out')].filter(o=>o.offsetParent).map(o=>o.innerText).join('|').replace(/결과 (링크 )?복사|엑셀 수식 복사/g,'').replace(/\s+/g,' ');const wh=document.getElementById('w_h');return {v:on&&on.dataset.v,out,wh:wh&&wh.value,link:s1link()}},[tab,segId]);
(async()=>{const b=await chromium.launch();
 for(const [tab,segId] of tabs){
  const base=`http://localhost:8825/app/index.html?t=${tab}`;
  let a=await open(b,T26,base);let s26=await state(a.pg,tab,segId);t(s26.v===(segId==='w3_r'?'3':'2026'),`${tab} 2026-12-31 기본값 ${s26.v}`);if(tab==='wage')t(s26.wh==='10,320',`wage 2026 시급 ${s26.wh}`);t(a.errs.length===0,`${tab} 26 pageerror ${a.errs}`);await a.ctx.close();
  let c=await open(b,T27,base);let s27=await state(c.pg,tab,segId);t(s27.v===(segId==='w3_r'?'2':'2027'),`${tab} 2027-01-01 기본값 ${s27.v}`);if(tab==='wage')t(s27.wh==='10,700',`wage 2027 시급 ${s27.wh}`);t(c.errs.length===0,`${tab} 27 pageerror ${c.errs}`);await c.ctx.close();
  // 2026년 링크를 2027년에 열기
  const l26=s26.link.replace('https://delocalc.com','http://localhost:8825');let d=await open(b,T27,l26);let r=await state(d.pg,tab,segId);t(r.v===s26.v,`${tab} 26링크→27 선택 ${r.v}≠${s26.v}`);t(r.out===s26.out,`${tab} 26링크→27 결과 다름\n ${r.out}\n ${s26.out}`);if(tab==='wage')t(r.wh===s26.wh,`wage 26링크 시급 ${r.wh}`);t(d.errs.length===0,`${tab} pageerror ${d.errs}`);await d.ctx.close();
  // 2027년 링크를 2026년 마지막 날에 열기(반대 방향)
  const l27=s27.link.replace('https://delocalc.com','http://localhost:8825');let e=await open(b,T26,l27);let r2=await state(e.pg,tab,segId);t(r2.v===s27.v,`${tab} 27링크→26 선택 ${r2.v}`);t(r2.out===s27.out,`${tab} 27링크→26 결과 다름`);await e.ctx.close();
  // 계산기 페이지(/calc/…/) 공유 링크 형태도
  const slug={wht:'withholding-3-3',wage:'wage',ins:'four-insurance'}[tab];const v=s26.link.split('v=')[1];let f=await open(b,T27,`http://localhost:8825/calc/${slug}/?v=${v}`);const fr=f.pg.frames().find(x=>x.url().includes('/app/'));t(!!fr,`${slug} iframe`);if(fr){const r3=await fr.evaluate(([segId])=>{const on=[...document.getElementById(segId).children].find(x=>x.getAttribute('aria-pressed')==='true');return on&&on.dataset.v},[segId]);t(r3===s26.v,`${slug} 페이지 링크 선택 ${r3}`)}t(f.errs.length===0,`${slug} pageerror`);await f.ctx.close();
 }
 await b.close();srv.close();console.log(`test-a5: 통과 ${ok} / 실패 ${fail}`);process.exit(fail?1:0)})();
