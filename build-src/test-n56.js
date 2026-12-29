// node test-n56.js <baseURL> — 카드 1236: 고용보험 실업급여 2027 1.0% (4대보험 연도 전환·손 입력 유지·일용직 2027-01-01 전환·엑셀 식)
const {chromium}=require('playwright');const B=process.argv[2]||'http://localhost:8765';
(async()=>{const br=await chromium.launch();let f=0,p=0;const t=(c,m)=>{c?p++:(f++,console.log('FAIL',m))};const errs=[];
const pg=await br.newPage({viewport:{width:390,height:844}});pg.on('pageerror',e=>errs.push(String(e)));
await pg.addInitScript(()=>{Date.now=()=>Date.UTC(2026,11,29,10)});
await pg.goto(B+'/app/index.html?t=ins');await pg.waitForTimeout(300);
const g=()=>pg.evaluate(()=>({je:document.getElementById('j_e').value,out:document.getElementById('j_out').textContent}));
let r=await g();t(r.je==='0.9'&&r.out==='291,520원','2026 '+JSON.stringify(r));
await pg.click('#j_y button[data-v="2027"]');r=await g();t(r.je==='1.0'&&r.out==='302,840원','2027 '+JSON.stringify(r).slice(0,200));
await pg.click('#j_y button[data-v="2026"]');r=await g();t(r.je==='0.9'&&r.out==='291,520원','back 2026');
await pg.fill('#j_e','1.2');await pg.dispatchEvent('#j_e','input');await pg.click('#j_y button[data-v="2027"]');r=await g();t(r.je==='1.2','손 입력 유지 '+r.je);
await pg.goto(B+'/app/index.html?t=dwt');await pg.waitForTimeout(300);
r=await pg.evaluate(()=>[document.getElementById('dw_e1').textContent,document.getElementById('dw_out').textContent]);t(r[0]==='0.9% 뗌'&&r[1]==='983,580원','dwt 2026 '+r);
const p2=await br.newPage();p2.on('pageerror',e=>errs.push(String(e)));await p2.addInitScript(()=>{Date.now=()=>Date.UTC(2026,11,31,15,0,1)});
await p2.goto(B+'/app/index.html?t=dwt');await p2.waitForTimeout(300);
r=await p2.evaluate(()=>[document.getElementById('dw_e1').textContent,document.getElementById('dw_out').textContent]);t(r[0]==='1.0% 뗌'&&r[1]==='982,580원','dwt 2027 '+r);
await p2.goto(B+'/app/index.html?t=ins');await p2.waitForTimeout(300);r=await p2.evaluate(()=>[document.getElementById('j_e').value,document.getElementById('j_out').textContent]);t(r[0]==='1.0'&&r[1]==='302,840원','1/1 자동 '+r);
const app=require('fs').readFileSync(__dirname+'/../app/index.html','utf8');t(app.includes("ROUNDDOWN(월보수*'+N($('j_e').value)+'%,-1)")&&app.includes("*'+(DWER()/10).toFixed(1)+'%,-1)"),'엑셀 식 요율 칸·날짜 따름');
// 기본 인자 그대로(기존 시험 호환)
r=await pg.evaluate(()=>[Calc.dwt(200000,5,'gross',0,'1','once').ei,Calc.dwt(200000,5,'gross',0,'1','once',10).ei,Calc.ins(2236300,2027,1.0,0.8,0.25).emp]);t(r[0]===9000&&r[1]===10000&&r[2]===225720,'Calc '+r);
// 쪽 숫자 = Calc
const pages={'/calc/four-insurance/':['302,840원','3,634,080원','4,012,080원','225,720원','249,200원','252,360원','278,610원','353,300원','390,050원','454,250원','501,500원','80,000원'],'/guide/four-insurance-2027-changes/':['252,360원','302,840원','403,780원','686,120원','135,840원'],'/guide/four-insurance-calculation/':['302,840','403,780','22,360'],'/guide/minimum-wage-2027-monthly/':['850원'],'/guide/four-insurance-dependents/':['302,840']};
for(const [u,ns] of Object.entries(pages)){const h=await (await pg.goto(B+u)).text();for(const n of ns)t(h.includes(n),u+' '+n);t(!/추진 중이라|확정 전이라 2027|법령 개정 전/.test(h),u+' 낡은 문장')}
await pg.goto(B+'/app/index.html?t=ins');await pg.waitForTimeout(200);const ck=await pg.evaluate(()=>{const o=Calc.ins(4000000,2027,1.0,0,0).emp,s=Calc.ins(7000000,2027,1.0,0,0).emp,a=Calc.ins(2500000,2027,1.0,0,0).emp;return [a,o,s]});t(ck.join()==='252360,403780,686120','표 대조 '+ck);
t(errs.length===0,'pageerror '+errs);console.log('test-n56 '+p+'/'+f);await br.close();process.exit(f?1:0)})();
