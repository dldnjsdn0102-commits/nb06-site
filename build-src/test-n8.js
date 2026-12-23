// test-n8 — node test-n8.js <사이트 폴더> (patch-n8: 4대보험·카드 수수료 확인일, 요율 값 그대로)
const fs=require('fs'),path=require('path');const root=path.resolve(process.argv[2]);let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const r=f=>fs.readFileSync(path.join(root,f),'utf8');
for(const f of ['app/index.html','calc/four-insurance/index.html']){const s=r(f);t(s.includes('확인일 2026-12-23(2027 건강보험 동결')&&!s.includes('고용노동부</a> · 확인일 2026-12-10'),f+' 4대보험 확인일');
 t(s.includes('7.19%(2026·2027 동결)')&&s.includes('0.9994%')&&s.includes('13.90%')&&s.includes('41만~659만'),f+' 요율 값 그대로');}
for(const f of ['app/index.html','calc/card-fee/index.html']){const s=r(f);t(/확인일 2026-12-2[2-9]\(2026-08-11 하반기/.test(s)&&s.includes('0.40/0.15%'),f+' 카드 확인일')}
t(Math.abs(7.19*0.139-0.9994)<0.0001&&Math.abs(7.19*0.1314-0.9448)<0.0001,'장기요양 환산');
console.log(`test-n8 ${ok}/${fail}`);process.exit(fail?1:0);
