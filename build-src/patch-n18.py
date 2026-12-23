#!/usr/bin/env python3
"""patch-n18: 관점 ⑦·⑥ — n17로 생긴 부가세 '여러 금액 한 번에 나누기'를 계산기 쪽 자주 묻는 질문에 1개 추가(calc-content.js 원본 + calc/vat/index.html), sitemap lastmod.
사용: python3 build-src/patch-n18.py <사이트 루트> (두 번째 실행은 바뀌는 것 없음)."""
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
Q = '정산 내역 여러 줄을 한 번에 나눌 수 있나요?'
A = "네. 계산기의 '여러 금액 한 번에 나누기'를 펼치고 엑셀 금액 열을 그대로 붙여넣으면 줄마다 나눈 공급가액·부가세와 합계를 보여 줍니다. 건마다 원 미만을 처리하므로 모두 더해 한 번에 나눈 값과 몇 원 다를 수 있고, 세금계산서·영수증은 장마다 세액을 따로 적으니 건별 값과 맞춰 보세요. 건별 표는 복사해서 엑셀에 붙여넣을 수 있습니다."
n = 0
p = os.path.join(root, 'build-src', 'calc-content.js'); s = open(p, encoding='utf-8').read()
old = "['끝자리 1원 차이는 왜 생기나요?', '원 미만 처리(반올림·버림) 방식 차이 때문입니다. 세금계산서는 발행 시스템의 끝수 처리를 따르세요.']]"
if Q not in s:
    assert s.count(old) == 1
    s = s.replace(old, old[:-1] + ",\n      ['" + Q + "', '" + A.replace("'", "\\'") + "']]"); open(p, 'w', encoding='utf-8').write(s); n += 1; print('calc-content.js')
p = os.path.join(root, 'calc', 'vat', 'index.html'); s = open(p, encoding='utf-8').read()
old = '<div class="qa"><b>끝자리 1원 차이는 왜 생기나요?</b><p>원 미만 처리(반올림·버림) 방식 차이 때문입니다. 세금계산서는 발행 시스템의 끝수 처리를 따르세요.</p></div>'
if Q not in s:
    assert s.count(old) == 1
    s = s.replace(old, old + '<div class="qa"><b>' + Q + '</b><p>' + A + '</p></div>'); open(p, 'w', encoding='utf-8').write(s); n += 1; print('calc/vat')
sm = os.path.join(root, 'sitemap.xml'); s = open(sm, encoding='utf-8').read()
t = re.sub(r'(<loc>https://delocalc.com/calc/vat/</loc>\s*<lastmod>)[^<]*', r'\g<1>2026-12-23', s)
if t != s: open(sm, 'w', encoding='utf-8').write(t); print('sitemap')
print('files', n)
