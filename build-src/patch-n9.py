#!/usr/bin/env python3
# patch-n9 — 관점 ⑪ 처음 쓰는 사람(작년 중간에 시작한 셀러) — 간이과세 기준 계산기에 '작년에 장사한 개월 수' 칸.
# 근거: 부가가치세법 제61조제2항 — 직전 과세기간에 신규로 사업을 시작한 개인사업자는 사업 개시일~과세기간 종료일 공급대가를 12개월로 환산한 금액으로 판단,
#   1개월 미만의 끝수는 1개월(nepla.ai 법령 본문 12/23 확인). 해설 simplified-vat-threshold-2026엔 이미 '12개월로 환산' 문장이 있었으나 계산기엔 없었음.
# 기본값 12개월 → 기존 결과 그대로. 개월 수를 줄이면 판정 매출 = 입력 매출 ÷ 개월 × 12.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'app/index.html'); s = open(p, encoding='utf-8').read()
DONE = 'id="i_m"' in s
opts = '<option value="12">12개월 (1년 내내)</option>' + ''.join(f'<option value="{m}">{m}개월</option>' for m in range(11, 0, -1))
pairs = [
 ('<input id="i_y" inputmode="numeric" value="90,000,000">',
  '<input id="i_y" inputmode="numeric" value="90,000,000">\n<label for="i_m">작년에 장사한 개월 수<span class="hint">작년 중간에 시작했다면 시작한 달부터 12월까지(시작한 달도 한 달로 셉니다)</span></label><select id="i_m">' + opts + '</select>'),
 ("const ir=Calc.simple(N($('i_y').value),st.ik==='r');",
  "const im=Math.min(12,Math.max(1,parseInt(($('i_m')||{}).value,10)||12)),iy=N($('i_y').value),iya=im<12?Math.round(iy/im*12):iy;/*n9*/const ir=Calc.simple(iya,st.ik==='r');"),
 ("$('i_rows').innerHTML=row('기준 금액(미만)',won(ir.limit))+row('월평균 매출',won(N($('i_y').value)/12));",
  "$('i_rows').innerHTML=(im<12?row('12개월 환산 매출',won(iya)):'')+row('기준 금액(미만)',won(ir.limit))+row('월평균 매출',won(iy/im));"),
 ("copies.i='간이과세 기준 안인가: =IF(연매출<'+ir.limit+',\"기준 안\",\"일반과세\")';",
  "copies.i='간이과세 기준 안인가: =IF(연매출/장사한개월수*12<'+ir.limit+',\"기준 안\",\"일반과세\")';"),
 ('2024-07-01 시행 · 출처 <a href="https://www.korea.kr/news/policyNewsView.do?newsId=148930428"',
  '2024-07-01 시행 · 작년에 새로 시작했다면 그 기간 매출을 12개월로 환산해 판단(1개월 미만은 1개월, 부가가치세법 제61조제2항) · 출처 <a href="https://www.korea.kr/news/policyNewsView.do?newsId=148930428"'),
]
for o, n in ([] if DONE else pairs):
    assert s.count(o) == 1, (o[:50], s.count(o)); s = s.replace(o, n)
if not DONE: open(p, 'w', encoding='utf-8').write(s)
Q = '작년 중간에 시작했는데 매출이 적으면 간이과세인가요?'
A = '작년에 새로 시작했다면 시작한 날부터 12월까지 매출을 12개월로 환산해 판단합니다(1개월 미만은 1개월, 부가가치세법 제61조제2항). 예를 들어 9월에 시작해 4개월 동안 4,000만 원을 팔았다면 1억 2,000만 원으로 보아 기준 밖입니다. 위 계산기에서 작년에 장사한 개월 수를 고르면 환산해서 판정합니다.'
c = os.path.join(root, 'calc/simplified-vat/index.html'); h = open(c, encoding='utf-8').read()
if Q not in h:
    o = '간이 vs 일반 비교 해설을 참고하세요.</p></div>'
    assert h.count(o) == 1
    h = h.replace(o, o + '<div class="qa" data-k="n9"><b>' + Q + '</b><p>' + A + '</p></div>')
    o2 = '2024-07-01 시행 · 출처 <a href="https://www.korea.kr/news/policyNewsView.do?newsId=148930428"'
    assert h.count(o2) == 1
    h = h.replace(o2, '2024-07-01 시행 · 작년에 새로 시작했다면 그 기간 매출을 12개월로 환산(부가가치세법 제61조제2항) · 출처 <a href="https://www.korea.kr/news/policyNewsView.do?newsId=148930428"')
    open(c, 'w', encoding='utf-8').write(h)
j = os.path.join(root, 'build-src/calc-content.js'); t = open(j, encoding='utf-8').read()
if Q not in t:
    o = "간이 vs 일반 비교 해설을 참고하세요.']]"
    assert t.count(o) == 1
    t = t.replace(o, "간이 vs 일반 비교 해설을 참고하세요.'], ['" + Q + "', '" + A + "']]")
    open(j, 'w', encoding='utf-8').write(t)
# e3에서 calc-content.js에 따옴표가 안 풀린 문장이 들어가 문법 오류(require 실패 → site-build가 계산기 본문을 생략) — 같이 고침
t = open(j, encoding='utf-8').read(); bad = "계산기의 '1일 통상임금' 칸에"
if bad in t: open(j, 'w', encoding='utf-8').write(t.replace(bad, "계산기의 \\'1일 통상임금\\' 칸에"))
print('n9', '이미 적용' if DONE else '적용')
