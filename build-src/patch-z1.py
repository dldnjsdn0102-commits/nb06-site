#!/usr/bin/env python3
"""patch-z1 (보드 행 515 ③④, 12/21 계산기 고도화방):
 ③ 소개(about) 보강 — 운영자·만드는 원칙·출처 확인 방법·고침 절차·문의 / 문의 페이지 /contact/ 새로 / 모든 쪽 아래 '문의' 링크 → /contact/
 ④ 얇고 주제가 다른 /quiz/(한식 퀴즈, 본문 약 256자)는 noindex,follow + sitemap에서 뺌(홈 '함께 보기' 링크는 그대로)
두 번 돌려도 같음. 사용: patch-z1.py <site 폴더>"""
import sys, os, re, glob
root = sys.argv[1]
def rd(p): return open(os.path.join(root, p), encoding='utf-8').read()
def wr(p, s):
    fp = os.path.join(root, p); os.makedirs(os.path.dirname(fp), exist_ok=True)
    old = open(fp, encoding='utf-8').read() if os.path.exists(fp) else None
    if old != s: open(fp, 'w', encoding='utf-8').write(s); print('patched', p)
    else: print('unchanged', p)

n_calc = len([d for d in os.listdir(os.path.join(root, 'calc')) if os.path.exists(os.path.join(root, 'calc', d, 'index.html'))])
n_guide = len([d for d in os.listdir(os.path.join(root, 'guide')) if os.path.exists(os.path.join(root, 'guide', d, 'index.html'))])
MAIL = 'deloshopdelo@gmail.com'

ABOUT = f'''<h1>셀러 계산기 소개</h1>
<p class="lead">온라인 셀러와 소상공인이 매일 하는 계산(마진, 오픈마켓 수수료, 부가세, 광고 ROAS, 최저임금 월급, 4대보험 등)을 한 곳에서 빠르게 할 수 있도록 만든 무료 계산기 모음입니다. 지금 계산기 {n_calc}개와 해설 {n_guide}편이 있습니다.</p>
<h2>누가 만드나요</h2>
<p>DELO(개인사업자, 대표 이원우)가 운영합니다. 온라인 판매를 준비하고 운영하면서 상품 하나를 올릴 때마다 마진·수수료·부가세를 엑셀로 다시 계산하던 불편에서 출발했습니다. 같은 계산을 누구나 폰에서 바로, 근거와 함께 확인할 수 있게 하는 것이 목표입니다. 계산기 설계·문안 작성과 점검에는 AI 도구를 함께 쓰며, 요율·세율은 아래 방법으로 공식 원문과 대조한 값만 반영합니다.</p>
<h2>만드는 원칙</h2>
<ul><li><b>공식 출처만</b>: 수수료·세율은 국세청·고용노동부·보건복지부·국민연금공단·금융위원회·각 마켓 판매자 안내 등 공식 자료로 확인한 값만 쓰고, 계산기마다 출처와 확인일을 적습니다. 공식 공개 자료가 없는 값은 추정해서 넣지 않고 직접 입력하게 둡니다.</li>
<li><b>입력값은 저장하지 않습니다(직접 켠 ‘내 기본값’ 제외)</b>: 모든 계산은 이용자 브라우저 안에서 이뤄지고, 입력한 숫자는 서버로 전송되지 않습니다.</li>
<li><b>참고용입니다</b>: 실제 정산·세액은 각 플랫폼 정산 내역과 신고 결과가 우선합니다. 세무 판단은 세무사 또는 국세청 126에 확인하세요.</li>
<li><b>광고는 계산을 가리지 않게</b>: 광고는 입력칸·결과 사이에 끼워 넣지 않고, 버튼처럼 보이게 꾸미지 않습니다.</li></ul>
<h2>출처를 확인하는 방법</h2>
<ol><li>법으로 정해진 세율·요율은 국가법령정보센터의 법령 원문을, 보험료율·최저임금은 담당 기관 공지 원문을 직접 엽니다. 블로그·뉴스 기사의 숫자는 그대로 쓰지 않습니다.</li>
<li>확인한 날짜를 계산기와 <a href="/sources/">기준·출처</a> 페이지에 함께 적습니다.</li>
<li>계산식은 손으로 푼 예시, 0원·아주 큰 금액 같은 경계값을 넣어 자동 시험을 돌린 뒤에만 반영합니다.</li>
<li>개정이 예고된 값(예: 다음 해 시행 사항)은 시행일에 맞춰 바꾸고, 시행 전에는 현재 값을 유지합니다.</li></ol>
<h2>틀린 곳을 발견하면</h2>
<p>제보를 받으면 공식 원문과 다시 대조해 고치고, 해당 페이지의 확인일을 새로 적습니다. 숫자가 바뀐 경우에는 무엇이 왜 바뀌었는지 해설에 남깁니다. 제보 방법은 <a href="/contact/">문의·오류 제보</a> 페이지에 있습니다.</p>
<h2 id="contact">운영·문의</h2><p>DELO(대표 이원우) · 오류 제보·문의: {MAIL}<br><a href="/contact/">문의·오류 제보 안내 보기</a> · <a href="/privacy/">개인정보처리방침</a></p>'''

