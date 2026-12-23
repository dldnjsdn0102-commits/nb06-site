#!/usr/bin/env python3
# patch-n29 — 관점 ⑦ 검색: '연장근로수당 계산법' 해설 새로 쓰기(계산기 /calc/overtime-pay/ 짝 해설) + 노동절 명칭·공휴일 바로잡기
# (계산기 고도화방 2026-12-24 04:4x)
# 사용: python3 build-src/patch-n29.py <사이트 폴더>   (여러 번 돌려도 같음)
# 근거(2026-12-24 확인):
#   근로기준법 제56조(연장 50%·야간 50%·휴일 8시간 이내 50%/초과 100% 가산), 제53조(연장 1주 12시간),
#   제11조·시행령 별표1(상시 4명 이하 가산 제외) — 찾기쉬운 생활법령정보.
#   기간제 및 단시간근로자 보호 등에 관한 법률 제6조(단시간근로자 소정근로시간 초과 시 동의·1주 12시간·통상임금 50% 이상 가산, 2014-09-19 시행).
#   노동절: 2025-11 법 개정으로 '근로자의 날' → '노동절', 2026-04-28 '관공서의 공휴일에 관한 규정' 개정 국무회의 의결로
#   노동절(5/1)·제헌절(7/17) 공휴일(머니투데이 2026-04-28, 인사혁신처 발표 보도).
#   2026 최저시급 10,320원·2027 10,700원(사이트 기존 값, 고용노동부 고시·보도자료).
# 계산식 변경 0(계산기 값 그대로). 예시 숫자는 계산기 ovt 식(원 미만 버림, 한 달 = ×365÷84)과 같은 방식.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(root, *a)
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
changed = []
def save(p, old, new):
    if old != new: wr(p, new); changed.append(os.path.relpath(p, root))
def once(s, marker, old, new, what):
    if marker in s: return s
    assert s.count(old) == 1, f'{what}: 기준 문자열 {s.count(old)}개'
    return s.replace(old, new)

SLUG = 'overtime-pay-calculation'
URL = f'https://delocalc.com/guide/{SLUG}/'
H1 = '연장근로수당 계산법 2026·2027 — 1.5배·야간 50%·휴일 8시간 넘으면 2배'
TITLE = H1 + ' | 셀러 계산기'
DESC = ('연장근로수당 = 통상시급 × 연장시간 × 1.5. 2027년 최저시급 10,700원이면 연장 1시간 16,050원, 야간은 5,350원 더, '
        '휴일 8시간 넘은 시간은 21,400원. 5인 미만은 가산 없음, 알바는 계약 시간을 넘기면 1.5배.')
CARD_SPAN = ('연장 1시간 = 시급의 1.5배(2027년 16,050원). 밤 10시~아침 6시는 50% 더, 휴일 8시간 넘으면 2배. '
             '5인 미만은 가산 없음, 주 20시간 알바가 24시간 일하면 넘은 4시간도 1.5배.')
EASY = 'https://www.easylaw.go.kr/CSA/template/hwp/csm/2042/3-1-1-1/parsed/content.view.html'
ESC = lambda t: t.replace('&', '&amp;').replace('"', '&quot;')

