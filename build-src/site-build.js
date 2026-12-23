// NB06 사이트 틀 빌더 v0.6.2(12/11 애드센스 소유확인: SITE_ADSENSE면 홈 네이버 메타 다음 줄에 google-adsense-account 메타 + /ads.txt, 자동광고 코드는 SITE_ADS_ON=1(승인 뒤)일 때만) / v0.6.1(12/11 표: 머리글 줄바꿈·폰에서 4열 이상 표에 '옆으로 밀기' 안내·오른쪽 그림자) — 사용: node site-build.js [출력폴더=dist]
// 정적 HTML만 만든다(서버·DB 없음). {사이트명}·{도메인}·{연락 메일}은 CONFIG 또는 환경변수(SITE_NAME·SITE_DOMAIN·SITE_MAIL·SITE_OPENED·SITE_HOST·SITE_NAVER)로 바꾼다.
// 계산기 본체는 시제품 index.html을 /app/index.html로 두고 계산기 페이지에서 ?embed=1&t=탭으로 연다(같은 계산식 한 벌, #해시는 부모 페이지를 스크롤시켜 안 씀).
// v0.2 (12/10): 디자인 기준 적용 — 시제품과 같은 Night desk 팔레트·글꼴로 통일, 브랜드 표식, 카드 그림자·눌림, 겹친 배경 빛 / 계산기 26개
// v0.3 (12/10 23시): 계산기 30개(3.3% 원천징수·퇴직금·연차·대출 상환), CONFIG 환경변수 덮어쓰기(배포 때 파일 수정 없이), 배포 검사는 deploy-prep.js
// v0.4 (12/10 23:40): 첫 공개용 — ① 홈 <head>에 네이버 서치어드바이저 소유확인 메타태그(SITE_NAVER) 유지 ② 공개판은 빈 광고 자리 상자를 숨김(주석만, 미리보기는 SITE_ADSLOT_PREVIEW=1)
//   ③ 기준·출처 페이지에 공식 확인 출처 표 ④ 해설 페이지 빈 화면 대신 안내·계산기 바로가기 ⑤ noindex 없음(deploy-prep.js가 검사)
// v0.5 (12/10 23:47): 해설 게시 — guides/ 폴더(SITE_GUIDES로 바꿈)의 *.md(머리말 slug·title·desc·calc·date)를 /guide/{slug}/로 만들고
//   해설 목록·계산기 페이지 '관련 해설'·sitemap에 자동 연결. 작은 마크다운(##·###·목록·표·코드·굵게·링크)만 지원. 게시 수는 상시 허용 주 20쪽 안에서 guides/에 넣는 수로 조절
// v0.6 (12/11 01:45): 검색·애드센스 대비 — ① 계산기 페이지 30개에 정적 본문(이 계산기로 알 수 있는 것·계산 방법·예시·자주 묻는 질문·기준과 출처)
//   — 계산기가 iframe이라 페이지 글이 제목·한 줄뿐이던 문제(얇은 콘텐츠) 해소. 본문은 calc-content.js, 예시 숫자는 빌드 때 시제품(SITE_APP, 기본 ./index.html)의
//   Calc 계산식으로 직접 계산(손으로 쓴 숫자 없음), 출처 줄은 시제품 탭의 .src를 그대로 가져옴 ② JSON-LD 구조화 데이터(홈 WebSite·Organization / 계산기 WebApplication /
//   해설 Article / 모두 BreadcrumbList) ③ Open Graph·트위터 카드 메타 ④ 파비콘(/favicon.svg, 로고 % 칩) ⑤ 계산기 페이지 description을 예시 포함 문장으로.
//   calc-content.js가 없거나 시제품을 못 읽으면 v0.5와 같은 페이지를 만들고 경고만 낸다.
//   ⑦ 애드센스 준비: SITE_ADSENSE=pub-16자리를 줄 때만 광고 페이지 <head>에 google-adsense-account 메타·자동광고 코드, /ads.txt 생성
//      (개인정보·404는 넣지 않음, deploy-prep가 검사). 승인 전에는 비워 둠 = 지금과 같은 출력
//   ⑥ 해설 표 숫자가 폰에서 '64,/960'처럼 중간에 끊기던 것 수정(숫자 칸 줄바꿈 금지, 표는 가로 스크롤)
const fs = require('fs'), path = require('path'), vm = require('vm');
const OUT = process.argv[2] || 'dist';
const E = process.env;
const CONFIG = {
  name: E.SITE_NAME || '{사이트명}', domain: E.SITE_DOMAIN || 'https://example.invalid', mail: E.SITE_MAIL || '{연락 메일}',
  owner: 'DELO', cpo: 'DELO 고객지원', basis: '2026-12-10', opened: E.SITE_OPENED || '{공개일}', host: E.SITE_HOST || '{호스팅 업체}',
  naver: E.SITE_NAVER || '', adPreview: E.SITE_ADSLOT_PREVIEW === '1', guides: E.SITE_GUIDES || path.join(__dirname, 'guides'),
  app: E.SITE_APP || path.join(__dirname, 'index.html'),
  adsense: E.SITE_ADSENSE || '',  // v0.6.2: 'pub-7532739559523852'(12/11 확정) — 홈 소유확인 메타 + ads.txt. 비어 있으면 둘 다 없음
  adsOn: E.SITE_ADS_ON === '1'     // 애드센스 승인 메일 뒤에만 1 — 광고 페이지에 자동광고 코드
};
if (CONFIG.adsOn && !E.SITE_ADSENSE) throw new Error('SITE_ADS_ON=1에는 SITE_ADSENSE 필요');
if (CONFIG.adsense && !/^pub-\d{16}$/.test(CONFIG.adsense)) throw new Error('SITE_ADSENSE 형식: pub-숫자16자리');
const TOPICS = { fee: '마진·수수료', tax: '세금', ad: '광고·매출', ops: '재고·운영', pay: '인건비' };
// [slug, 앱 해시, 이름, 한 줄 설명, 묶음]
const CALCS = [
  ['margin', 'margin', '마진·판매가 역산', '원가·배송비·수수료로 남는 돈과 목표 마진 판매가를 계산', 'fee'],
  ['market-fee', 'fee', '오픈마켓 수수료·정산', '마켓별 판매·결제 수수료와 실제 정산 금액', 'fee'],
  ['supply-price', 'supply', '위탁 최대 공급가', '판매가에서 거꾸로 받아도 되는 최대 공급가', 'fee'],
  ['vat', 'vat', '부가세', '합계 ↔ 공급가·세액 나누기', 'tax'],
  ['roas', 'roas', 'ROAS', '광고비 대비 매출과 손익분기 ROAS', 'ad'],
  ['discount', 'disc', '할인·쿠폰 후 마진', '할인하면 몇 개를 더 팔아야 같은 이익인지', 'fee'],
  ['break-even', 'bep', '손익분기 판매량', '고정비를 넘기려면 한 달·하루 몇 개', 'ad'],
  ['cost-ratio', 'mk', '원가율·마크업', '원가율·마진율·마크업과 목표 판매가', 'fee'],
  ['return-rate', 'ret', '반품률 반영 마진', '반품까지 넣은 평균 이익과 버틸 수 있는 반품률', 'ops'],
  ['sales-target', 'goal', '목표 매출 방문자·광고비', '목표 매출에 필요한 주문·방문·광고비', 'ad'],
  ['bundle-cost', 'set', '묶음·세트 원가', '여러 상품 세트의 원가와 마진', 'ops'],
  ['simplified-vat', 'simple', '간이과세 기준', '연 매출로 간이과세 해당 여부', 'tax'],
  ['card-fee', 'card', '카드 수수료', '매출 규모별 신용·체크카드 수수료', 'fee'],
  ['reorder', 'stock', '발주점·발주량', '언제, 얼마나 발주할지', 'ops'],
  ['wage', 'wage', '시급·월급', '주휴수당 포함 월급과 시급 환산', 'pay'],
  ['ad-click', 'adc', '광고 클릭 단가', '클릭당 비용·전환율로 주문 1건 광고비', 'ad'],
  ['cost-increase', 'raise', '원가 인상 대응', '원가가 오르면 판매가를 얼마로', 'fee'],
  ['inventory-turnover', 'turn', '재고회전', '재고 회전율·재고일수·묶인 돈', 'ops'],
  ['target-price', 'tp', '남길 금액 판매가', '개당 남길 돈을 정하면 최소 판매가', 'fee'],
  ['market-compare', 'cmp', '마켓 두 곳 비교', '두 마켓 수수료 차이로 개당·월 이익 차이', 'fee'],
  ['vat-payable', 'vdue', '부가세 납부액', '매출세액−매입세액, 환급 여부', 'tax'],
  ['import-cost', 'imp', '관부가세·수입 원가', '해외 소싱 상품의 관세·수입 부가세와 1개 원가', 'tax'],
  ['volume-weight', 'vol', '택배 부피무게', '상자 크기로 부피무게와 요금 기준 무게', 'ops'],
  ['unit-price', 'unit', '용량당 단가 비교', '용량이 다른 두 상품 중 어느 쪽이 더 싼지', 'ops'],
  ['four-insurance', 'ins', '4대보험료', '월 보수로 근로자 공제액·사업주 부담·총 인건비', 'pay'],
  ['income-tax', 'itax', '종합소득세', '소득금액·소득공제로 종소세·지방소득세 추정', 'tax'],
  ['withholding-3-3', 'wht', '프리랜서 3.3% 원천징수', '외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액', 'tax'],
  ['severance-pay', 'sev', '퇴직금', '입사일·퇴직일·3개월 임금으로 법정 퇴직금', 'pay'],
  ['annual-leave', 'leave', '연차 일수·연차수당', '입사일·회계연도 기준 올해 연차 일수와 못 쓴 연차수당', 'pay'],
  ['loan-payment', 'loan', '대출 월 상환액', '대출금·금리·기간으로 매달 갚는 돈과 총 이자', 'ad']
];
// 기준·출처 페이지 표 — 수수료-세율-기준표.md v0.7 중 '공식 확인'만(2차 출처는 싣지 않음)
const SOURCES = [
  ['부가가치세 일반세율 10%', '부가가치세법', 'https://www.law.go.kr', '2026-12-09'],
  ['간이과세 기준 연 1억 400만 원 미만(2024-07-01 시행)', '정책브리핑(국세청 발표)', 'https://www.korea.kr/news/policyNewsView.do?newsId=148930428', '2026-12-09'],
  ['간이과세자 업종별 부가가치율(소매 15%·제조 20%·숙박 25%·서비스 30%·임대 등 40%), 매입 공제 0.5%', '국세청 부가가치세 세율 안내', 'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2275&cntntsId=7696', '2026-12-10'],
  ['종합소득세 기본세율 8구간·누진공제', '국세청 종합소득세 세율 안내', 'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2246&cntntsId=7675', '2026-12-10'],
  ['수입 부가세 과세표준(관세 과세가격+관세 등)', '부가가치세법 제29조제2항 · 찾기쉬운 생활법령정보', 'https://www.easylaw.go.kr', '2026-12-10'],
  ['신용카드·체크카드 우대수수료율(2025-02-14 시행)', '금융위원회 보도자료', 'https://www.fsc.go.kr/edu/news/84133', '2026-12-09'],
  ['최저임금 2026년 10,320원', '정책브리핑·고용노동부', 'https://www.korea.kr/news/policyNewsView.do?newsId=148945858', '2026-12-09'],
  ['최저임금 2027년 10,700원', '고용노동부 보도자료', 'https://www.moel.go.kr/news/enews/report/enewsView.do?news_seq=19744', '2026-12-09'],
  ['국민연금 2026 9.5% · 2027 10.0%', '보건복지부 연금개혁 Q&A · 국민연금공단', 'https://www.mohw.go.kr/menu.es?mid=a10714060000', '2026-12-10'],
  ['건강보험 7.19%(2027 동결)', '정책브리핑 · 보건복지부', 'https://www.korea.kr/news/policyNewsView.do?newsId=148971715', '2026-12-10'],
  ['장기요양 건보료의 13.14%(2027 13.90%)', '정책브리핑 · 보건복지부', 'https://www.korea.kr/news/policyNewsView.do?newsId=148974757', '2026-12-10'],
  ['고용보험 실업급여 1.8%(노사 절반)', '고용노동부 고용보험기금 개요', 'https://www.moel.go.kr/info/astmgmt/employ/employList.do', '2026-12-10'],
  ['토스쇼핑 판매 수수료 기본 8%(VAT 별도)', '토스쇼핑 판매자 가이드', 'https://shopping-docs.toss.im/shopping-operations/order/settlement', '2026-12-10'],
  ['카카오쇼핑 수수료 계산식', '카카오비즈니스 톡스토어 정산 안내', 'https://kakaobusiness.gitbook.io/main/tool/talkstore/calculate', '2026-12-10']
];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
// 시제품(app/index.html)과 같은 팔레트·글꼴 — 디자인 기준(운영 규칙) 선명·입체감·통일
const CSS = `:root{color-scheme:dark;--bg:#170d1c;--card:#271830;--card2:#1f1326;--line:#3f2d4a;--ink:#fff;--sub:#d2c3de;--rose:#ff8fa3;--rose2:#ff6f8c;
--sh:0 1px 0 rgba(255,255,255,.06) inset,0 10px 30px -8px rgba(0,0,0,.6),0 2px 6px rgba(0,0,0,.35);--ease:cubic-bezier(.2,.8,.2,1)}
*{box-sizing:border-box;min-width:0}html{background:var(--bg)}
body{margin:0;font:17px/1.65 "Noto Sans KR",-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:var(--ink);overflow-x:clip;-webkit-font-smoothing:antialiased;word-break:keep-all;overflow-wrap:anywhere;
background:radial-gradient(900px 520px at 85% -120px,rgba(255,111,140,.22),transparent 70%),radial-gradient(700px 480px at -10% 30%,rgba(143,122,168,.20),transparent 70%),linear-gradient(180deg,#1d1124 0%,var(--bg) 420px);background-attachment:fixed;min-height:100vh}
a{color:var(--rose)}header{background:rgba(31,19,38,.85);border-bottom:1px solid var(--line);box-shadow:0 6px 20px -10px rgba(0,0,0,.7);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.wrap{max-width:960px;margin:0 auto;padding:0 16px}
.top{display:flex;align-items:center;justify-content:space-between;min-height:60px;gap:8px;flex-wrap:wrap}
.logo{display:inline-flex;align-items:center;gap:10px;min-height:44px;font-weight:800;font-size:19px;text-decoration:none;color:var(--ink)}
.mark{flex:none;width:34px;height:34px;border-radius:10px;display:grid;place-items:center;font:800 19px/1 "Inter Tight",sans-serif;color:#2a0f1c;background:linear-gradient(145deg,#ffc2cd,var(--rose) 45%,var(--rose2));box-shadow:0 1px 0 rgba(255,255,255,.55) inset,0 -2px 0 rgba(120,20,50,.35) inset,0 6px 14px -4px rgba(255,111,140,.55)}
.top nav{display:flex;flex-wrap:wrap}.top nav a{display:inline-flex;align-items:center;min-height:44px;padding:0 10px;font-size:16px;text-decoration:none;color:var(--sub)}.top nav a:hover{color:var(--ink)}
h1{font:700 clamp(26px,5vw,38px)/1.2 "Inter Tight","Noto Sans KR",sans-serif;margin:26px 0 8px;text-wrap:balance;text-shadow:0 2px 12px rgba(0,0,0,.4)}h2{font-size:21px;margin:30px 0 12px}
.lead{color:var(--sub);margin:0 0 16px}.badge{display:inline-block;font-size:14px;background:rgba(255,143,163,.14);color:var(--rose);border:1px solid rgba(255,143,163,.35);border-radius:999px;padding:3px 10px;vertical-align:middle}
.grid{display:grid;grid-template-columns:minmax(0,1fr);gap:12px}@media(min-width:640px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
.card{display:block;background:linear-gradient(180deg,var(--card),var(--card2));border:1px solid var(--line);border-radius:16px;padding:16px 18px;min-height:44px;text-decoration:none;color:var(--ink);box-shadow:var(--sh);transition:transform .15s var(--ease),border-color .15s,box-shadow .15s}
.card:hover{border-color:#6a4a72;transform:translateY(-2px)}.card:active{transform:translateY(1px);box-shadow:0 1px 3px rgba(0,0,0,.6) inset}
.card b{display:block;font-size:18px}.card span{display:block;color:var(--sub);font-size:15px;margin-top:2px}
.calc{display:block;width:100%;height:820px;border:1px solid var(--line);border-radius:20px;background:var(--bg);box-shadow:var(--sh)}
.note{font-size:15px;color:var(--sub);background:linear-gradient(180deg,#1d1224,#140b18);border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:14px 0;box-shadow:var(--sh)}
.ad{min-height:100px;border:1px dashed #5a4466;border-radius:14px;display:flex;align-items:center;justify-content:center;color:#b8a6c6;font-size:14px;margin:18px 0;text-align:center;padding:8px}
.src{display:block;background:linear-gradient(180deg,var(--card),var(--card2));border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:10px 0;box-shadow:var(--sh)}
.src b{display:block;font-size:17px}.src span{display:block;color:var(--sub);font-size:15px}.src a{display:inline-flex;align-items:center;min-height:44px;font-size:15px;word-break:break-all}
footer{margin-top:40px;border-top:1px solid var(--line);background:rgba(20,11,24,.9);font-size:15px;color:var(--sub)}
footer .wrap{padding:18px 16px 28px}footer a{display:inline-flex;min-height:44px;align-items:center;margin-right:14px;color:var(--sub)}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 20px;border-radius:14px;background:linear-gradient(180deg,#ffb1bf,var(--rose) 50%,var(--rose2));color:#2a0f1c;text-decoration:none;font-weight:700;box-shadow:0 1px 0 rgba(255,255,255,.6) inset,0 10px 22px -8px rgba(255,111,140,.7)}
.btn:active{transform:translateY(2px)}
ul,ol{padding-left:1.2em}li{margin:6px 0}
.tbl{overflow-x:auto;margin:14px 0;border:1px solid var(--line);border-radius:14px;box-shadow:var(--sh)}table{border-collapse:collapse;width:100%;font-size:15px;background:var(--card2)}th,td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{background:var(--card);color:var(--sub);font-weight:700;white-space:normal;min-width:5.5em;word-break:keep-all}.tbl{background:linear-gradient(to right,var(--card2) 30%,transparent) left/24px 100% no-repeat local,linear-gradient(to left,var(--card2) 30%,transparent) right/24px 100% no-repeat local,radial-gradient(farthest-side at 0 50%,rgba(0,0,0,.35),transparent) left/12px 100% no-repeat scroll,radial-gradient(farthest-side at 100% 50%,rgba(0,0,0,.35),transparent) right/12px 100% no-repeat scroll}.tbl{background-color:var(--card2)}.tbl table{background:transparent}.tblh{display:none;margin:12px 0 -8px;font-size:14px;color:var(--sub)}@media(max-width:600px){.tblh{display:block}}tr:last-child td{border-bottom:0}td{white-space:nowrap;overflow-wrap:normal}td:first-child{min-width:6em;max-width:16em;white-space:normal}
pre{background:#120a16;border:1px solid var(--line);border-radius:12px;padding:12px 14px;overflow-x:auto;white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px;box-shadow:0 2px 6px rgba(0,0,0,.5) inset}code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:1em}
article h2{font-size:21px}article h3{font-size:18px;margin:22px 0 8px}article p{margin:12px 0}
.info{background:linear-gradient(180deg,var(--card),var(--card2));border:1px solid var(--line);border-radius:18px;padding:6px 18px 14px;margin:18px 0;box-shadow:var(--sh)}
.info h2{margin:18px 0 8px}.info ol,.info ul{margin:6px 0}.ex{background:#120a16;border:1px solid var(--line);border-left:4px solid var(--rose);border-radius:0 12px 12px 0;padding:10px 14px;margin:10px 0;box-shadow:0 2px 6px rgba(0,0,0,.45) inset}
.ex b{color:var(--rose)}.ex p{margin:4px 0}.qa{border-top:1px solid var(--line);padding:10px 0}.qa:first-of-type{border-top:0}.qa b{display:block;font-size:17px;margin-bottom:4px}.qa p{margin:0;color:var(--sub)}
.srcline{font-size:15px;color:var(--sub)}.srcline a{word-break:break-all}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}`;
// 파비콘 — 헤더 로고 칩(%)과 같은 모양
const FAVICON = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffc2cd"/><stop offset=".45" stop-color="#ff8fa3"/><stop offset="1" stop-color="#ff6f8c"/></linearGradient></defs><rect x="2" y="2" width="60" height="60" rx="16" fill="url(#g)"/><text x="32" y="45" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-weight="800" font-size="38" fill="#2a0f1c">%</text></svg>`;

