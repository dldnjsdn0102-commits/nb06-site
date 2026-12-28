#!/usr/bin/env python3
# patch-n49 — 관점 ⑬ 전문성·신뢰: '고친 기록' 쪽(/updates/) 새로 — 소개 쪽이 "숫자가 바뀐 경우에는 무엇이 왜 바뀌었는지 해설에 남깁니다"라고
#   약속하는데 실제로 모아 볼 곳이 없었음(해설 101편 어디에도 고친 기록 없음). 계산 결과·안내가 바뀐 주요 수정 16건(12/23~12/28 git 기록)을
#   날짜·계산기·무엇이 왜·근거로 정리. 소개 문장·기준·출처 쪽 안내에서 연결, sitemap 1줄. 광고 태그 자리는 다른 쪽과 같은 주석.
# 사용: python3 build-src/patch-n49.py <사이트 폴더>   (여러 번 돌려도 같음)
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(root, *a)
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
changed = 0
def once(s, marker, old, new, what):
    global changed
    if marker in s: return s
    assert s.count(old) == 1, f'{what}: 기준 문자열 {s.count(old)}개'
    changed += 1
    return s.replace(old, new)

TITLE = '고친 기록'
DESC = '셀러 계산기에서 계산 결과나 안내가 바뀐 수정을 날짜순으로 모았습니다. 무엇이 왜 바뀌었는지와 근거 법령·공식 자료를 함께 적습니다.'
# (날짜, 계산기 이름, 주소, 결과가 바뀌었나, 무엇이 왜, 근거)
E = [
 ('2026-12-28', '퇴직금', '/calc/severance-pay/', '엑셀 식 바뀜',
  '‘결과 복사’·‘계산 근거’의 엑셀 식이 월말 퇴직(예: 5월 31일)에 평균임금 산정 기간을 92일로 세어, 계산기 결과(3월 1일~5월 30일 91일)와 달랐던 것을 맞췄습니다. 3.3% 원천징수 식에 3.3000000000000003%처럼 보이던 숫자도 3.3%로 고쳤습니다. 화면 결과는 같습니다.',
  '근로기준법 제2조제1항제6호, 민법 제160조'),
 ('2026-12-28', '기한 후 신고 가산세', '/calc/late-filing-penalty/', '결과 바뀜',
  '신고 기한이 달 말일(예: 성실신고확인대상자 6월 30일)이고 다음 달이 더 길 때, 감면 구간 마지막 날이 하루~사흘 짧게 나오던 것을 바로잡았습니다. 기간은 기한 다음 날부터 세므로 6월 30일 기한의 ‘1개월 이내’는 7월 31일까지입니다. 1월 25일·5월 31일 같은 흔한 기한은 결과가 같습니다.',
  '국세기본법 제4조·제48조제2항, 민법 제157조·제160조'),
 ('2026-12-28', '기한 후 신고 가산세', '/calc/late-filing-penalty/', '새 계산기',
  '부가세·종합소득세를 늦게 신고·납부했을 때 무신고가산세(기한 후 신고 감면 50·30·20%)와 납부지연가산세(하루 0.022%)를 계산하는 계산기를 새로 열었습니다.',
  '국세기본법 제47조의2·제47조의4·제48조, 시행령 제27조의4'),
 ('2026-12-28', '시급·월급', '/calc/wage/', '기능 추가',
  '받는 월급(세전, 연장·야간·휴일수당 뺀 금액)을 넣으면 시급으로 환산해 그해 최저임금과 비교하는 칸을 더했습니다. 시급 → 월급 계산식은 그대로입니다.',
  '최저임금법 시행령 제5조제1항제3호'),
 ('2026-12-28', '3.3% 원천징수', '/calc/withholding-3-3/', '안내 바뀜',
  '2027년 1월 1일 지급분부터 대부분 2.2%로 바뀌어 계산기 기본값이 자동으로 바뀌는데, 아래 ‘계산 방법·예시’는 3%만 말하던 것을 2026년 지급분·2027년 지급분으로 나눠 적었습니다.',
  '소득세법 제129조 개정(법률 제22151호, 2027-01-01 지급분부터)'),
 ('2026-12-28', '부가세 납부액', '/calc/vat-payable/', '안내 바뀜',
  '계산기 아래 ‘기준과 출처’가 ‘법정 요율이 없는 계산’으로 잘못 나가던 것을 부가세율 10%와 납부세액·신고 기한 조문으로 고쳤습니다. 계산 결과는 같습니다.',
  '부가가치세법 제30조·제37조·제48조제3항·제49조'),
 ('2026-12-28', '마진', '/calc/margin/', '안내 바뀜',
  '플랫폼 수수료율 기본 6%가 예시값이라는 말이 없어 그대로 믿기 쉬웠던 것 — 칸 설명과 결과 아래에 ‘예시값이니 내 요율로 바꾸세요’ 안내를 넣었습니다.',
  '각 마켓 판매자센터 요율'),
 ('2026-12-24', '대출 상환', '/calc/loan-payment/', '기능 추가',
  '갚는 방식에 ‘만기일시’와 ‘거치 기간’ 칸을 더했습니다. 기존 원리금균등·원금균등 결과는 같습니다.',
  '원리금균등·원금균등 상환 공식'),
 ('2026-12-24', '4대보험', '/calc/four-insurance/', '안내 바뀜',
  '2027년 1월 1일부터 고용보험 가입 기준이 근무시간(주 15시간·월 60시간)에서 월 보수로 바뀌는 점을 안내했습니다.',
  '고용보험법 제10조(법률 제21473호)'),
 ('2026-12-24', '연장·야간·휴일수당', '/calc/overtime-pay/', '안내 바뀜',
  '‘출퇴근 시각으로 채우기’에서 토요일(무급 휴무일)을 쉬는 날로 넣어 휴일 가산으로 과다 계산하기 쉬웠던 것 — 칸 안내와 자주 묻는 질문을 더했습니다.',
  '근로기준법 제55조·제56조, 고용노동부 설명자료'),
 ('2026-12-24', '연장·야간·휴일수당', '/calc/overtime-pay/', '새 계산기',
  '연장 50%·야간 50%·휴일(8시간 이내 50%, 초과 100%) 가산과 상시 4명 이하 적용 제외를 반영한 계산기를 새로 열었습니다.',
  '근로기준법 제11조·제53조·제56조'),
 ('2026-12-24', '간이과세 기준', '/calc/simplified-vat/', '안내 바뀜',
  '매출이 기준 금액 미만이어도 배제 업종이나 국세청이 정한 배제 지역이면 간이과세를 받을 수 없다는 안내를 더했습니다.',
  '부가가치세법 시행령 제109조, 정책브리핑 2026-04-21'),
 ('2026-12-23', '연차', '/calc/annual-leave/', '기능 추가',
  '입사일 기준 외에 회계연도(1월 1일) 기준으로 연차를 세는 선택을 더했습니다.',
  '근로기준법 제60조'),
 ('2026-12-23', '시급·월급', '/calc/wage/', '결과 바뀜',
  '‘2027년’을 골라도 시급 칸이 2026년 최저임금(10,320원) 그대로라 ‘최저임금보다 낮다’는 결과만 나오던 것 — 시급 칸이 다른 해 최저임금 그대로일 때는 고른 해 최저임금(10,700원)으로 바꿉니다. 직접 넣은 시급은 그대로 둡니다.',
  '고용노동부 최저임금 고시'),
 ('2026-12-23', '퇴직금', '/calc/severance-pay/', '결과 바뀜',
  '평균임금 산정 기간(퇴직일 이전 3개월)이 월말 퇴직일 때 잘못 잡혀(5월 31일 퇴직이면 89일) 1일 평균임금이 2% 안팎 높게 나오던 것을 바로잡았습니다(5월 31일 퇴직 → 3월 1일~5월 30일 91일). 다른 날짜는 결과가 같습니다.',
  '근로기준법 제2조제1항제6호, 민법 제160조'),
 ('2026-12-23', '4대보험', '/calc/four-insurance/', '요율 반영',
  '2027년 요율을 공식 발표로 다시 확인했습니다: 건강보험 7.19% 동결, 장기요양 건강보험료의 13.90%, 국민연금 10.0%.',
  '정책브리핑(보건복지부) 2026-09-08·10-30, 보건복지부 연금개혁 Q&A'),
]
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

