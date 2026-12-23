#!/usr/bin/env python3
"""patch-n24: 관점 ⑥ 다음에 쓸 계산기 연결 — '같이 쓰는 계산기'를 같은 분류 앞 3개(site-build.js 268행 규칙)에서
 이어서 쓰는 순서 기준으로 다시 짬.
 왜: 12/24 내부 링크 집계에서 다른 계산기 쪽 '같이 쓰는 계산기'로 한 번도 안 걸린 계산기가 5개
 (카드 수수료·마켓 두 곳 비교·남길 금액 판매가·용량당 단가·택배 부피무게), 1번만 걸린 것이 5개(원가 인상·원가율·대출 상환·재고회전·기타소득 8.8%).
 또 대출 상환 → ROAS, 택배 부피무게·용량당 단가 → 반품률·발주점처럼 이어서 쓸 일이 적은 짝이 있었음.
 바꾸는 것: calc/<이름>/index.html 의 '같이 쓰는 계산기' 카드 목록만(카드 글은 홈 index.html 카드와 같은 글). 계산식·본문 변경 0.
사용: python3 build-src/patch-n24.py <사이트 루트>  (표시 <!--n24-->, 두 번째 실행 '바뀐 파일 0')."""
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
home = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
CARD = {m[0]: (m[1], m[2]) for m in re.findall(r'href="/calc/([a-z0-9-]+)/"><b>([^<]*)</b><span>([^<]*)</span>', home)}

# 각 계산기 → 같이 쓰는 계산기(이어서 쓰는 순서). 여기 없는 계산기는 그대로 둠.
REL = {
 'margin':        ['market-fee', 'supply-price', 'discount', 'target-price', 'cost-ratio'],
 'market-fee':    ['margin', 'market-compare', 'supply-price', 'discount'],
 'market-compare':['market-fee', 'margin', 'target-price'],
 'target-price':  ['margin', 'cost-ratio', 'cost-increase', 'market-fee', 'market-compare'],
 'cost-ratio':    ['margin', 'target-price', 'cost-increase', 'unit-price'],
 'cost-increase': ['margin', 'cost-ratio', 'target-price', 'market-fee'],
 'discount':      ['margin', 'market-fee', 'target-price', 'supply-price'],
 'supply-price':  ['margin', 'market-fee', 'discount', 'cost-ratio'],
 'bundle-cost':   ['return-rate', 'volume-weight', 'unit-price', 'reorder', 'inventory-turnover'],
 'return-rate':   ['bundle-cost', 'volume-weight', 'margin', 'reorder'],
 'unit-price':    ['bundle-cost', 'cost-ratio', 'margin'],
 'volume-weight': ['bundle-cost', 'margin', 'market-fee', 'return-rate'],
 'daily-worker-tax':['wage', 'withholding-3-3', 'other-income', 'four-insurance'],
 'break-even':    ['roas', 'sales-target', 'loan-payment', 'ad-click'],
 'loan-payment':  ['break-even', 'card-fee', 'income-tax'],
 'card-fee':      ['vat-payable', 'simplified-vat', 'break-even', 'loan-payment'],
 'vat-payable':   ['vat', 'simplified-vat', 'card-fee', 'import-cost'],
 'simplified-vat':['vat', 'vat-payable', 'card-fee', 'import-cost'],
}
changed = 0
for slug, lst in REL.items():
    p = os.path.join(root, 'calc', slug, 'index.html')
    h = open(p, encoding='utf-8').read()
    head = '<h2>같이 쓰는 계산기</h2><div class="grid">'
    i = h.find(head); assert i >= 0, slug + ' 같이 쓰는 계산기 없음'
    j = h.find('</div>', i); assert j > i
    for s in lst:
        assert s in CARD and s != slug, slug + ' → ' + s
        assert os.path.exists(os.path.join(root, 'calc', s, 'index.html')), s
    body = '<!--n24-->' + ''.join(f'<a class="card" href="/calc/{s}/"><b>{CARD[s][0]}</b><span>{CARD[s][1]}</span></a>' for s in lst)
    old = h[i + len(head):j]
    if old == body:
        continue
    h = h[:i + len(head)] + body + h[j:]
    open(p, 'w', encoding='utf-8').write(h)
    changed += 1
print(f'n24: 바뀐 파일 {changed}')
