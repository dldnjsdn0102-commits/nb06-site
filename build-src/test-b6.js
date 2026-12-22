// test-b6 — 사용: node test-b6.js <사이트 폴더>  (관점 ⑥ 사이트 안 이동, 12/23)
// ① 해설마다 다른 페이지 3곳 이상에서 링크(해설 목록 + 계산기 + 다른 해설) ② 해설마다 '같이 읽을 해설' 카드 2~3장, 모두 있는 해설·자기 자신 아님·제목=대상 h1
// ③ 계산기 쪽마다 '같이 쓰는 계산기' 2장 이상, 모두 있는 계산기 ④ 종합소득세 → 3.3%·기타소득 연결 ⑤ 낡은 개수 문구('계산기 30개', '해설 60편') 0
const fs=require('fs'),path=require('path');const root=path.resolve(process.argv[2]||'.');let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
const pages={};(function walk(d){for(const f of fs.readdirSync(d)){if(f==='.git'||f==='build-src')continue;const p=path.join(d,f);if(fs.statSync(p).isDirectory())walk(p);else if(f.endsWith('.html'))pages['/'+path.relative(root,p).replace(/index\.html$/,'')]=fs.readFileSync(p,'utf8')}})(root);
const guides=Object.keys(pages).filter(u=>/^\/guide\/[^/]+\/$/.test(u));const calcs=Object.keys(pages).filter(u=>/^\/calc\/[^/]+\/$/.test(u));
const h1=u=>(pages[u].match(/<h1>([\s\S]*?)<\/h1>/)||[])[1];
const sect=(h,t)=>{const i=h.indexOf('<h2>'+t+'</h2>');if(i<0)return null;return h.slice(i,h.indexOf('</div>',i))};
for(const g of guides){const inc=Object.keys(pages).filter(u=>u!==g&&pages[u].includes('href="'+g+'"')).length;ok(inc>=3,g+' 들어오는 페이지 '+inc);
 const s=sect(pages[g],'같이 읽을 해설');ok(s!==null,g+' 같이 읽을 해설 없음');if(!s)continue;
 const cards=[...s.matchAll(/<a class="card" href="([^"]+)"><b>([\s\S]*?)<\/b>/g)];ok(cards.length>=2&&cards.length<=3,g+' 카드 '+cards.length);
 for(const [,u,t] of cards){ok(u!==g&&pages[u]!==undefined,g+' → 없는/자기 해설 '+u);if(pages[u])ok(h1(u).trim()===t.trim(),g+' 카드 제목≠h1 '+u)}}
for(const c of calcs){const s=sect(pages[c],'같이 쓰는 계산기');ok(s!==null,c+' 같이 쓰는 계산기 없음');if(!s)continue;const us=[...s.matchAll(/href="(\/calc\/[^"]+\/)"/g)].map(m=>m[1]);ok(us.length>=2,c+' 계산기 카드 '+us.length);for(const u of us)ok(u!==c&&pages[u]!==undefined,c+' → '+u)}
const it=sect(pages['/calc/income-tax/'],'같이 쓰는 계산기')||'';ok(it.includes('/calc/withholding-3-3/')&&it.includes('/calc/other-income/'),'종소세 → 3.3%·기타소득');
for(const [u,h] of Object.entries(pages)){if(u.startsWith('/app/'))continue;ok(!/계산기 30개|해설 60편/.test(h),u+' 낡은 개수 문구')}
const nCalc=calcs.length,nGuide=guides.length;ok(pages['/about/'].includes('계산기 '+nCalc+'개와 해설 '+nGuide+'편'),'소개 개수 = 실제('+nCalc+','+nGuide+')');
console.log('test-b6',pass,'/',fail);process.exit(fail?1:0);
