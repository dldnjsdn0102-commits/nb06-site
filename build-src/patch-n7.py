#!/usr/bin/env python3
# patch-n7 — 카드 '[NB06] 고도화 요청 — 토스쇼핑 첫 입점 30일 판매 수수료 0원 해설' (계산기고도화방 2026-12-23 17시대)
# 원문 재확인(12/23): toss.im/business/shopping — '광고로 판매된 상품은 상품 판매 수수료가 면제돼요' 있음, 첫 30일·신규 입점 면제 문구 없음.
#   판매자 가이드 입점(shopping-docs.toss.im/onboarding)·정산(…/order/settlement) — 면제·프로모션 문구 없음(정산: 기본 8% VAT 별도).
#   → 사장 결정: 제목·설명·og·h1·JSON-LD·목록 카드 문구를 '광고 판매 면제' 기준으로. 주소는 유지(바꾸면 301 필요, 기존 색인 보존).
#   계산 결과(1,760원·176,000원·616,000원·정산 예정 금액) 변경 없음 — 면제 대상 이름만 바뀜.
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
OLD_T = '토스쇼핑 첫 입점 30일 판매 수수료 0원 — 얼마나 아낄까'
NEW_T = '토스쇼핑 판매 수수료 면제(광고 판매) 계산 — 1건에 얼마 아낄까'
OLD_D = '판매가 20,000원·고객 배송비 3,000원 주문 1건의 판매 수수료는 1,760원(8% + 부가세)입니다. 첫 30일에 100건을 팔면 176,000원을 아낍니다. 결제 수수료는 그대로 나갑니다.'
NEW_D = '토스쇼핑에서 광고로 판매된 상품은 판매 수수료(8%, 부가세 별도)가 면제됩니다. 판매가 20,000원·배송비 3,000원 주문 1건이면 1,760원, 100건이면 176,000원을 아낍니다. 결제 수수료는 그대로 나갑니다.'
def ed(rel, pairs, counts=None):
    p = os.path.join(root, rel)
    if not os.path.exists(p): print('skip', rel); return 0
    s = open(p, encoding='utf-8').read()
    if 'data-k="n7-toss"' in s or ('n7' in (counts or {}) and NEW_T in s and OLD_T not in s): return 0
    for o, n in pairs:
        c = s.count(o)
        want = (counts or {}).get(o, 1)
        assert c == want, (rel, o[:50], c, want)
        s = s.replace(o, n)
    open(p, 'w', encoding='utf-8').write(s); return 1
g = 'guide/toss-shopping-first-30-days/index.html'
OLD_NOTE = re.search(r'<div class="note" data-k="n6-toss">.*?</div>', open(os.path.join(root, g), encoding='utf-8').read(), re.S)
NEW_NOTE = ('<div class="note" data-k="n6-toss"><b>첫 입점 30일 0원은?</b> 2026-12-10에는 토스쇼핑 입점 안내에 있었지만, '
            '12-22·12-23에는 입점 안내와 판매자 가이드(입점·정산)에서 찾지 못했습니다. 지금 공식 안내에 있는 면제는 '
            '\'광고로 판매된 상품\'입니다. 입점 기간 면제가 내 계정에 있는지는 판매자센터에서 확인하세요.</div>')
