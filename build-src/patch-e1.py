# NB06 patch-e1 (12/23, 관점 ⑩ 경쟁 비교 → 4대보험 계산기 사업주 부담 개선): 사용: python3 patch-e1.py <사이트 폴더>  (여러 번 돌려도 같은 결과)
# 경쟁 3곳(bolta·teamzlab·k-calc)은 사업장 규모(고용안정·직업능력개발 요율)를 고르거나 0.25%를 기본으로 넣는데,
# 우리는 '사업주만 내는 추가 요율(산재+고용안정)' 한 칸·기본 0 → 사업주 부담이 기본값에서 고용안정 몫만큼 적게 나왔다.
# 고침: ① 사업장 규모 선택(150인 미만 0.25 / 150인 이상 우선지원대상 0.45 / 150~1,000인 미만 0.65 / 1,000인 이상·국가 0.85, 기본 150인 미만)
#       ② 남은 칸은 '산재보험 요율(%)'만 ③ 사업주 실업급여 몫이 근로자 요율 칸을 따라가게(노사 같은 요율 — 예전엔 0.9 고정)
#       ④ 결과 줄에 고용안정·산재 따로 ⑤ 출처: 고용노동부 고용보험료율 표(확인 2026-12-23)
# Calc.ins(pay,year,eRate,extra,stab) — stab(고용안정 요율)은 새 5번째 인자, 생략하면 0 → 예전 호출·시험 결과 그대로.
import sys, os, re
root = sys.argv[1]
p = os.path.join(root, 'app/index.html')
s = open(p, encoding='utf-8').read()
MARK = '<!-- e1 -->'
if MARK in s:
    print('patch-e1: 이미 적용됨'); sys.exit(0)

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, f'찾는 문자열 {n}개(기대 {cnt}): {old[:80]}'
    s = s.replace(old, new)

# ① 입력 칸
rep('<label for="j_x">사업주만 내는 추가 요율 (%) · 선택<span class="hint">산재+고용안정 요율, 공단 고지서 값</span></label><input id="j_x" inputmode="decimal" value="0">',
    MARK + '<label>사업장 규모<span class="hint">사업주만 내는 고용안정·직업능력개발 요율이 정해집니다</span></label>'
    '<div class="seg" id="j_s"><button aria-pressed="true" data-v="0.25">150인 미만 0.25%</button><button aria-pressed="false" data-v="0.45">150인 이상 우선지원 0.45%</button>'
    '<button aria-pressed="false" data-v="0.65">150~999인 0.65%</button><button aria-pressed="false" data-v="0.85">1,000인 이상 0.85%</button></div>'
    '<label for="j_x">산재보험 요율 (%) · 선택<span class="hint">업종별로 달라 사업주만 냅니다. 근로복지공단 고지서 값(모르면 0)</span></label><input id="j_x" inputmode="decimal" value="0">')

# ② 상태·선택 연결
rep("jy:'2026',w3m:", "jy:'2026',js:'0.25',w3m:")
rep("seg('j_y','jy');", "seg('j_y','jy');seg('j_s','js');")

# ③ 계산식: 사업주 실업급여 몫 = 근로자 요율과 같게, 고용안정(stab) 따로
old_ins = re.search(r"ins:function\(pay,year,eRate,extra\)\{.*?return\{base:base,np:np,hi:hi,lt:lt,ei:ei,emp:emp,net:pay-emp,erEi:erEi,ex:ex,er:er,cost:pay\+er,ltRatio:R\.ltr\}\}", s, re.S)
assert old_ins, 'ins 함수 못 찾음'
f = old_ins.group(0)
f2 = f.replace('ins:function(pay,year,eRate,extra){', 'ins:function(pay,year,eRate,extra,stab){stab=stab>0?stab:0;')
f2 = f2.replace('var erEi=t10(pay*0.9/100);', 'var erEi=t10(pay*eRate/100);')
f2 = f2.replace('var er=np+hi+lt+erEi+ex;', 'var sb=t10(pay*stab/100);var er=np+hi+lt+erEi+sb+ex;')
f2 = f2.replace('erEi:erEi,ex:ex,er:er,', 'erEi:erEi,sb:sb,ex:ex,er:er,')
assert f2.count('stab') >= 3 and 'pay*0.9/100' not in f2
s = s.replace(f, f2)

# ④ 화면 결과·엑셀 수식
rep("const jr=Calc.ins(N($('j_p').value),st.jy,N($('j_e').value),N($('j_x').value));",
    "const jr=Calc.ins(N($('j_p').value),st.jy,N($('j_e').value),N($('j_x').value),+st.js);")
rep("+row('고용보험',won(jr.ei))+row('사업주 부담 합계',won(jr.er))",
    "+row('고용보험',won(jr.ei))+row('사업주 실업급여',won(jr.erEi))+row('사업주 고용안정 ('+pct2(+st.js)+')',won(jr.sb))+(jr.ex>0?row('사업주 산재보험',won(jr.ex)):'')+row('사업주 부담 합계',won(jr.er))")
rep("\\n고용보험(근로자): =ROUNDDOWN(월보수*0.9%,-1)';/*w24*/",
    "\\n고용보험(근로자): =ROUNDDOWN(월보수*0.9%,-1)\\n고용안정(사업주): =ROUNDDOWN(월보수*'+st.js+'%,-1)\\n산재(사업주): =ROUNDDOWN(월보수*산재요율,-1)';/*w24*/")

# ⑤ 출처 문장
rep("· 사업주만 내는 추가 요율 = 산재보험(업종별) + 고용안정·직업능력개발(규모별 0.25~0.85%), 근로복지공단 고지 요율 · 출처",
    "· 고용안정·직업능력개발(사업주 전액): 150인 미만 0.25%, 150인 이상 우선지원대상기업 0.45%, 150인 이상~1,000인 미만 0.65%, 1,000인 이상·국가·지자체 0.85%(고용노동부 고용보험료율 표, 확인 2026-12-23) · 산재보험은 업종별 근로복지공단 고지 요율 · 출처")

open(p, 'w', encoding='utf-8').write(s)
print('patch-e1: 적용 끝')
