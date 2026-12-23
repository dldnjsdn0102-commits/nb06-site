# NB06 patch-e2 (12/23, 관점 ⑩ 경쟁 비교 2 → 4대보험 비과세 칸): 사용: python3 patch-e2.py <사이트 폴더>  (여러 번 돌려도 같은 결과, e1 뒤)
# 경쟁 k-calc는 '월 총 급여'와 '월 비과세 급여'를 따로 받는데, 우리는 '비과세 수당을 뺀 금액'을 사용자가 직접 빼서 넣어야 했다.
# 고침: 월 급여 칸은 급여명세서 총액(비과세 포함)으로, 비과세 수당 칸(선택, 기본 0)을 따로 — 보험료 기준 = 총액 − 비과세.
#   기본 0이라 기본 결과·예전 공유 링크(비과세 칸 없음 → 0) 결과는 그대로. 실수령·총 인건비에는 비과세를 다시 더한다.
#   비과세가 총액보다 크면 기준 0(음수 없음).
import sys, os
root = sys.argv[1]
p = os.path.join(root, 'app/index.html')
s = open(p, encoding='utf-8').read()
MARK = '<!-- e2 -->'
if MARK in s:
    print('patch-e2: 이미 적용됨'); sys.exit(0)
assert '<!-- e1 -->' in s, 'patch-e1 먼저'

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, f'찾는 문자열 {n}개(기대 {cnt}): {old[:80]}'
    s = s.replace(old, new)

rep('<label for="j_p">월 보수 (세전)<span class="hint">식대 등 비과세 수당을 뺀 금액</span></label><input id="j_p" inputmode="numeric" value="3,000,000">',
    '<label for="j_p">월 급여 (세전)<span class="hint">급여명세서의 지급 총액</span></label><input id="j_p" inputmode="numeric" value="3,000,000">'
    + MARK + '<label for="j_n">비과세 수당 · 선택<span class="hint">식대(월 20만 원까지)·자가운전보조금 등. 이 금액을 빼고 보험료를 매깁니다</span></label><input id="j_n" inputmode="numeric" value="0">')

rep("const jr=Calc.ins(N($('j_p').value),st.jy,N($('j_e').value),N($('j_x').value),+st.js);",
    "const jg=Math.max(N($('j_p').value),0),jn=Math.min(Math.max(N($('j_n').value),0),jg);const jr=Calc.ins(jg-jn,st.jy,N($('j_e').value),N($('j_x').value),+st.js);")
rep("$('j_cap').textContent='세금 빼기 전 실수령 '+won(jr.net)+' · 사업주 부담 '+won(jr.er);",
    "$('j_cap').textContent='세금 빼기 전 실수령 '+won(jr.net+jn)+' · 사업주 부담 '+won(jr.er);")
rep("$('j_rows').innerHTML=row('국민연금 (기준 '+won(jr.base)+')',won(jr.np))",
    "$('j_rows').innerHTML=(jn>0?row('보험료 기준 보수 (비과세 '+won(jn)+' 뺌)',won(jg-jn)):'')+row('국민연금 (기준 '+won(jr.base)+')',won(jr.np))")
rep("+row('회사가 쓰는 총 인건비',won(jr.cost));", "+row('회사가 쓰는 총 인건비',won(jr.cost+jn));")
rep("copies.j='국민연금(근로자)", "copies.j='월보수: =월급여총액-비과세수당\\n국민연금(근로자)")

open(p, 'w', encoding='utf-8').write(s)
print('patch-e2: 적용 끝')
