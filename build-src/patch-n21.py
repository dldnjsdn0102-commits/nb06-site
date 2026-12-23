#!/usr/bin/env python3
"""patch-n21: 관점 ① 연차 출처 — 정책브리핑 쪽엔 1년 미만 1일·15일만 있고 '매 2년 1일 가산·25일 한도'(제60조제4항) 원문이 없어
 그 원문이 실린 법제처 법령해석례(law.go.kr expcSeq=343273)를 출처에 추가, 확인일 2026-12-23. 계산식 변경 0.
사용: python3 build-src/patch-n21.py <사이트 루트> (두 번째 실행은 바뀌는 것 없음)."""
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
OLD = '<a href="https://moleg.go.kr/lawinfo/nwLwAnInfo.mo?cs_seq=439730" target="_blank" rel="noopener">법제처 법령해석</a> · 확인일 2026-12-10'
NEW = '<a href="https://moleg.go.kr/lawinfo/nwLwAnInfo.mo?cs_seq=439730" target="_blank" rel="noopener">법제처 법령해석</a>, <a href="https://www.law.go.kr/expcInfoP.do?expcSeq=343273" target="_blank" rel="noopener">법제처 법령해석(제60조제4항 가산휴가)</a> · 확인일 2026-12-23'
for path in ['app/index.html', 'calc/annual-leave/index.html']:
    p = os.path.join(root, path); s = open(p, encoding='utf-8').read()
    if NEW in s: continue
    assert s.count(OLD) == 1, (path, s.count(OLD)); open(p, 'w', encoding='utf-8').write(s.replace(OLD, NEW)); print(path)
