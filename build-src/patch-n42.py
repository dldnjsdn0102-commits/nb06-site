#!/usr/bin/env python3
# NB06 patch-n42 (12/28 17:2x): 관점 ① 요율·출처 원문 — 부가세 납부액 계산기(vat-payable, app 탭 vdue)는 부가세율 10%(1/11)로 계산하는데
#   계산기 쪽 '기준과 출처'가 '이 계산기는 법정 요율이 없는 계산이라 입력한 값으로만 계산합니다'(빌드 기본 문장)로 나가고,
#   app 탭에는 출처 줄이 아예 없던 것 → 법 조문·신고 기한·넣지 않은 것·확인일을 적은 출처 줄.
#   조문 확인(2026-12-28, 한국법제연구원 국문 법령 원문 대조): 제30조 '세율은 10퍼센트', 제37조② 납부세액 = 매출세액 − 매입세액,
#   제48조③ 개인 예정고지 직전 과세기간 납부세액의 50%, 제49조① 과세기간 끝난 후 25일 이내 확정신고·납부.
#   계산식 변경 0(글자만). 사용: python3 build-src/patch-n42.py <site_root>  (두 번 실행해도 같음)
import sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
changed = []

SRC = ('일반과세자 부가가치세율 10%(부가가치세법 제30조) — 부가세 포함 금액의 1/11이 세액 · 납부세액 = 매출세액 − 매입세액(제37조, '
       '공제하는 매입세액 제38조·공제하지 않는 매입세액 제39조) · 확정신고·납부는 과세기간이 끝난 뒤 25일까지(제49조 — 개인 일반과세자는 7월 25일·다음 해 1월 25일), '
       '개인은 4월·10월에 직전 기 납부세액의 50%를 예정고지(제48조제3항) · 신용카드 매출전표 발행세액공제·예정고지로 낸 세액·가산세는 넣지 않음 · '
       '출처 <a href="https://www.law.go.kr/법령/부가가치세법/제37조" target="_blank" rel="noopener">국가법령정보센터(부가가치세법 제37조)</a> · 확인일 2026-12-28')

def edit(rel, old, new):
    p = root / rel; t = p.read_text(encoding='utf-8')
    if new in t: return
    assert t.count(old) == 1, (rel, t.count(old))
    p.write_text(t.replace(old, new), encoding='utf-8'); changed.append(rel)

edit('app/index.html',
     '<div class="rows" id="y_rows"></div>\n<button class="copy" data-copy="y">',
     '<div class="rows" id="y_rows"></div>\n<div class="src">' + SRC + '</div>\n<button class="copy" data-copy="y">')

GEN = ('<h2>기준과 출처</h2><p class="srcline">이 계산기는 법정 요율이 없는 계산이라 입력한 값으로만 계산합니다. 마켓 수수료처럼 판매자마다 다른 값은 내 판매자 화면의 요율을 직접 넣으세요. '
       '공식 출처 목록은 <a href="/sources/">기준·출처</a>에 있습니다.</p>')
NEW = '<h2>기준과 출처</h2><p class="srcline">' + SRC + '. 공식 출처 목록은 <a href="/sources/">기준·출처</a>에 있습니다.</p>'
edit('calc/vat-payable/index.html', GEN, NEW)
# /sources/ 표에 같은 출처 한 줄(test-n25: 화면 확인일 = 표 확인일)
ROW = ('<div class="src"><b>부가세 납부세액 = 매출세액 − 매입세액 · 확정신고·납부 과세기간 끝난 뒤 25일 · 개인 예정고지 직전 기 50%</b>'
       '<span>부가가치세법 제37조·제48조제3항·제49조 · 국가법령정보센터 · 확인일 2026-12-28</span>'
       '<a href="https://www.law.go.kr/법령/부가가치세법/제37조" rel="nofollow noopener" target="_blank">www.law.go.kr/법령/부가가치세법/제37조</a></div>')
p = root / 'sources/index.html'; t = p.read_text(encoding='utf-8')
if ROW not in t:
    i = t.find('<div class="src"><b>부가가치세 일반세율 10%</b>'); assert i > 0
    j = t.find('</div>', i) + len('</div>')
    t = t[:j] + '\n' + ROW + t[j:]; p.write_text(t, encoding='utf-8'); changed.append('sources/index.html')

print('changed', len(changed), changed)