CONTACT = f'''<h1>문의·오류 제보</h1>
<p class="lead">계산 결과가 이상하거나, 요율·세율이 바뀐 것을 발견하셨다면 알려 주세요. 메일 한 통이면 됩니다.</p>
<h2>보내는 곳</h2>
<p><b>{MAIL}</b> (DELO, 대표 이원우)</p>
<h2>이렇게 적어 주시면 빨리 확인할 수 있어요</h2>
<ol><li>어느 계산기인지(페이지 주소나 이름)</li>
<li>넣은 숫자 — 결과 화면의 ‘결과 링크 복사’로 얻은 주소를 붙여 주시면 같은 입력으로 바로 열어 볼 수 있습니다.</li>
<li>나온 결과와, 맞다고 생각하시는 결과</li>
<li>근거가 있다면 그 자료의 주소(정산 내역 화면, 공지 등 — 개인정보는 가려 주세요)</li></ol>
<h2>받은 뒤에는</h2>
<p>공식 원문과 다시 대조해 확인한 뒤 메일로 답장드립니다. 고친 경우에는 해당 계산기의 확인일을 새로 적고, 계산 결과가 바뀌었다면 바뀐 이유를 해설에 남깁니다.</p>
<h2>답하기 어려운 문의</h2>
<ul><li>개인별 세금 신고·절세 상담은 할 수 없습니다. 세무사 또는 국세청 126(국번 없이)에 문의해 주세요.</li>
<li>특정 마켓 계정의 정산·수수료 문제는 해당 마켓 판매자 센터가 정확합니다.</li></ul>
<h2>그 밖의 문의</h2>
<p>새로 있었으면 하는 계산기, 제휴·광고 문의도 같은 메일로 받습니다. 개인정보 열람·삭제 요청은 <a href="/privacy/">개인정보처리방침</a> 7·9항을 참고해 주세요.</p>'''

def set_main(html, body):
    return re.sub(r'<main class="wrap">.*?</main>', lambda m: '<main class="wrap">' + body + '</main>', html, count=1, flags=re.S)

# ③ about
a = rd('about/index.html')
if a.count('<main class="wrap">') != 1: sys.exit('stop: about main')
a2 = set_main(a, ABOUT)
a2 = a2.replace('content="셀러 계산기 소개"', 'content="셀러 계산기는 누가, 어떤 원칙으로 만드는지 — 공식 출처 확인 방법, 고침 절차, 문의"')
wr('about/index.html', a2)

# ③ contact (about 틀 재사용)
c = set_main(a2, CONTACT)
c = c.replace('<title>소개 | 셀러 계산기</title>', '<title>문의·오류 제보 | 셀러 계산기</title>')
c = c.replace('소개 | 셀러 계산기"', '문의·오류 제보 | 셀러 계산기"')
c = c.replace('https://delocalc.com/about/', 'https://delocalc.com/contact/')
c = re.sub(r'content="셀러 계산기는 누가[^"]*"', 'content="셀러 계산기 오류 제보·문의 방법 — 보내는 곳, 적어 주시면 좋은 것, 답변 절차"', c)
c = c.replace('"name":"소개","item":"https://delocalc.com/contact/"', '"name":"문의","item":"https://delocalc.com/contact/"')
wr('contact/index.html', c)

# ③ 모든 쪽 아래 '문의' 링크
for f in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
    if '/build-src/' in f: continue
    s = open(f, encoding='utf-8').read()
    s2 = s.replace('<a href="/about/#contact">문의</a>', '<a href="/contact/">문의</a>')
    if s2 != s: open(f, 'w', encoding='utf-8').write(s2)

# ④ quiz noindex
q = rd('quiz/index.html')
if 'name="robots"' not in q:
    q = q.replace('<link rel="canonical"', '<meta name="robots" content="noindex,follow">\n<link rel="canonical"', 1)
wr('quiz/index.html', q)

# sitemap: quiz 빼고 contact 넣기
sm = rd('sitemap.xml')
sm = re.sub(r'<url><loc>https://delocalc.com/quiz/</loc>.*?</url>\n?', '', sm)
if '/contact/</loc>' not in sm:
    sm = sm.replace('<url><loc>https://delocalc.com/privacy/</loc>', '<url><loc>https://delocalc.com/contact/</loc><lastmod>2026-12-21</lastmod></url>\n<url><loc>https://delocalc.com/privacy/</loc>', 1)
    if '/contact/</loc>' not in sm: sys.exit('stop: sitemap anchor')
sm = re.sub(r'(<url><loc>https://delocalc.com/about/</loc><lastmod>)[^<]*', r'\g<1>2026-12-21', sm)
wr('sitemap.xml', sm)
