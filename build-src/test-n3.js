// test-n3 — 사용: node test-n3.js <사이트 폴더>  (patch-n3: 2027 최저임금 해설 → 일용직 세금 연결, 문장 숫자 = Calc.dwt)
const fs=require('fs'),path=require('path'),vm=require('vm');const root=path.resolve(process.argv[2]);let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const g=fs.readFileSync(path.join(root,'guide/minimum-wage-2027-monthly/index.html'),'utf8');
t((g.match(/href="\/calc\/daily-worker-tax\/"/g)||[]).length===2,'연결 2곳');t(g.includes('일당 85,600원')&&g.includes('0.9%(770원)'),'문장');
t(/minimum-wage-2027-monthly\/<\/loc><lastmod>2026-12-2[3-9]/.test(fs.readFileSync(path.join(root,'sitemap.xml'),'utf8')),'sitemap');
const a=fs.readFileSync(path.join(root,'app/index.html'),'utf8');const i=a.indexOf('  dwt:function(');const src=a.slice(i+6,a.indexOf('\n',i)).replace(/,\s*$/,'');const D=vm.runInNewContext('('+src+')');
const z=D(10700*8,1,'gross',0,'1','daily');t(z.it===0&&z.lt===0&&z.ei===770,'Calc.dwt 85,600 '+JSON.stringify(z));
console.log(`test-n3 ${ok}/${fail}`);process.exit(fail?1:0);