// ── 계산기 본문(calc-content.js) + 시제품 계산식 ──
function loadApp() {
  try {
    const h = fs.readFileSync(CONFIG.app, 'utf8');
    const i = h.indexOf('var Calc={'), j = h.indexOf('\n};', i);
    if (i < 0 || j < 0) throw new Error('Calc 없음');
    const ctx = {}; vm.createContext(ctx); vm.runInContext(h.slice(i, j + 3) + ';this.Calc=Calc;', ctx);
    const src = {}; const re = /<section class="calc[^"]*" id="([a-z]+)">([\s\S]*?)<\/section>/g; let m;
    while ((m = re.exec(h))) { const s = m[2].match(/<div class="src">([\s\S]*?)<\/div>/); if (s) src[m[1]] = s[1]; }
    let desc = {}; const d = h.match(/const DESC=(\{[\s\S]*?\n\});/); if (d) desc = vm.runInNewContext('(' + d[1] + ')');
    return { Calc: ctx.Calc, src, desc };
  } catch (e) { console.warn('경고: 시제품을 못 읽어 계산기 본문 생략 —', e.message); return null; }
}
function loadContent() {
  try { return require(path.join(__dirname, 'calc-content.js')); } catch (e) { console.warn('경고: calc-content.js 없음 — 계산기 본문 생략'); return null; }
}