ART = f'''<h1>{H1}</h1><p class="lead">{DESC}</p><span class="badge">작성·확인 2026-12-24</span>
<p><b>한 줄 답</b>: 연장근로수당 = <b>통상시급 × 연장시간 × 1.5</b>. 밤 10시~아침 6시에 일한 시간은 시급의 50%를 더 얹고, 쉬는 날 8시간을 넘긴 시간은 2배입니다. 상시 근로자 4명 이하 사업장은 가산 없이 일한 시간만큼만 줍니다.</p>
<h2>1시간에 얼마 (5인 이상)</h2>
<p class="tblh">표가 넓어요 — 옆으로 밀면 나머지 칸이 보여요 →</p>
<div class="tbl"><table><thead><tr><th>구분</th><th>가산율</th><th>2026년 시급 10,320원</th><th>2027년 시급 10,700원</th></tr></thead><tbody>
<tr><td>연장근로</td><td>1.5배</td><td>15,480원</td><td>16,050원</td></tr>
<tr><td>야간근로(밤 10시~아침 6시)</td><td>+50%</td><td>+5,160원</td><td>+5,350원</td></tr>
<tr><td>휴일근로 8시간까지</td><td>1.5배</td><td>15,480원</td><td>16,050원</td></tr>
<tr><td>휴일근로 8시간 넘은 시간</td><td>2배</td><td>20,640원</td><td>21,400원</td></tr>
<tr><td>연장 + 야간이 겹친 시간</td><td>2배</td><td>20,640원</td><td>21,400원</td></tr>
</tbody></table></div>
<p>야간은 그 시간의 기본 시급이 이미 임금에 들어 있어서 '더 주는 50%'만 적었습니다. 시급이 최저임금보다 높으면 실제 시급으로 바꿔 곱하면 됩니다.</p>
<h2>한 주 연장 시간별 한 달 수당 (2027년 시급 10,700원)</h2>
<p class="tblh">표가 넓어요 — 옆으로 밀면 나머지 칸이 보여요 →</p>
<div class="tbl"><table><thead><tr><th>한 주 연장</th><th>한 주 (5인 이상)</th><th>한 달 (5인 이상)</th><th>한 달 (5인 미만)</th><th>차이(가산분)</th></tr></thead><tbody>
<tr><td>2시간</td><td>32,100원</td><td>139,482원</td><td>92,988원</td><td>46,494원</td></tr>
<tr><td>4시간</td><td>64,200원</td><td>278,964원</td><td>185,976원</td><td>92,988원</td></tr>
<tr><td>6시간</td><td>96,300원</td><td>418,446원</td><td>278,964원</td><td>139,482원</td></tr>
<tr><td>8시간</td><td>128,400원</td><td>557,928원</td><td>371,952원</td><td>185,976원</td></tr>
<tr><td>12시간(한도)</td><td>192,600원</td><td>836,892원</td><td>557,928원</td><td>278,964원</td></tr>
</tbody></table></div>
<p>한 달 = 한 주 × 365 ÷ 7 ÷ 12(약 4.345주), 원 미만 버림. 기본 월급 위에 더 붙는 금액이고 세금·4대보험 공제 전입니다.</p>
<pre><code>연장수당: =ROUNDDOWN(시급*연장시간*IF(5인이상,1.5,1),0)
야간 가산: =ROUNDDOWN(시급*야간시간*IF(5인이상,0.5,0),0)
휴일수당: =ROUNDDOWN(시급*MIN(휴일시간,8)*IF(5인이상,1.5,1)+시급*MAX(휴일시간-8,0)*IF(5인이상,2,1),0)
한 달 환산: =ROUNDDOWN(한주합계*365/7/12,0)</code></pre>
<h2>계산 순서</h2>
<ol><li><b>통상시급을 정합니다.</b> 시급제는 계약 시급, 월급제는 월 통상임금 ÷ 209시간(주 40시간 기준). 월급 300만 원이면 약 14,354원입니다.</li>
<li><b>연장 시간을 셉니다.</b> 하루 8시간 또는 한 주 40시간을 넘겨 실제 일한 시간입니다. 쉬는 시간(휴게)은 뺍니다.</li>
<li><b>야간 시간을 따로 셉니다.</b> 밤 10시~아침 6시에 일한 시간 전부입니다. 연장과 겹쳐도 야간 쪽에 또 셉니다.</li>
<li><b>휴일에 일한 시간은 연장과 따로</b> 8시간까지·넘은 시간으로 나눠 셉니다. 같은 시간을 연장에 또 넣으면 두 번 계산됩니다.</li>
<li>사업장이 상시 5명 이상인지 확인하고, 4명 이하면 가산율을 빼고 계산합니다.</li></ol>
<h2>실제 숫자로 (2027년 기준)</h2>
<p><b>월급 300만 원 직원이 매주 4시간 더 일할 때</b> — 통상시급 14,354원 × 1.5 × 4시간 = 한 주 86,124원, 한 달 약 374,231원입니다. 월급제라고 연장수당이 월급에 녹아 있는 것이 아니라, 계약서에 따로 정하지 않았다면 이만큼 더 줘야 합니다.</p>
<p><b>주 20시간 계약 알바가 24시간 일한 주</b> — 하루 8시간·주 40시간은 안 넘었지만, 상시 5명 이상 사업장의 단시간근로자가 계약한 시간(소정근로시간)을 넘겨 일하면 넘은 시간에 50%를 더 줘야 합니다(기간제법 제6조). 10,700원 × 1.5 × 4시간 = 64,200원입니다. 넘기는 것도 본인 동의가 있어야 하고 한 주 12시간까지입니다.</p>
<p><b>저녁 6시 퇴근인데 밤 11시까지 남은 날</b> — 연장 5시간 × 16,050원 = 80,250원에 밤 10~11시 1시간 야간 가산 5,350원을 더해 85,600원입니다.</p>
<p><b>쉬는 날 10시간 일한 날</b> — 8시간 × 16,050원 = 128,400원, 넘은 2시간 × 21,400원 = 42,800원, 합계 171,200원입니다.</p>
<p><b>같은 연장 5시간, 직원 4명 가게</b> — 가산이 없으니 10,700원 × 5시간 = 53,500원입니다. 가산이 없을 뿐 일한 시간 임금은 줘야 합니다.</p>
<h2>사장님 판단</h2>
<p>한 주 연장 4시간이 고정으로 생기면 2027년 최저시급으로도 한 달 약 28만 원, 1년 약 335만 원이 더 듭니다. 매주 반복되는 연장이라면 단시간 알바 한 명을 더 쓰는 쪽이 싼지 <a href="/calc/wage/">시급·월급 계산기</a>와 <a href="/calc/four-insurance/">4대보험료 계산기</a>로 같이 비교해 보세요. 연장수당을 포함한 월급은 4대보험료와 퇴직금(평균임금)도 올립니다.</p>
<h2>헷갈리는 것</h2>
<ul><li><b>공휴일에 일하면</b>: 5인 이상 사업장은 관공서 공휴일·대체공휴일이 유급휴일이라 그날 일한 시간이 휴일근로입니다. 2026년부터 노동절(5월 1일, 예전 '근로자의 날')과 제헌절(7월 17일)도 공휴일에 들어갔습니다.</li>
<li><b>포괄임금(고정 연장수당)</b>: 실제 일한 시간으로 계산한 금액이 정해 둔 고정 수당보다 많으면 차액 문제가 생길 수 있습니다. 실제 시간을 넣어 비교해 보고, 판단은 노무사에게 확인하세요.</li>
<li><b>5인 미만인지 셀 때</b>: 아르바이트·단시간 근로자도 사람 수에 들어갑니다(사장 본인과 동거 친족만 쓰는 곳은 제외).</li></ul>
<h2>기준</h2>
<p>근로기준법 제56조(연장·야간·휴일근로 가산)·제53조(연장 1주 12시간)·제11조와 시행령 별표1(4명 이하 가산 제외), 기간제 및 단시간근로자 보호 등에 관한 법률 제6조(단시간근로자 초과근로 50% 가산, 2014-09-19 시행) — <a href="{EASY}" target="_blank" rel="noopener">찾기쉬운 생활법령정보(법제처)</a>. 노동절·제헌절 공휴일은 2026-04-28 '관공서의 공휴일에 관한 규정' 개정(인사혁신처 발표 보도). 2026년 최저임금 10,320원, 2027년 10,700원(고용노동부). 확인일 2026-12-24.</p>'''

