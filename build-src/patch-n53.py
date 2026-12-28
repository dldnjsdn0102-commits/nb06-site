#!/usr/bin/env python3
# patch-n53 — 관점 ⑨ 해설 최신성(n45·n52와 같은 종류): 계산기에 이미 있는 기능을 '없다/넣지 않았다'고 말하던 해설 2곳
#  ① severance-quit-month: '통상임금으로 계산하는 규정은 계산기에 없습니다' — e3부터 퇴직금 계산기에 '1일 통상임금 · 선택' 칸
#  ② loan-repayment-methods: '변동금리·거치기간·… 넣지 않았습니다' — n39부터 대출 상환 계산기에 거치 기간·만기일시. 이 글의 표 기준임을 밝히고 계산기 안내
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
n = 0
R = {
 'severance-quit-month': ('1일 평균임금이 통상임금보다 낮으면 통상임금으로 계산하는 규정은 계산기에 없습니다. 고용노동부 퇴직금 계산기로 한 번 더 확인하세요.',
   "1일 평균임금이 통상임금보다 낮으면 통상임금으로 계산합니다(근로기준법 제2조제2항). 퇴직금 계산기의 '1일 통상임금 · 선택' 칸에 넣으면 큰 쪽으로 계산하고, 고용노동부 퇴직금 계산기로 한 번 더 확인하면 좋습니다."),
 'loan-repayment-methods': ('변동금리·거치기간·중도상환수수료·실제 상환일 차이는 넣지 않았습니다.',
   '이 글의 표에는 변동금리·거치기간·중도상환수수료·실제 상환일 차이를 넣지 않았습니다. 거치 기간과 만기일시 상환은 <a href="/calc/loan-payment/">대출 상환 계산기</a>에서 계산할 수 있습니다.'),
}
for g, (old, new) in R.items():
    p = os.path.join(root, 'guide', g, 'index.html'); s = open(p, encoding='utf-8').read()
    if new in s: continue
    assert s.count(old) == 1, g; s = s.replace(old, new); open(p, 'w', encoding='utf-8').write(s); n += 1
print('바뀐 곳', n)
