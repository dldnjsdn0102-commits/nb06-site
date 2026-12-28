#!/usr/bin/env python3
# NB06 patch-n46 (12/28 19:0x): 관점 ⑩ 경쟁 비교(시급·월급) — 최저임금위원회·노동부 계열 계산기에 있는 '월급 → 시급 환산·최저임금 위반 여부'가 우리엔 없었음
#   (1/1에 최저임금 10,700원으로 오르면 '내 월급이 최저임금 넘나' 확인 수요). 시급 → 월급 계산은 그대로 두고 선택 칸 하나만 더함:
#   '받는 월급 · 선택'(세전, 연장·야간·휴일수당 뺀 금액) → 시급 환산 = 월급 ÷ 월 유급시간(위 주 시간으로 계산한 주휴 포함 시간),
#   고른 연도 최저임금과 비교(이상 / ○원 부족, 최저임금 기준 월급과의 차이). 칸이 0이면 예전 화면과 같음.
#   근거: 최저임금법 시행령 제5조제1항제3호(월 단위 임금 ÷ 1개월 소정근로시간 수, 주휴 유급시간 포함), 최저임금법 제6조제4항(산입 범위 — 2024년부터 정기상여금·현금 복리후생비 전액 산입).
#   계산식 변경 0(기존 결과 그대로, 새 줄만). 사용: python3 build-src/patch-n46.py <site_root>  (두 번 실행해도 같음)
import sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
p = root / 'app/index.html'; t = p.read_text(encoding='utf-8'); o = t
def rep(a, b):
    global t
    if b in t: return
    assert t.count(a) == 1, a[:50]
    t = t.replace(a, b)
rep('<label for="w_w">1주 소정근로시간<span class="hint">계약서에 적은 주당 근무시간(최대 40시간)</span></label><input id="w_w" inputmode="decimal" value="40">',
    '<label for="w_w">1주 소정근로시간<span class="hint">계약서에 적은 주당 근무시간(최대 40시간)</span></label><input id="w_w" inputmode="decimal" value="40">'
    '<!-- n46 --><label for="w_m">받는 월급 · 선택<span class="hint">세전, 연장·야간·휴일수당 뺀 금액 — 넣으면 시급으로 바꿔 최저임금과 비교</span></label><input id="w_m" inputmode="numeric" value="0">')
rep("+row('최저임금 기준 월급',won(wr.minMonth));\n",
    "+row('최저임금 기준 월급',won(wr.minMonth));\n"
    "  /* n46 */const wm=Math.max(N($('w_m').value),0);if(wm>0&&wr.hours>0){const wh=Math.floor(wm/wr.hours);const lack=wr.min-wh;$('w_rows').innerHTML+=row('받는 월급의 시급 환산',won(wh))+row(st.wy+'년 최저임금과 비교',lack>0?'시간당 '+won(lack)+' 부족':'최저임금 이상')+(lack>0?row('한 달 모자란 금액',won(wr.minMonth-wm)):'');}\n")
rep("월급: =ROUND(시급*월유급시간,0)';",
    "월급: =ROUND(시급*월유급시간,0)\\n받는 월급의 시급 환산: =ROUNDDOWN(받는월급/월유급시간,0)';")
rep('<span data-t="wage">연장·야간·휴일 수당은 연장·야간·휴일수당 탭에서 계산하고, 4대보험·세금 공제는 넣지 않았습니다.</span>',
    '<span data-t="wage">연장·야간·휴일 수당은 연장·야간·휴일수당 탭에서 계산하고, 4대보험·세금 공제는 넣지 않았습니다.</span> '
    '<span data-t="wage">\'받는 월급\'의 시급 환산은 월급 ÷ 월 유급시간(주휴 포함, 최저임금법 시행령 제5조)이며, 최저임금에 넣는 임금인지(식대·상여 등 산입 범위, 최저임금법 제6조)는 따로 판단해야 합니다 — 수습 감액·감시단속 근로 등 예외는 넣지 않았습니다.</span>')
if t != o: p.write_text(t, encoding='utf-8'); print('changed app')
# 계산기 쪽 FAQ 한 줄(원본 calc-content.js와 빌드된 calc/wage/index.html 둘 다)
Q = '월급이 최저임금을 넘는지 보려면?'
A = "'받는 월급' 칸에 세전 월급(연장·야간·휴일수당 뺀 금액)을 넣으면 월 유급시간(주휴 포함)으로 나눈 시급과 고른 연도 최저임금을 비교합니다(최저임금법 시행령 제5조). 식대·상여 등 무엇을 최저임금에 넣는지는 따로 확인하세요."
c = root / 'build-src/calc-content.js'; ct = c.read_text(encoding='utf-8')
old = "      ['2027년 최저임금은?', '시간급 10,700원(월 209시간 2,236,300원)으로 고시됐습니다. 계산기에서 연도를 바꿔 비교하세요.']]"
if Q not in ct:
    assert ct.count(old) == 1
    ct = ct.replace(old, old[:-1] + ",\n      ['" + Q + "', \"" + A + "\"]]"); c.write_text(ct, encoding='utf-8'); print('changed calc-content')
w = root / 'calc/wage/index.html'; wt = w.read_text(encoding='utf-8')
QA0 = '<div class="qa"><b>2027년 최저임금은?</b><p>시간급 10,700원(월 209시간 2,236,300원)으로 고시됐습니다. 계산기에서 연도를 바꿔 비교하세요.</p></div>'
QA1 = '<div class="qa"><b>' + Q + '</b><p>' + A.replace("'", '&#39;') + '</p></div>'
if QA1 not in wt:
    assert wt.count(QA0) == 1
    wt = wt.replace(QA0, QA0 + QA1); w.write_text(wt, encoding='utf-8'); print('changed calc/wage')