GUIDE = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{ESC(DESC)}">
<meta name="theme-color" content="#170d1c">
<link rel="canonical" href="{URL}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article"><meta property="og:site_name" content="셀러 계산기"><meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{ESC(TITLE)}"><meta property="og:description" content="{ESC(DESC)}"><meta property="og:url" content="{URL}">
<meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;700;800&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Article","headline":"{H1}","description":"{DESC}","inLanguage":"ko-KR","mainEntityOfPage":"{URL}","author":{{"@type":"Organization","name":"DELO","url":"https://delocalc.com/","email":"deloshopdelo@gmail.com"}},"publisher":{{"@type":"Organization","name":"DELO","url":"https://delocalc.com/","email":"deloshopdelo@gmail.com"}},"datePublished":"2026-12-24","dateModified":"2026-12-24"}}</script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"홈","item":"https://delocalc.com/"}},{{"@type":"ListItem","position":2,"name":"해설","item":"https://delocalc.com/guide/"}},{{"@type":"ListItem","position":3,"name":"{H1}","item":"{URL}"}}]}}</script>
<!-- ADSENSE: 7주 차 승인 후 자동광고/광고 단위 코드 삽입 자리 -->
</head><body>
<header><div class="wrap top"><a class="logo" href="/" aria-label="셀러 계산기 홈"><span class="lw">셀러</span><span class="lw2">계산기</span></a>
<nav><a href="/#all">계산기</a><a href="/guide/">해설</a><a href="/about/">소개</a></nav></div></header>
<main class="wrap"><article>{ART}</article>
<div class="note">참고용 설명입니다. 실제 지급액·분쟁은 고용노동부 고객상담센터(1350) 또는 공인노무사에게 확인하세요. 기준·출처는 <a href="/sources/">기준·출처</a>.</div>
<!-- AD_SLOT: 해설 하단 -->
<h2>바로 계산하기</h2><div class="grid"><a class="card" href="/calc/overtime-pay/"><b>연장·야간·휴일수당</b><span>시급과 시간으로 가산수당·한 달 합계, 5인 미만 차이</span></a><a class="card" href="/calc/wage/"><b>시급·월급</b><span>주휴수당 포함 월급과 시급 환산</span></a><a class="card" href="/calc/four-insurance/"><b>4대보험료</b><span>월 보수로 근로자 공제액·사업주 부담·총 인건비</span></a></div><h2>같이 읽을 해설</h2><div class="grid"><a class="card" href="/guide/weekly-holiday-pay/"><b>주휴수당 계산 2026 — 주 20시간 알바 월급</b><span>주 15시간 이상이면 붙는 주휴수당. 근무시간별 월급 표.</span></a><a class="card" href="/guide/employee-total-cost/"><b>직원 1명 실제 비용 — 월급 + 사업주 4대보험 + 퇴직금 적립</b><span>월급에 사업주 4대보험과 퇴직금 적립을 더한 한 달·1년 비용.</span></a></div></main>
<footer><div class="wrap">
<div>계산 결과는 참고용입니다. 실제 정산·세액은 각 플랫폼 정산 내역과 신고 결과가 우선합니다.</div>
<div>기준일 2026-12-10 · 운영 DELO</div>
<a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a><a href="/sources/">기준·출처</a><a href="/contact/">문의</a>
</div></footer><script src="/v.js" defer></script></body></html>
'''

# 1) 새 해설
gp = P('guide', SLUG, 'index.html')
old = rd(gp) if os.path.exists(gp) else ''
save(gp, old, GUIDE)  # 다시 돌리면 해설 본문은 이 스크립트 내용으로 맞춘다

# 2) 해설 목록(카드 + 개수)
p = P('guide', 'index.html'); s0 = rd(p); s = s0
CARD = f'<a class="card" href="/guide/{SLUG}/"><b>{H1}</b><span>{CARD_SPAN}</span></a>'
anchor = '<a class="card" href="/guide/overseas-purchasing-agent-vat/">'
s = once(s, f'href="/guide/{SLUG}/"', anchor, CARD + anchor, '해설 목록 카드')
if CARD in s and '<span class="badge">80개</span>' in s and s0 != s:
    s = s.replace('<h2>해설 <span class="badge">80개</span></h2>', '<h2>해설 <span class="badge">81개</span></h2>', 1)
save(p, s0, s)

# 3) 홈 설명 개수
p = P('index.html'); s0 = rd(p); s = s0
if '해설 80개를' in s and f'/guide/{SLUG}/' not in s:
    s = s.replace('해설 80개를', '해설 81개를')
save(p, s0, s)

# 3b) 소개 개수
p = P('about', 'index.html'); s0 = rd(p); s = s0
if '해설 80편' in s and os.path.exists(gp):
    s = s.replace('해설 80편', '해설 81편')
save(p, s0, s)

# 4) sitemap
p = P('sitemap.xml'); s0 = rd(p); s = s0
if URL not in s:
    s = s.replace('</urlset>', f'<url><loc>{URL}</loc><lastmod>2026-12-24</lastmod></url>\n</urlset>', 1)
save(p, s0, s)

# 5) 상황별 계산기 목록(/calc/)
p = P('calc', 'index.html'); s0 = rd(p); s = s0
s = once(s, f'href="/guide/{SLUG}/"',
         '<span>시급과 시간으로 가산수당·한 달 합계, 5인 미만 차이</span></a><ul class="d2g"><li>',
         f'<span>시급과 시간으로 가산수당·한 달 합계, 5인 미만 차이</span></a><ul class="d2g"><li><a href="/guide/{SLUG}/">연장근로수당 계산법 — 1.5배·야간 50%·휴일 2배</a></li><li>',
         '/calc/ 목록')
save(p, s0, s)

# 6) 계산기 페이지: 관련 해설 맨 앞 + 노동절 문장
FAQ_OLD = '5인 이상 사업장은 관공서 공휴일과 대체공휴일이 법정 유급휴일이라, 그날 일하면 휴일근로입니다. 근로자의 날(5월 1일)도 유급휴일입니다.'
FAQ_NEW = ('5인 이상 사업장은 관공서 공휴일과 대체공휴일이 법정 유급휴일이라, 그날 일하면 휴일근로입니다. '
           '2026년부터 노동절(5월 1일, 예전 이름 근로자의 날)과 제헌절(7월 17일)도 공휴일에 들어갔습니다.')
for p in (P('calc', 'overtime-pay', 'index.html'), P('build-src', 'patch-n27.py')):
    if not os.path.exists(p): continue
    s0 = rd(p); s = s0
    if FAQ_OLD in s: s = s.replace(FAQ_OLD, FAQ_NEW)
    if p.endswith('.html'):
        s = once(s, f'href="/guide/{SLUG}/"', '<h2>관련 해설</h2><div class="grid">',
                 f'<h2>관련 해설</h2><div class="grid"><a class="card" href="/guide/{SLUG}/"><b>연장근로수당 계산법</b><span>1시간에 얼마·한 주 시간별 한 달 표, 알바가 계약 시간을 넘긴 경우까지.</span></a>',
                 '계산기 관련 해설')
    save(p, s0, s)

print('바뀐 파일', len(changed), changed)