src = rd(P('sources', 'index.html'))
head, rest = src.split('<main class="wrap">', 1)
foot = rest.split('</main>', 1)[1]
head = head.replace('<title>기준·출처 | 셀러 계산기</title>', f'<title>{TITLE} | 셀러 계산기</title>')
head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', head)
head = head.replace('https://delocalc.com/sources/', 'https://delocalc.com/updates/')
head = head.replace('<meta property="og:title" content="기준·출처 | 셀러 계산기">', f'<meta property="og:title" content="{TITLE} | 셀러 계산기">')
head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{DESC}">', head)
head = head.replace('"name":"기준·출처"', f'"name":"{TITLE}"')
assert head.count('updates/') == 3 and '기준·출처 |' not in head, 'head 바꾸기'
rows = '\n'.join(
    f'<div class="src"><b>{d} · <a href="{u}">{esc(n)}</a> · {k}</b><span>{esc(w)}</span><span>근거: {esc(g)}</span></div>'
    for d, n, u, k, w, g in E)
main = (f'<main class="wrap"><h1>{TITLE}</h1><!--n49--><p class="lead">계산 결과나 안내 문장이 바뀐 수정을 최근 것부터 적습니다. '
        '무엇이 왜 바뀌었는지와 근거를 함께 남기고, 요율·세율 출처와 확인일은 <a href="/sources/">기준·출처</a>에 따로 모아 둡니다. '
        '글자 다듬기·화면 배치처럼 결과와 상관없는 수정은 적지 않습니다.</p>\n'
        + rows +
        '\n<div class="note">계산 결과는 참고용이며, 실제 세액·정산은 신고 결과와 플랫폼 정산 내역이 우선합니다. 틀린 곳을 발견하시면 <a href="/contact/">문의</a>로 알려 주세요. 고친 뒤 이 쪽에 적습니다.</div></main>')
