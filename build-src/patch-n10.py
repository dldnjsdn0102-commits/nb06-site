#!/usr/bin/env python3
# patch-n10 — 관점 ① 요율 원문 재확인, 확인일만 갱신(계산 결과 변경 없음). 계산기고도화방 2026-12-23 18시대.
# 간이과세 기준 1억 400만 원(2024-07-01 시행): 12/23 세법 개정(법률 제22151호 등) 보도에 기준 변경 없음(13:20·16:15 기록과 같음).
# 최저임금 2027 시간급 10,700원·월 2,236,300원: 고용노동부 고시(taxnet·newsseoul '2027년도 적용 최저임금 시간급 10,700원', 12/23 검색 재확인).
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
n = 0
def ed(rel, o, nw):
    global n
    p = os.path.join(root, rel); s = open(p, encoding='utf-8').read()
    if nw in s: return
    assert s.count(o) == 1, (rel, o[:40], s.count(o)); open(p, 'w', encoding='utf-8').write(s.replace(o, nw)); n += 1
for rel in ('app/index.html', 'calc/simplified-vat/index.html'):
    ed(rel, '정책브리핑(국세청 발표 2024-06-18)</a> · 확인일 2026-12-09', '정책브리핑(국세청 발표 2024-06-18)</a> · 확인일 2026-12-23(2027 변경 없음)')
for rel in ('app/index.html', 'calc/wage/index.html'):
    ed(rel, '고용노동부 보도자료</a> · 확인일 2026-12-09', '고용노동부 보도자료</a> · 확인일 2026-12-23')
print('n10 바뀐 곳', n)
