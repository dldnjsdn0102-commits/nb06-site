#!/usr/bin/env python3
# NB06 patch-w23 (12/22 18:5x): 관점 ⑦ 검색 + ⑨ 해설 최신성 — 3.3% 계산기·해설의 '검색에 보이는 글'(제목·설명·og·JSON-LD·첫 줄·카드)에 2027년 2.2% 반영.
#  - 배경: patch-w22가 본문·FAQ·버튼은 법률 제22151호(2026-12-22 공포, 2027-01-01 이후 지급분 2%)로 바꿨지만,
#    검색 결과·공유 미리보기·다른 쪽 카드에 뜨는 제목/설명은 여전히 '3.3% · 96만 7천 원'만 말함 → 1월부터 '프리랜서 2.2%' 검색에 맞지 않음.
#  - 계산 결과 변경 없음(글자만). 2.2% 숫자: 100만 원 → 소득세 20,000 + 지방 2,000 = 22,000원, 실지급 978,000원(Calc.wht와 시험으로 대조).
#  - 홈 검색 별칭에 '2.2 인적용역 2027 원천징수' 추가, sitemap lastmod 2026-12-22.
# 사용: python3 patch-w23.py <site_root>   (w22 뒤. 두 번 실행해도 같음)
import sys, pathlib, re
root = pathlib.Path(sys.argv[1])

G_OLD_T = '프리랜서 3.3% 계산법 — 100만 원 주면 얼마 들어가나'
G_NEW_T = '프리랜서 3.3% 계산법(2027년 2.2%) — 100만 원 주면 얼마 들어가나'
G_OLD_D = '외주비 100만 원이면 소득세 3만 원 + 지방소득세 3천 원을 떼고 96만 7천 원을 보냅니다. 실수령 100만 원을 맞추려면 세전 1,034,125원.'
G_NEW_D = ('외주비 100만 원이면 2026년 지급분은 3.3%(3만 3천 원)를 떼고 96만 7천 원, 2027년 1월 1일 이후 지급분은 2.2%(2만 2천 원)를 떼고 97만 8천 원을 보냅니다. '
           '실수령 100만 원을 맞추려면 세전 1,034,125원(3.3%)·1,022,493원(2.2%).')
C_OLD_T = '프리랜서 3.3% 원천징수 계산기'
C_NEW_TITLE = '프리랜서 3.3% 원천징수 계산기 — 2027년 2.2% 반영'
C_OLD_D = '외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액. 예: 실수령 1,000,000원이 되려면 세전 1,034,125원. 공식 출처 기준, 무료, 입력값 저장 안 함.'
C_NEW_D = ('외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액. 2026년 지급분 3.3%, 2027년 1월 1일 이후 지급분 2.2%(법률 제22151호) 둘 다 계산. '
           '예: 100만 원 → 967,000원 / 978,000원. 무료, 입력값 저장 안 함.')
C_OLD_L = '외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액'
C_NEW_L = '외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액 — 2027년 1월 1일 지급분부터 2.2%'

def rd(p): return (root / p).read_text(encoding='utf-8')
def wr(p, t): (root / p).write_text(t, encoding='utf-8')

def rep(t, old, new, rel, need=True):
    if new in t and old not in t.replace(new, ''):
        return t
    n = t.count(old)
    assert n or not need, (rel, old[:40])
    return t.replace(old, new)

changed = []
# 1) 해설 쪽
p = 'guide/withholding-3-3-calculation/index.html'; t = rd(p); o = t
t = rep(t, G_OLD_D, G_NEW_D, p)
t = t.replace(G_OLD_T, G_NEW_T) if G_NEW_T not in t else t
t = t.replace('"dateModified":"2026-12-10"', '"dateModified":"2026-12-22"')
t = t.replace('작성·확인 2026-12-10', '작성 2026-12-10 · 확인 2026-12-22')
t = rep(t, '소득세 = 지급액 × 3%,', '소득세 = 지급액 × 3%(2027년 1월 1일 이후 지급분은 2%),', p)
OLDA = '<b>100만 원 → 967,000원 입금</b>.</p>'
NEWA = '<b>100만 원 → 967,000원 입금</b>(2027년 1월 1일 이후 지급분은 978,000원).</p>'
if NEWA not in t:
    t = rep(t, OLDA, NEWA, p)
OLDF = '실수령→세전(근사): =ROUND(실수령/(1-3.3%),0)'
NEWF = OLDF + '\n2027년 지급분 소득세: =ROUNDDOWN(세전금액*2%,0)'
if NEWF not in t:
    t = rep(t, OLDF, NEWF, p)
OLDR = '200만 원이면 2,068,251원입니다.</p>'
NEWR = '200만 원이면 2,068,251원입니다. 2027년 지급분(2.2%)은 100만 원에 세전 <b>1,022,493원</b>, 200만 원에 2,044,988원입니다.</p>'
if NEWR not in t:
    t = rep(t, OLDR, NEWR, p)
if t != o: wr(p, t); changed.append(p)

# 2) 계산기 쪽
p = 'calc/withholding-3-3/index.html'; t = rd(p); o = t
t = rep(t, C_OLD_D, C_NEW_D, p)
t = re.sub(r'<title>' + re.escape(C_OLD_T) + r' \|', '<title>' + C_NEW_TITLE + ' |', t)
t = re.sub(r'(og:title" content=")' + re.escape(C_OLD_T) + r' \|', lambda m: m.group(1) + C_NEW_TITLE + ' |', t)
t = t.replace('<p class="lead">' + C_OLD_L + '</p>', '<p class="lead">' + C_NEW_L + '</p>')
t = t.replace('"description":"' + C_OLD_L + '"', '"description":"' + C_NEW_L + '"')
if t != o: wr(p, t); changed.append(p)

# 3) 다른 쪽 카드(해설 제목·설명이 그대로 들어간 곳)
for f in sorted(root.glob('**/*.html')):
    rel = str(f.relative_to(root))
    if rel.startswith(('build-src', 'node_modules')): continue
    t = f.read_text(encoding='utf-8'); o = t
    t = t.replace('<b>' + G_OLD_T + '</b><span>' + G_OLD_D + '</span>', '<b>' + G_NEW_T + '</b><span>' + G_NEW_D + '</span>')
    if t != o: f.write_text(t, encoding='utf-8'); changed.append(rel)

# 4) 홈 검색 별칭
p = 'index.html'; t = rd(p); o = t
t = t.replace("'/calc/withholding-3-3/':'프리랜서 원천세 3.3 사업소득 외주'",
              "'/calc/withholding-3-3/':'프리랜서 원천세 3.3 사업소득 외주 2.2 인적용역 2027 원천징수'")
if t != o: wr(p, t); changed.append(p)

# 5) sitemap lastmod
p = 'sitemap.xml'; t = rd(p); o = t
for u in ('calc/withholding-3-3/', 'guide/withholding-3-3-calculation/'):
    t = re.sub(r'(<loc>https://delocalc\.com/' + re.escape(u) + r'</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-22', t)
if t != o: wr(p, t); changed.append(p)

print('changed', len(changed)); [print(' ', c) for c in changed]
