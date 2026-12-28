#!/usr/bin/env python3
# patch-n51 — 관점 ⑥ 사이트 안 이동: 새 계산기 '기한 후 신고 가산세'로 들어오는 해설이 which-calculator 1편뿐(계산기 중 가장 적음)
#   → 신고 기한과 바로 닿는 해설 2편(부가세 6개월 표·종합소득세 세율표)의 '바로 계산하기'에 카드 1장씩. 본문·숫자 변경 없음.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
CARD = '<a class="card" href="/calc/late-filing-penalty/"><b>기한 후 신고 가산세</b><span>{}</span></a>'
T = {
 'vat-half-year-table': ('<span>합계 ↔ 공급가·세액 나누기</span></a></div><h2>같이 읽을 해설</h2>', '1월 25일·7월 25일을 넘겼다면 무신고·납부지연 가산세와 감면'),
 'income-tax-brackets': ('<span>외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액</span></a></div><h2>같이 읽을 해설</h2>', '5월 31일을 넘겼다면 무신고·납부지연 가산세와 감면'),
}
n = 0
for g, (anchor, sub) in T.items():
    p = os.path.join(root, 'guide', g, 'index.html'); s = open(p, encoding='utf-8').read()
    if 'href="/calc/late-filing-penalty/"' in s: continue
    assert s.count(anchor) == 1, g
    s = s.replace(anchor, anchor.replace('</a></div><h2>', '</a>' + CARD.format(sub) + '</div><h2>')); open(p, 'w', encoding='utf-8').write(s); n += 1
print('바뀐 곳', n)