n = 0
if OLD_NOTE:
    n += ed(g, [
      (OLD_T, NEW_T),
      (OLD_D, NEW_D),
      ('"dateModified":"2026-12-11"', '"dateModified":"2026-12-23"'),
      ('<p class="lead">' + NEW_D, '<p class="lead" data-k="n7-toss">' + NEW_D),
      (OLD_NOTE.group(0), NEW_NOTE),
      ('<p><b>한 줄 답</b>: 판매가 20,000원·고객 배송비 3,000원 주문 1건의 판매 수수료는 <b>1,760원</b>(8% + 부가세)입니다. 첫 30일에 100건을 팔면 <b>176,000원</b>, 판매가 35,000원 무료배송 200건이면 <b>616,000원</b>을 아낍니다. 결제 수수료는 면제 기간에도 그대로 나갑니다.</p>',
       '<p><b>한 줄 답</b>: 판매가 20,000원·고객 배송비 3,000원 주문 1건의 판매 수수료는 <b>1,760원</b>(8% + 부가세)입니다. 광고로 판매된 주문이 100건이면 <b>176,000원</b>, 판매가 35,000원 무료배송 200건이면 <b>616,000원</b>을 아낍니다. 결제 수수료는 면제 주문에도 그대로 나갑니다.</p>'),
      ('면제 기간은 판매 수수료 칸을 0으로 바꾸세요.', '면제 주문은 판매 수수료 칸을 0으로 바꾸세요.'),
      ('<td>첫 30일</td>', '<td>면제(광고 판매)</td>'),
      ('<ul><li>면제 30일은 \'첫 입점\' 기준입니다. 상품·리뷰가 준비된 뒤 입점해야 30일을 판매로 채울 수 있습니다.</li><li>광고 등록 상품도 판매 수수료가 면제됩니다. 광고비를 쓸지 볼 때 아낀 판매 수수료(1건 1,760원 등)를 광고 효과에 더해 계산하세요.</li></ul>',
       '<ul><li>광고비를 쓸지 볼 때 아낀 판매 수수료를 광고 효과에 더해 계산하세요. 예: 2만 원 상품 주문 1건에 광고비 3,000원이 들었다면 판매 수수료 1,760원이 빠지지 않으므로 실제 추가 부담은 1,240원입니다.</li><li>광고로 판매된 것으로 인정되는 조건(광고를 보고 들어온 뒤 며칠 안 구매 등)은 판매자센터 광고 정책에서 확인하세요.</li><li>광고 없이 팔린 주문은 평소처럼 8%(부가세 별도)가 빠집니다.</li></ul>'),
      ('toss.im/business/shopping(광고로 판매된 상품 판매 수수료 면제 — 2026-12-22 확인. 첫 입점 30일 0원 문구는 2026-12-10에 확인했으나 12-22에는 찾지 못함). 판매자 가이드 재확인 2026-12-23.',
       'toss.im/business/shopping(광고로 판매된 상품 판매 수수료 면제 — 2026-12-22·12-23 확인). 첫 입점 30일 0원 문구는 2026-12-10에 확인했으나 12-22·12-23 입점 안내·판매자 가이드 입점(shopping-docs.toss.im/onboarding)·정산 쪽에서 찾지 못함.'),
    ], {OLD_T: 5, OLD_D: 4, '<td>첫 30일</td>': 2})
for rel in ('calc/market-fee/index.html', 'calc/index.html'):
    n += ed(rel, [('>' + OLD_T + '</a>', '>' + NEW_T + '</a>')], {'n7': 0})
n += ed('guide/index.html', [('<b>' + OLD_T + '</b><span>' + OLD_D + '</span>', '<b>' + NEW_T + '</b><span>' + NEW_D + '</span>')], {'n7': 0})
n += ed('guide/toss-shopping-coupon-fee/index.html', [('>첫 30일 면제 계산 예시</a>', '>판매 수수료 면제 계산 예시</a>')], {'n7': 0}) if '>첫 30일 면제 계산 예시</a>' in open(os.path.join(root, 'guide/toss-shopping-coupon-fee/index.html'), encoding='utf-8').read() else 0
sm = os.path.join(root, 'sitemap.xml'); m = open(sm, encoding='utf-8').read()
m2 = re.sub(r'(<loc>https://delocalc.com/guide/toss-shopping-first-30-days/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-23', m)
if m2 != m: open(sm, 'w', encoding='utf-8').write(m2)
gp = os.path.join(root, g); gs = open(gp, encoding='utf-8').read()
if 'data-k="n7-toss"' in gs and gs.count('<th>기간</th>') == 1:
    open(gp, 'w', encoding='utf-8').write(gs.replace('<th>기간</th>', '<th>구분</th>')); n += 1
print('n7 바뀐 파일', n)
