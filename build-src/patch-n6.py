#!/usr/bin/env python3
# patch-n6 — 관점 ⑨ 해설 최신성 + ① 출처 재확인: 토스쇼핑 (계산기고도화방 2026-12-23 17시)
# 재확인(12/23): 판매자 가이드 정산 shopping-docs.toss.im/shopping-operations/order/settlement — 판매 수수료 기본 8% VAT 별도, 2026-01-19 결제분부터 '판매가 − 셀러 부담 쿠폰' 기준,
#   배송비엔 결제 수수료만, 구매확정 D+2영업일 → 사이트 값과 같음.
# 입점 안내 toss.im/business/shopping(12/22 사본) — '광고로 판매된 상품은 판매 수수료 면제' 문구는 있으나 '첫 입점 30일 판매 수수료 0원' 문구(12/10 확인)는 찾지 못함.
#   → 확정값처럼 쓰지 않도록 첫 30일 해설에 확인 안내 상자, 쿠폰 해설·계산기 안내 문장을 '판매자센터에서 확인'으로. 제목·주소 변경은 다음 차례(카드).
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
def ed(rel, pairs):
    p = os.path.join(root, rel); s = open(p, encoding='utf-8').read()
    if 'n6-toss' in s or '첫 입점 기간 면제는 판매자센터' in s: return
    for o, n in pairs:
        assert s.count(o) == 1, (rel, o[:40]); s = s.replace(o, n)
    open(p, 'w', encoding='utf-8').write(s)
ed('guide/toss-shopping-first-30-days/index.html', [
  ('<span class="badge">작성·확인 2026-12-11</span>', '<span class="badge">작성·확인 2026-12-11 · 재확인 2026-12-23</span><div class="note" data-k="n6-toss"><b>먼저 확인하세요.</b> 2026-12-22 토스쇼핑 입점 안내 페이지에서 \'첫 입점 30일 판매 수수료 0원\' 문구를 다시 찾지 못했습니다(\'광고로 판매된 상품은 판매 수수료 면제\' 문구는 있습니다). 혜택이 끝났거나 조건이 바뀌었을 수 있으니, 아래 표는 판매자센터에서 내 계정에 면제가 적용되는지 확인한 뒤에 쓰세요. 판매 수수료 8%(부가세 별도)는 판매자 가이드에서 12/23 다시 확인했습니다.</div>'),
  ('toss.im/business/shopping(첫 입점 30일 판매 수수료 0원, 광고 등록 상품 면제). 확인 2026-12-10, 기준일 2026-12-11.', 'toss.im/business/shopping(광고로 판매된 상품 판매 수수료 면제 — 2026-12-22 확인. 첫 입점 30일 0원 문구는 2026-12-10에 확인했으나 12-22에는 찾지 못함). 판매자 가이드 재확인 2026-12-23.')])
ed('guide/toss-shopping-coupon-fee/index.html', [
  ('<li>첫 입점 30일은 판매 수수료 0원입니다(<a href="/guide/toss-shopping-first-30-days/">토스쇼핑 첫 30일 수수료 0원</a>).</li>',
   '<li data-k="n6-toss">광고로 판매된 상품은 판매 수수료가 면제됩니다. 첫 입점 기간 면제는 12/22 입점 안내에서 문구를 찾지 못해 판매자센터에서 적용 여부를 확인하세요(<a href="/guide/toss-shopping-first-30-days/">첫 30일 면제 계산 예시</a>).</li>')])
ed('app/index.html', [('첫 입점 30일·광고 등록 상품은 판매 수수료 면제. 출처 ', '광고로 판매된 상품은 판매 수수료 면제(첫 입점 기간 면제는 판매자센터에서 확인). 출처 ')])
sm = os.path.join(root, 'sitemap.xml'); m = open(sm, encoding='utf-8').read()
for rel in ('toss-shopping-first-30-days', 'toss-shopping-coupon-fee'):
    m = re.sub(r'(<loc>https://delocalc.com/guide/'+rel+r'/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-23', m)
open(sm, 'w', encoding='utf-8').write(m)
print('n6 ok')
