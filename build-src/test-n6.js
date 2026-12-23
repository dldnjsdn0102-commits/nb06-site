// test-n6 — 사용: node test-n6.js <사이트 폴더>  (patch-n6: 토스쇼핑 첫 30일 면제 문구 확인 안내)
const fs=require('fs'),path=require('path');const root=path.resolve(process.argv[2]);let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const r=f=>fs.readFileSync(path.join(root,f),'utf8');
const g=r('guide/toss-shopping-first-30-days/index.html'),c=r('guide/toss-shopping-coupon-fee/index.html'),a=r('app/index.html');
t((g.match(/n6-toss/g)||[]).length===1&&g.includes('찾지 못했습니다'),'30일 해설 안내');t(!g.includes('(첫 입점 30일 판매 수수료 0원, 광고 등록 상품 면제)'),'옛 출처 문장');
t(c.includes('n6-toss')&&!c.includes('첫 입점 30일은 판매 수수료 0원입니다'),'쿠폰 해설');
t(a.includes('광고로 판매된 상품은 판매 수수료 면제(첫 입점 기간 면제는 판매자센터에서 확인)')&&!a.includes('첫 입점 30일·광고'),'계산기 안내');
const sm=r('sitemap.xml');t(/toss-shopping-first-30-days\/<\/loc><lastmod>2026-12-2[3-9]/.test(sm),'sitemap');
console.log(`test-n6 ${ok}/${fail}`);process.exit(fail?1:0);
