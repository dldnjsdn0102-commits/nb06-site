#!/usr/bin/env python3
# NB06 patch-n45 (12/28 18:5x): 관점 ⑩ 경쟁 비교 중 찾은 것(⑤ 결과 설명) — 계산기 아래 '계산 가정'(#a5note, 지금 탭 문장 + '모든 계산기의 계산 가정 보기')이
#   이미 들어간 기능을 '넣지 않았다'고 말하던 2곳:
#   ① 퇴직금: '평균임금이 통상임금보다 낮을 때 통상임금으로 바꾸는 규정 … 넣지 않았습니다' — 그런데 e3부터 '1일 통상임금' 칸이 있고 Calc.sev가 더 큰 쪽으로 계산함
#   ② 대출 상환: '중도상환수수료·거치기간은 넣지 않았습니다' — n39부터 '거치 기간(개월)' 칸·만기일시 있음
#   계산식 변경 0(글자만). 사용: python3 build-src/patch-n45.py <site_root>  (두 번 실행해도 같음)
import sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
p = root / 'app/index.html'; t = p.read_text(encoding='utf-8'); o = t
R = [
 ('<span data-t="sev">퇴직금 탭은 1일 평균임금이 통상임금보다 낮을 때 통상임금으로 바꾸는 규정, 퇴직소득세, 퇴직연금(DB·DC) 차이는 넣지 않았습니다 — 고용노동부 퇴직금 계산기로 한 번 더 확인하세요.</span>',
  '<span data-t="sev">퇴직금 탭은 1일 평균임금이 통상임금보다 낮으면 \'1일 통상임금\' 칸에 넣은 금액으로 계산합니다(칸이 0이면 평균임금만 씀). 퇴직소득세, 퇴직연금(DB·DC) 차이는 넣지 않았습니다 — 고용노동부 퇴직금 계산기로 한 번 더 확인하세요.</span>'),
 ('<span data-t="loan">대출 상환 탭은 매달 같은 금리를 가정한 단순 계산이며 중도상환수수료·거치기간은 넣지 않았습니다.</span>',
  '<span data-t="loan">대출 상환 탭은 매달 같은 금리를 가정한 단순 계산입니다. 거치 기간은 그동안 이자만 내고 남은 기간에 고른 방식으로 갚는다고 보며, 금리 변동·중도상환수수료·대출 부대비용은 넣지 않았습니다.</span>'),
]
for a, b in R:
    if b in t: continue
    assert t.count(a) == 1, a[:40]
    t = t.replace(a, b)
if t != o: p.write_text(t, encoding='utf-8'); print('changed app/index.html')
else: print('no change')
