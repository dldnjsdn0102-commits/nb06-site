#!/usr/bin/env python3
# patch-n8 — 관점 ① 요율 원문 재확인(계산기고도화방 2026-12-23 18시대). 계산 결과 변경 없음, 확인일만 갱신.
# 4대보험: 건강보험 2027 7.19% 동결(정책브리핑 newsId=156780681, 2026-09-08 건정심), 장기요양 2027 건강보험료의 13.90%(정책브리핑 newsId=148974757, 2026-10-30)
#   → 소득 대비 0.9994% = 7.19×0.139, 2026 0.9448% = 7.19×0.1314. 국민연금 기준소득월액 2026.7~ 41만~659만(한경비즈니스 2026-06-09). 9.5%·10.0%(연금개혁). 사이트 값 모두 같음.
# 카드 우대수수료율: 12/22 금융위 2026-08-11 하반기 선정 보도자료로 요율 변동 없음 재확인(patch-n1 /sources/ 반영) — 계산기 출처 줄 확인일이 12-09로 남아 있던 것 맞춤.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
n = 0
def ed(rel, o, nw):
    global n
    p = os.path.join(root, rel); s = open(p, encoding='utf-8').read()
    if nw in s: return
    assert s.count(o) == 1, (rel, o[:40], s.count(o)); open(p, 'w', encoding='utf-8').write(s.replace(o, nw)); n += 1
FI_O = 'rel="noopener">고용노동부</a> · 확인일 2026-12-10'
FI_N = 'rel="noopener">고용노동부</a> · 확인일 2026-12-23(2027 건강보험 동결·장기요양 13.90%·연금 상하한 659만/41만 재확인)'
CF_O = '금융위원회 보도자료(2025-02-13)</a> · 확인일 2026-12-09'
CF_N = '금융위원회 보도자료(2025-02-13)</a> · 확인일 2026-12-22(2026-08-11 하반기 선정 보도자료, 요율 변동 없음)'
for rel in ('app/index.html', 'calc/four-insurance/index.html'): ed(rel, FI_O, FI_N)
for rel in ('app/index.html', 'calc/card-fee/index.html'): ed(rel, CF_O, CF_N)
print('n8 바뀐 곳', n)
