// test-n7 — 사용: node test-n7.js <사이트 폴더>  (patch-n7: 토스쇼핑 첫 30일 해설 → 광고 판매 면제 기준 제목·카드)
const fs=require('fs'),path=require('path');const root=path.resolve(process.argv[2]);let ok=0,fail=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const r=f=>fs.readFileSync(path.join(root,f),'utf8');
const OLD='토스쇼핑 첫 입점 30일 판매 수수료 0원',NEW='토스쇼핑 판매 수수료 면제(광고 판매) 계산 — 1건에 얼마 아낄까';
const g=r('guide/toss-shopping-first-30-days/index.html');
t(!g.includes(OLD),'해설에 옛 제목 없음');t((g.split(NEW).length-1)===5,'새 제목 5곳(title·og·ld·breadcrumb·h1)');
t(/<title>토스쇼핑 판매 수수료 면제/.test(g)&&/<h1>토스쇼핑 판매 수수료 면제/.test(g),'title·h1');
t(/<meta name="description" content="토스쇼핑에서 광고로 판매된 상품은/.test(g),'설명');
t(!/첫 30일에 100건|<td>첫 30일<\/td>|면제 30일은/.test(g),'본문 첫 30일 확정 표현 없음');
t(g.includes('<th>구분</th>')&&!g.includes('<th>기간</th>'),'표 머리');t(g.includes('"dateModified":"2026-12-23"')&&g.includes('data-k="n7-toss"'),'수정일·표시');
t(g.includes('1,760')&&g.includes('176,000')&&g.includes('616,000')&&g.includes('22,241')&&g.includes('33,845'),'계산 숫자 유지');
t(g.includes('<link rel="canonical" href="https://delocalc.com/guide/toss-shopping-first-30-days/">'),'주소 유지');
for(const f of ['calc/market-fee/index.html','calc/index.html','guide/index.html']){const s=r(f);t(!s.includes(OLD)&&s.includes(NEW),f+' 카드')}
const c=r('guide/toss-shopping-coupon-fee/index.html');t(!c.includes('첫 30일 면제 계산 예시')&&c.includes('판매 수수료 면제 계산 예시'),'쿠폰 해설 링크');
// 1,240 = 3,000 − 1,760
t(3000-Math.round(20000*0.08*1.1)===1240&&g.includes('1,240원'),'광고비 예시 산수');
console.log(`test-n7 ${ok}/${fail}`);process.exit(fail?1:0);