for d, n, u, *_ in E:
    assert os.path.exists(P(u.strip('/'), 'index.html')), u
out = head + main + foot
up = P('updates', 'index.html')
if not os.path.exists(up) or rd(up) != out:
    wr(up, out); changed += 1

ab = P('about', 'index.html'); a = rd(ab)
a = once(a, 'href="/updates/"', '무엇이 왜 바뀌었는지 해설에 남깁니다.',
         '무엇이 왜 바뀌었는지 <a href="/updates/">고친 기록</a>에 남깁니다.', '소개')
wr(ab, a)
sp = P('sources', 'index.html'); s = rd(sp)
s = once(s, 'href="/updates/"', '틀린 값을 발견하시면 <a href="/contact/">문의</a>로 알려 주세요.</div></main>',
         '틀린 값을 발견하시면 <a href="/contact/">문의</a>로 알려 주세요. 계산 결과가 바뀐 수정은 <a href="/updates/">고친 기록</a>에 모아 둡니다.</div></main>', '기준·출처')
wr(sp, s)
smp = P('sitemap.xml'); m = rd(smp)
m = once(m, '/updates/</loc>', '<url><loc>https://delocalc.com/sources/</loc><lastmod>2026-12-28</lastmod></url>',
         '<url><loc>https://delocalc.com/sources/</loc><lastmod>2026-12-28</lastmod></url>\n<url><loc>https://delocalc.com/updates/</loc><lastmod>2026-12-28</lastmod></url>', 'sitemap')
wr(smp, m)
print('바뀐 곳', changed)