// ── 해설(md) 읽기 ──
const inline = t => esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>')
  .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, a, u) => `<a href="${u}"${/^https?:/.test(u) ? ' rel="nofollow noopener" target="_blank"' : ''}>${a}</a>`);
function mdToHtml(src) {
  const L = src.replace(/\r/g, '').split('\n'), out = []; let i = 0;
  while (i < L.length) {
    const l = L[i];
    if (!l.trim()) { i++; continue; }
    if (l.startsWith('```')) { const b = []; i++; while (i < L.length && !L[i].startsWith('```')) b.push(L[i++]); i++; out.push(`<pre><code>${esc(b.join('\n'))}</code></pre>`); continue; }
    let m;
    if ((m = l.match(/^(#{2,3}) (.+)/))) { const n = m[1].length; out.push(`<h${n}>${inline(m[2])}</h${n}>`); i++; continue; }
    if (/^\|.*\|\s*$/.test(l)) {
      const rows = []; while (i < L.length && /^\|.*\|\s*$/.test(L[i])) rows.push(L[i++]);
      const cells = r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
      const head = cells(rows[0]), body = rows.slice(/^\|[\s:|-]+\|$/.test(rows[1] || '') ? 2 : 1);
      if (head.length >= 4) out.push('<p class="tblh">표가 넓어요 — 옆으로 밀면 나머지 칸이 보여요 →</p>');
      out.push(`<div class="tbl"><table><thead><tr>${head.map(c => `<th>${inline(c)}</th>`).join('')}</tr></thead><tbody>` +
        body.map(r => `<tr>${cells(r).map(c => `<td>${inline(c)}</td>`).join('')}</tr>`).join('') + '</tbody></table></div>');
      continue;
    }
    if (/^[-*] /.test(l)) { const it = []; while (i < L.length && /^[-*] /.test(L[i])) it.push(L[i++].slice(2)); out.push('<ul>' + it.map(t => `<li>${inline(t)}</li>`).join('') + '</ul>'); continue; }
    if (/^\d+\. /.test(l)) { const it = []; while (i < L.length && /^\d+\. /.test(L[i])) it.push(L[i++].replace(/^\d+\. /, '')); out.push('<ol>' + it.map(t => `<li>${inline(t)}</li>`).join('') + '</ol>'); continue; }
    const p = []; while (i < L.length && L[i].trim() && !/^(#{2,3} |```|\||[-*] |\d+\. )/.test(L[i])) p.push(L[i++]);
    out.push(`<p>${inline(p.join(' '))}</p>`);
  }
  return out.join('\n');
}
function loadGuides() {
  if (!fs.existsSync(CONFIG.guides)) return [];
  return fs.readdirSync(CONFIG.guides).filter(f => f.endsWith('.md')).sort().map(f => {
    const raw = fs.readFileSync(path.join(CONFIG.guides, f), 'utf8');
    const m = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
    if (!m) throw new Error('머리말 없음: ' + f);
    const meta = {}; for (const ln of m[1].split('\n')) { const k = ln.indexOf(':'); if (k > 0) meta[ln.slice(0, k).trim()] = ln.slice(k + 1).trim(); }
    for (const k of ['slug', 'title', 'desc']) if (!meta[k]) throw new Error(`${f}: ${k} 없음`);
    if (!/^[a-z0-9-]+$/.test(meta.slug)) throw new Error(`${f}: slug 형식`);
    meta.calc = (meta.calc || '').split(',').map(s => s.trim()).filter(Boolean);
    for (const c of meta.calc) if (!CALCS.find(x => x[0] === c)) throw new Error(`${f}: 없는 계산기 ${c}`);
    return { ...meta, body: mdToHtml(m[2]) };
  });
}

// JSON-LD: '<'를 \u003c로 바꿔 스크립트 태그 안전
const ldTag = o => `<script type="application/ld+json">${JSON.stringify(o).replace(/</g, '\\u003c')}</script>`;
const crumbs = list => ({ '@context': 'https://schema.org', '@type': 'BreadcrumbList',
  itemListElement: list.map(([name, url], i) => ({ '@type': 'ListItem', position: i + 1, name, item: CONFIG.domain + url })) });
function page({ title, desc, url, body, ads = true, ld = [], type = 'website' }) {
  // ads=false: 개인정보처리방침 등 광고 태그를 넣지 않는 페이지(애드센스 안내 answer/10961370)
  const naver = url === '/' && CONFIG.naver ? `<meta name="naver-site-verification" content="${esc(CONFIG.naver)}">\n` : '';
  const adsMeta = url === '/' && CONFIG.adsense ? `<meta name="google-adsense-account" content="ca-${CONFIG.adsense}">\n` : '';
  const full = `${title} | ${CONFIG.name}`;
  return `<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
${naver}${adsMeta}<title>${esc(full)}</title>
<meta name="description" content="${esc(desc)}">
<meta name="theme-color" content="#170d1c">
<link rel="canonical" href="${CONFIG.domain}${url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="${type}"><meta property="og:site_name" content="${esc(CONFIG.name)}"><meta property="og:locale" content="ko_KR">
<meta property="og:title" content="${esc(full)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${CONFIG.domain}${url}">
<meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;700;800&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
${ld.map(ldTag).join('\n')}
${ads ? (CONFIG.adsOn ? `<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-${CONFIG.adsense}" crossorigin="anonymous"></script>` : '<!-- ADSENSE: 7주 차 승인 후 자동광고/광고 단위 코드 삽입 자리 -->') : '<!-- 이 페이지는 광고 태그 금지 -->'}
</head><body>
<header><div class="wrap top"><a class="logo" href="/"><span class="mark" aria-hidden="true">%</span>${esc(CONFIG.name)}</a>
<nav><a href="/#all">계산기</a><a href="/guide/">해설</a><a href="/about/">소개</a></nav></div></header>
<main class="wrap">${body}</main>
<footer><div class="wrap">
<div>계산 결과는 참고용입니다. 실제 정산·세액은 각 플랫폼 정산 내역과 신고 결과가 우선합니다.</div>
<div>기준일 ${CONFIG.basis} · 운영 ${esc(CONFIG.owner)}</div>
<a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a><a href="/sources/">기준·출처</a><a href="/contact/">문의</a>
</div></footer><script src="/v.js" defer></script></body></html>`;
}
// 공개판: 애드센스 승인 전에는 빈 상자를 보이지 않게(허접해 보임) 주석만 남긴다
const adSlot = label => CONFIG.adPreview
  ? `<div class="ad" aria-hidden="true">광고 자리(${label}) — 공개·애드센스 승인 전엔 비어 있음</div>`
  : `<!-- AD_SLOT: ${label} -->`;

function write(rel, html) {
  const f = path.join(OUT, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, html);
}
const guideCard = g => `<a class="card" href="/guide/${g.slug}/"><b>${esc(g.title)}</b><span>${esc(g.desc)}</span></a>`;
const cardOf = c => `<a class="card" href="/calc/${c[0]}/"><b>${esc(c[2])}</b><span>${esc(c[3])}</span></a>`;
// 계산기 페이지 정적 본문 — 예시 결과는 시제품 Calc로 계산
function calcInfo(c, APP, CONTENT) {
  const k = CONTENT && CONTENT[c[0]];
  if (!k || !APP) return { html: '', ex: null };
  let exLines;
  try { exLines = k.ex[1](APP.Calc); } catch (e) { throw new Error(`${c[0]} 예시 계산 실패: ${e.message}`); }
  if (exLines.some(s => /NaN|undefined|null|Infinity/.test(s))) throw new Error(`${c[0]} 예시 결과 이상: ${exLines.join(' / ')}`);
  const d = APP.desc[c[1]];
  const src = APP.src[c[1]];
  const html = `<section class="info" aria-label="${esc(c[2])} 계산기 설명">
${d ? `<h2>이 계산기로 알 수 있는 것</h2><p>${esc(d[1])}</p>` : ''}
<h2>계산 방법</h2><ol>${k.how.map(t => `<li>${esc(t)}</li>`).join('')}</ol>
<h2>예시</h2><div class="ex"><p><b>입력</b> ${esc(k.ex[0])}</p>${exLines.map(t => `<p>→ ${esc(t)}</p>`).join('')}</div>
<p class="srcline">예시 숫자는 위 계산기와 같은 계산식으로 자동 계산한 값입니다.</p>
${k.faq && k.faq.length ? `<h2>자주 묻는 질문</h2>${k.faq.map(([q, a]) => `<div class="qa"><b>${esc(q)}</b><p>${esc(a)}</p></div>`).join('')}` : ''}
<h2>기준과 출처</h2><p class="srcline">${src ? src : '이 계산기는 법정 요율이 없는 계산이라 입력한 값으로만 계산합니다. 마켓 수수료처럼 판매자마다 다른 값은 내 판매자 화면의 요율을 직접 넣으세요. 공식 출처 목록은 <a href="/sources/">기준·출처</a>에 있습니다.'}</p>
</section>`;
  return { html, ex: exLines };
}
function build() {
  const GUIDES = loadGuides();
  const APP = loadApp(), CONTENT = loadContent();
  fs.rmSync(OUT, { recursive: true, force: true });
  write('assets/site.css', CSS);
  write('favicon.svg', FAVICON);
  const org = { '@type': 'Organization', name: 'DELO', url: CONFIG.domain + '/', email: CONFIG.mail };
  // 홈
  let groups = '';
  for (const [k, label] of Object.entries(TOPICS)) {
    const list = CALCS.filter(c => c[4] === k);
    groups += `<h2 id="${k}">${label} <span class="badge">${list.length}개</span></h2><div class="grid">` + list.map(cardOf).join('') + '</div>';
  }
  write('index.html', page({
    title: '셀러·사장님 계산기 모음', url: '/',
    desc: '마진, 오픈마켓 수수료, 부가세, ROAS, 주휴수당 월급, 퇴직금까지 — 공식 출처 기준 무료 계산기 ' + CALCS.length + '개',
    ld: [{ '@context': 'https://schema.org', '@type': 'WebSite', name: CONFIG.name, url: CONFIG.domain + '/', inLanguage: 'ko-KR', publisher: org },
      { '@context': 'https://schema.org', ...org }],
    body: `<h1>셀러·사장님 계산기</h1><p class="lead">마진·수수료·부가세·광고·인건비 계산을 폰에서 3초 안에. 입력값은 저장하지 않습니다.</p>
<span class="badge">공식 출처 기준일 ${CONFIG.basis}</span><div id="all"></div>${groups}${adSlot('홈 하단')}`
  }));
  // 계산기 페이지
  let infoCount = 0;
  for (const c of CALCS) {
    const related = CALCS.filter(x => x[4] === c[4] && x[0] !== c[0]).slice(0, 3).map(cardOf).join('');
    const info = calcInfo(c, APP, CONTENT); if (info.html) infoCount++;
    const url = `/calc/${c[0]}/`;
    const desc = info.ex ? `${c[3]}. 예: ${info.ex[info.ex.length > 1 ? 1 : 0].replace(/^→ /, '')}. 공식 출처 기준, 무료, 입력값 저장 안 함.` : `${c[3]}. 공식 출처 기준, 무료, 입력값 저장 안 함.`;
    write(`calc/${c[0]}/index.html`, page({
      title: `${c[2]} 계산기`, url, desc,
      ld: [{ '@context': 'https://schema.org', '@type': 'WebApplication', name: `${c[2]} 계산기`, url: CONFIG.domain + url, description: c[3],
        applicationCategory: 'FinanceApplication', operatingSystem: 'Any', browserRequirements: 'JavaScript', inLanguage: 'ko-KR',
        offers: { '@type': 'Offer', price: '0', priceCurrency: 'KRW' }, publisher: org },
        crumbs([['홈', '/'], [`${c[2]} 계산기`, url]])],
      body: `<h1>${esc(c[2])} 계산기</h1><p class="lead">${esc(c[3])}</p>
<iframe class="calc" src="/app/index.html?embed=1&amp;t=${c[1]}" title="${esc(c[2])} 계산기" loading="eager"></iframe>
<div class="note">참고용 계산입니다. 수수료·세율 출처와 확인일은 계산기 아래와 <a href="/sources/">기준·출처</a>에 있습니다.</div>
${adSlot('계산기 아래 — 결과를 가리지 않는 위치')}
${info.html}
${(g => g.length ? `<h2>관련 해설</h2><div class="grid">${g.map(guideCard).join('')}</div>` : `<!-- GUIDES:${c[0]} 관련 해설 자리 -->`)(GUIDES.filter(g => g.calc.includes(c[0])).slice(0, 4))}
<h2>같이 쓰는 계산기</h2><div class="grid">${related}</div>`
    }));
  }
  const popular = ['margin', 'market-fee', 'vat', 'wage', 'four-insurance', 'income-tax'].map(s => CALCS.find(c => c[0] === s)).map(cardOf).join('');
  write('guide/index.html', page({ title: '해설', url: '/guide/', desc: '셀러·사장님 계산 해설 모음 — 예시 숫자로 푼 마진·수수료·세금·인건비',
    ld: [crumbs([['홈', '/'], ['해설', '/guide/']])],
    body: `<h1>해설</h1><p class="lead">계산기마다 자주 묻는 질문을 실제 예시 숫자로 풀어 순서대로 올립니다. 먼저 많이 찾는 계산기부터 써 보세요.</p>
${GUIDES.length ? `<h2>해설 <span class="badge">${GUIDES.length}개</span></h2><div class="grid">${GUIDES.map(guideCard).join('')}</div><h2>많이 찾는 계산기</h2>` : ''}<div class="grid">${popular}</div>` }));
  for (const g of GUIDES) {
    const calcs = g.calc.map(s => CALCS.find(c => c[0] === s)).map(cardOf).join('');
    const more = GUIDES.filter(x => x !== g && x.calc.some(c => g.calc.includes(c))).slice(0, 2).map(guideCard).join('');
    const url = `/guide/${g.slug}/`;
    const art = { '@context': 'https://schema.org', '@type': 'Article', headline: g.title, description: g.desc, inLanguage: 'ko-KR',
      mainEntityOfPage: CONFIG.domain + url, author: org, publisher: org };
    if (/^\d{4}-\d{2}-\d{2}$/.test(g.date || '')) { art.datePublished = g.date; art.dateModified = g.date; }
    write(`guide/${g.slug}/index.html`, page({ title: g.title, url, desc: g.desc, type: 'article',
      ld: [art, crumbs([['홈', '/'], ['해설', '/guide/'], [g.title, url]])],
      body: `<article><h1>${esc(g.title)}</h1><p class="lead">${esc(g.desc)}</p>${g.date ? `<span class="badge">작성·확인 ${esc(g.date)}</span>` : ''}
${g.body}</article>
<div class="note">참고용 설명입니다. 실제 정산·세액은 각 플랫폼 정산 내역과 홈택스 신고 결과가 우선하며, 세무 판단은 세무사 또는 국세청 126에 확인하세요. 기준·출처는 <a href="/sources/">기준·출처</a>.</div>
${adSlot('해설 하단')}
${calcs ? `<h2>바로 계산하기</h2><div class="grid">${calcs}</div>` : ''}${more ? `<h2>같이 읽을 해설</h2><div class="grid">${more}</div>` : ''}`
    }));
  }
  write('about/index.html', page({ title: '소개', url: '/about/', desc: CONFIG.name + ' 소개', ld: [crumbs([['홈', '/'], ['소개', '/about/']])], body: `<h1>${esc(CONFIG.name)} 소개</h1>
<p>온라인 셀러와 소상공인이 매일 하는 계산(마진, 오픈마켓 수수료, 부가세, 광고 ROAS, 최저임금 월급 등)을 한 곳에서 빠르게 할 수 있도록 만든 무료 계산기 모음입니다.</p>
<ul><li><b>공식 출처만</b>: 수수료·세율은 국세청·고용노동부·금융위원회·각 마켓 판매자 가이드 등 공식 자료로 확인한 값만 쓰고, 계산기마다 출처와 확인일을 적습니다. 공식 공개 자료가 없는 값은 직접 입력하게 둡니다.</li>
<li><b>입력값은 저장하지 않습니다</b>: 모든 계산은 이용자 브라우저 안에서 이뤄지고, 입력한 숫자는 서버로 전송되지 않습니다.</li>
<li><b>참고용입니다</b>: 실제 정산·세액은 각 플랫폼 정산 내역과 신고 결과가 우선합니다. 세무 판단은 세무사 또는 국세청 126에 확인하세요.</li></ul>
<h2 id="contact">운영·문의</h2><p>${esc(CONFIG.owner)} · 오류 제보·문의: ${esc(CONFIG.mail)}<br>수수료·세율이 바뀌면 확인 후 갱신하고, 갱신일을 각 페이지에 표시합니다.</p>` }));
  // 개인정보처리방침 v0.2(12/10): 개인정보 보호법 제30조제1항·시행령 제31조제1항 항목과 개인정보보호위원회 「개인정보 처리방침 작성지침」(2024-04-30 개정) 기재 요령으로 대조
  // 구제기관 번호 확인(공식, 12/10): pipc.go.kr 침해신고 안내(118), korea.kr newsId=148900161(분쟁조정 1833-6972)
  write('privacy/index.html', page({ title: '개인정보처리방침', url: '/privacy/', desc: '개인정보처리방침', ads: false, body: `<h1>개인정보처리방침</h1><p class="lead">시행일: ${esc(CONFIG.opened)}</p>
<p>${esc(CONFIG.owner)}(이하 '운영자')는 「개인정보 보호법」 제30조에 따라 이용자의 개인정보를 보호하고 관련 고충을 신속하게 처리하기 위해 다음과 같이 개인정보처리방침을 정하여 공개합니다. 운영자는 처리 목적에 필요한 최소한의 정보만 처리합니다.</p>
<h2>1. 처리 목적과 처리하는 항목</h2><ul><li><b>계산기 입력값</b>: 이용자 기기(브라우저) 안에서만 계산되며 서버로 전송·저장되지 않습니다. 회원가입·로그인·입력 폼이 없습니다.</li>
<li><b>접속 기록</b>(방문 페이지, 접속 시각, 브라우저·기기 종류, IP 주소): 사이트 운영·보안과 이용 통계를 위해 호스팅 업체와 통계 도구에 의해 자동으로 수집될 수 있습니다.</li>
<li><b>문의 메일</b>: 이용자가 메일로 문의할 때 보낸 메일 주소와 내용 — 답변 목적으로만 이용합니다.</li></ul>
<h2>2. 처리 및 보유 기간</h2><ul><li>접속 기록: 호스팅 업체·통계 도구가 정한 보관 기간 동안 보관 후 해당 업체가 삭제합니다.</li><li>문의 메일: 답변 완료 후 1년 보관 뒤 파기(분쟁 대응 목적)</li></ul>
<h2>3. 파기 절차와 방법</h2><p>보유 기간이 지나거나 목적이 달성된 정보는 지체 없이 파기합니다. 전자 파일은 복구할 수 없는 방법으로 삭제하고, 종이 문서는 만들지 않습니다.</p>
<h2>4. 제3자 제공</h2><p>이용자의 개인정보를 제3자에게 제공하지 않습니다. 다만 아래 6항의 광고·통계 도구가 쿠키로 직접 정보를 수집할 수 있습니다.</p>
<h2>5. 처리 위탁과 국외 처리</h2><ul><li>사이트 호스팅: ${esc(CONFIG.host)}</li><li>광고(Google 애드센스)·통계: Google LLC — 쿠키를 통해 수집된 정보는 Google의 정책에 따라 미국 등 국외에서 처리될 수 있습니다.</li></ul>
<h2>6. 쿠키 등 자동 수집 장치와 거부 방법</h2><ul><li>이 사이트는 Google 애드센스 광고를 게재할 수 있습니다. Google을 포함한 제3자 업체는 쿠키를 사용해 이용자가 이 사이트나 다른 사이트를 이전에 방문한 기록을 바탕으로 광고를 게재합니다.</li>
<li>Google은 광고 쿠키를 사용해, Google과 파트너가 이 사이트 및 다른 인터넷 사이트 방문 기록을 바탕으로 광고를 게재할 수 있습니다.</li>
<li>이용자는 <a href="https://adssettings.google.com" rel="nofollow">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있습니다. 또는 <a href="https://www.aboutads.info" rel="nofollow">www.aboutads.info</a>에서 제3자 업체의 맞춤 광고 쿠키 사용을 해제할 수 있습니다.</li>
<li>쿠키 거부: 브라우저 설정에서 쿠키 저장을 거부할 수 있습니다(크롬: 설정 → 개인정보 보호 및 보안 → 서드 파티 쿠키 / 사파리: 설정 → Safari → 크로스 사이트 추적 방지). 거부해도 계산기는 그대로 쓸 수 있으며, 광고 표시가 달라질 수 있습니다.</li>
<li>운영자는 만 14세 미만 아동을 대상으로 맞춤형 광고를 하지 않습니다.</li></ul>
<h2>7. 이용자의 권리와 행사 방법</h2><p>이용자는 언제든지 자신의 개인정보 열람·정정·삭제·처리정지를 요구할 수 있습니다. 아래 연락처로 메일을 보내면 지체 없이 조치합니다. 법정대리인이나 위임받은 사람을 통해서도 요구할 수 있습니다.</p>
<h2>8. 안전성 확보 조치</h2><p>운영자는 개인정보를 저장하는 서버·데이터베이스를 두지 않고, 문의 메일 계정은 2단계 인증으로 보호하며, 접근 권한을 운영자 1명으로 제한합니다.</p>
<h2>9. 개인정보 보호 담당 부서</h2><p>부서: ${esc(CONFIG.cpo)} · 연락처: ${esc(CONFIG.mail)}<br>개인정보 침해 신고·상담은 개인정보침해신고센터(국번 없이 118, privacy.kisa.or.kr), 개인정보 분쟁조정위원회(1833-6972, www.kopico.go.kr)에도 할 수 있습니다.</p>
<h2>10. 변경</h2><p>이 방침이 바뀌면 시행 7일 전부터 이 페이지에 바뀐 내용과 시행일을 공지합니다.</p>
<!-- TODO: ①법·시행령 원문(국가법령정보센터) 재확인 ②문의 메일 2단계 인증 실제 설정 확인(대표) -->` }));
  write('sources/index.html', page({ title: '기준·출처', url: '/sources/', desc: '계산기에 쓴 수수료·세율의 공식 출처와 확인일', ld: [crumbs([['홈', '/'], ['기준·출처', '/sources/']])],
    body: `<h1>기준·출처</h1><p class="lead">계산에 쓴 수수료·세율은 아래 공식 자료로 확인한 값만 씁니다. 공식 공개 요율표가 없는 마켓(스마트스토어·쿠팡·11번가·G마켓·오늘의집 등)은 숫자를 자동으로 넣지 않고 판매자 화면의 내 요율을 직접 입력하게 둡니다.</p>
${SOURCES.map(s => `<div class="src"><b>${esc(s[0])}</b><span>${esc(s[1])} · 확인일 ${s[3]}</span><a href="${esc(s[2])}" rel="nofollow noopener" target="_blank">${esc(s[2].replace(/^https?:\/\//, '').slice(0, 90))}</a></div>`).join('\n')}
<div class="note">요율이 바뀌면 확인 후 계산기와 이 표를 갱신합니다. 틀린 값을 발견하시면 <a href="/contact/">문의</a>로 알려 주세요.</div>` }));
  write('404.html', page({ title: '페이지를 찾을 수 없음', url: '/404.html', desc: '없는 페이지', ads: false,
    body: '<h1>페이지를 찾을 수 없어요</h1><p class="lead">주소가 바뀌었을 수 있습니다.</p><a class="btn" href="/">계산기 목록으로</a>' }));
  const urls = ['/', '/guide/', '/about/', '/privacy/', '/sources/', ...CALCS.map(c => `/calc/${c[0]}/`), ...GUIDES.map(g => `/guide/${g.slug}/`)];
  write('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
    urls.map(u => `<url><loc>${CONFIG.domain}${u}</loc><lastmod>${CONFIG.basis}</lastmod></url>`).join('\n') + '\n</urlset>\n');
  write('robots.txt', `User-agent: *\nAllow: /\nSitemap: ${CONFIG.domain}/sitemap.xml\n`);
  if (CONFIG.adsense) write('ads.txt', `google.com, ${CONFIG.adsense}, DIRECT, f08c47fec0942fa0\n`);
  return { pages: urls.length, info: infoCount };
}
if (require.main === module) { const r = build(); console.log('pages', r.pages, 'calc-info', r.info + '/' + CALCS.length, 'guides', loadGuides().length); }
module.exports = { build, CALCS, mdToHtml, loadGuides };
