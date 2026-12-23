// test-n5 — 사용: node test-n5.js <사이트 폴더>  (patch-n5: 퇴직금 산정기간 3개월, 3개월 전 같은 날이 없으면 다음 달 1일부터)
const fs=require('fs'),path=require('path'),vm=require('vm');const root=path.resolve(process.argv[2]);let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const a=fs.readFileSync(path.join(root,'app/index.html'),'utf8');const get=k=>{const i=a.indexOf('  '+k+':function(');return a.slice(i+2+k.length+1,a.indexOf('\n',i)).replace(/,\s*$/,'')};
const C={};C.ymd=vm.runInNewContext('('+get('ymd')+')');C.sev=vm.runInNewContext('(function(Calc){return '+get('sev')+'})')(C);
const P=(e)=>C.sev('2020-01-01',e,9e6,0,0,0).p3;
for(const[e,v]of[['2026-05-31',91],['2026-05-30',90],['2026-05-29',89],['2026-06-01',92],['2026-01-02',92],['2028-05-31',91],['2028-05-30',90],['2028-05-29',90],['2026-12-31',91],['2026-07-31',91],['2026-03-31',90],['2026-04-30',90],['2026-03-01',90]])t(P(e)===v,e+' p3='+P(e)+' 기대 '+v);
// 독립 계산: 시작일 = 3개월 전 같은 날, 없으면 다음 달 1일 → 모든 날짜(2024~2030) 대조, 89~92일 범위
let n=0;for(let x=Date.UTC(2024,0,1);x<=Date.UTC(2030,11,31);x+=864e5){const D=new Date(x),y=D.getUTCFullYear(),m=D.getUTCMonth()-3,dd=D.getUTCDate();const last=new Date(Date.UTC(y,m+1,0)).getUTCDate();const st=dd>last?Date.UTC(y,m+1,1):Date.UTC(y,m,dd);const exp=Math.round((x-st)/864e5);const e=D.toISOString().slice(0,10);const g=P(e);if(g!==exp||g<89||g>92){fail++;if(n++<5)console.log('FAIL',e,g,exp)}else ok++}
const s=C.sev('2025-03-03','2026-05-31',9e6,0,0,0);t(s.days===454&&s.avg===Math.round(9e6/91*100)/100&&s.pay===Math.floor(s.use*30*454/365+1e-6),'평균임금 '+JSON.stringify(s));
const pg=fs.readFileSync(path.join(root,"calc/severance-pay/index.html"),"utf8");t((pg.match(/n5-p3/g)||[]).length===1&&pg.includes("3월 1일~5월 30일, 91일"),"계산기 쪽 규칙 문장");
console.log(`test-n5 ${ok}/${fail}`);process.exit(fail?1:0);
