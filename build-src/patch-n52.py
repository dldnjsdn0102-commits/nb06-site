#!/usr/bin/env python3
# patch-n52 — 관점 ⑤ 결과 설명(엑셀 식·계산 근거 펼쳐 보기): 화면 결과와 엑셀 식이 어긋나던 2곳
#  ① 3.3% 원천징수: '실지급액→세전(근사)' 식에 부동소수 찌꺼기 '1-3.3000000000000003%'(2027 2%면 '2.2000000000000002%')가 그대로 보임
#     → 소수 첫째 자리로(3.3%·2.2%). 계산식 변경 0.
#  ② 퇴직금: 평균임금 산정 기간 식 '퇴직일-EDATE(퇴직일,-3)'은 월말 퇴직(5/31)에 2/28부터 92일로 세어, n5에서 바로잡은
#     계산기 결과(3/1~5/30 91일, 민법 제160조③ 역산)와 달랐음 → 3개월 전 같은 날이 없으면 다음 달 1일부터 세는 식으로.
#     (5/31 → 91일, 5/30 → 90일, 12/31 → 91일, 3/15 → 기존과 같음)
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'app', 'index.html'); s = open(p, encoding='utf-8').read(); n = 0
R = [
 ("=ROUND(실지급액/(1-'+(+st.w3r*1.1)+'%),0)", "=ROUND(실지급액/(1-'+(Math.round(st.w3r*11)/10)+'%),0)"),
 ("1일 평균임금: =(3개월임금+상여금*3/12+연차수당*3/12)/(퇴직일-EDATE(퇴직일,-3))",
  "산정 시작일: =IF(DAY(EDATE(퇴직일,-3))<DAY(퇴직일),EDATE(퇴직일,-3)+1,EDATE(퇴직일,-3))   ← 3개월 전 같은 날이 없으면 다음 달 1일\\n1일 평균임금: =(3개월임금+상여금*3/12+연차수당*3/12)/(퇴직일-산정시작일)"),
]
for old, new in R:
    if new in s: continue
    assert s.count(old) == 1, old; s = s.replace(old, new); n += 1
open(p, 'w', encoding='utf-8').write(s)
# ③ 해설 '퇴직금 계산법'(severance-pay-formula): 같은 엑셀 식 + '통상임금으로 계산(계산기에는 없음)' — e3부터 계산기에 '1일 통상임금 · 선택' 칸 있음(⑨ 최신성)
g = os.path.join(root, 'guide', 'severance-pay-formula', 'index.html')
if os.path.exists(g):
    t = open(g, encoding='utf-8').read()
    G = [
     ('<pre><code>1일 평균임금: =(3개월임금+상여금*3/12+연차수당*3/12)/(퇴직일-EDATE(퇴직일,-3))\n',
      '<pre><code>산정 시작일: =IF(DAY(EDATE(퇴직일,-3))&lt;DAY(퇴직일),EDATE(퇴직일,-3)+1,EDATE(퇴직일,-3))\n1일 평균임금: =(3개월임금+상여금*3/12+연차수당*3/12)/(퇴직일-산정시작일)\n'),
     ('1일 평균임금이 통상임금보다 낮으면 통상임금으로 계산합니다(계산기에는 없음).',
      '1일 평균임금이 통상임금보다 낮으면 통상임금으로 계산합니다(근로기준법 제2조제2항, 계산기의 \'1일 통상임금 · 선택\' 칸에 넣으면 큰 쪽으로 계산).'),
    ]
    for old, new in G:
        if new in t: continue
        assert t.count(old) == 1, old; t = t.replace(old, new); n += 1
    open(g, 'w', encoding='utf-8').write(t)
print('바뀐 곳', n)
