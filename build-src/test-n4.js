// test-n4 — 사용: node test-n4.js <사이트 폴더>  (patch-n4: 종합소득세 해설 2027 귀속 안내, 세율표 숫자 = app Calc 종소세)
const fs=require('fs'),path=require('path');const root=path.resolve(process.argv[2]);let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const b=fs.readFileSync(path.join(root,'guide/income-tax-brackets/index.html'),'utf8');const y=fs.readFileSync(path.join(root,'guide/seller-yearly-tax/index.html'),'utf8');
t((b.match(/n4-2027/g)||[]).length===1&&b.includes('300만 원 이하')&&b.includes('기본세율 구간 변경은 없었습니다'),'brackets 문장');
t((y.match(/n4-2027/g)||[]).length===1&&y.includes('300만 원 이하'),'seller 문장');
const sm=fs.readFileSync(path.join(root,'sitemap.xml'),'utf8');t(/income-tax-brackets\/<\/loc><lastmod>2026-12-2[3-9]/.test(sm)&&/seller-yearly-tax\/<\/loc><lastmod>2026-12-2[3-9]/.test(sm),'sitemap');
// 세율표(국세청 7675, 12/23) 독립 계산으로 해설 숫자 대조
const B=[[14e6,.06,0],[5e7,.15,126e4],[8.8e7,.24,576e4],[1.5e8,.35,1544e4],[3e8,.38,1994e4],[5e8,.40,2594e4],[1e9,.42,3594e4],[Infinity,.45,6594e4]];
const tax=x=>{for(const[u,r,d]of B)if(x<=u)return Math.max(0,Math.round(x*r-d));};const all=x=>{const s=tax(x);return s+Math.floor(s*0.1);};
t(all(3e7-15e5)===3316500&&all(3e7-30e5)===3069000&&all(3e7-45e5)===2821500,'예시 3,000만');
t(tax(2e7)===174e4&&tax(3e7)===324e4,'국세청 예시');
for(const[x,v]of[[1e7,561000],[2e7,1666500],[5e7,6616500],[8e7,14388000],[1.2e8,28638500]])t(all(x-15e5)===v,'표 '+x);
console.log(`test-n4 ${ok}/${fail}`);process.exit(fail?1:0);
