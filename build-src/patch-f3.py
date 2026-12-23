# NB06 patch-f3 (12/23, 관점 ⑪ 처음 쓰는 사람 시나리오 — '폰으로 이동 중'·'숫자 약한 사장님'): 사용: python3 patch-f3.py <사이트 폴더>  (여러 번 돌려도 같은 결과)
# 발견: 금액 칸에 3000000처럼 쉼표 없이 치면 300만인지 3000만인지 눈으로 확인하기 어렵고, f2로 읽게 된 '300만'도 무엇으로 읽혔는지 칸에 안 보였다.
# 고침: 정수 칸(inputmode="numeric", 금액·개수·일수 87칸)에서 입력을 마치면(change — 칸을 벗어나거나 키보드 '완료') 기본값과 같은 쉼표 형식으로 바꿔 보여 준다.
#   3000000 → 3,000,000 / 300만 → 3,000,000 / 365 → 365(1,000 미만은 그대로). 0·빈칸·글자만·음수는 손대지 않는다. 계산 결과는 그대로(같은 숫자).
import sys, os
root = sys.argv[1]
p = os.path.join(root, 'app/index.html')
s = open(p, encoding='utf-8').read()
MARK = '/*f3*/'
if MARK in s:
    print('patch-f3: 이미 적용됨'); sys.exit(0)
old = 'function run(){\n  const N=Calc.num;'
assert s.count(old) == 1
new = (MARK + "document.addEventListener('change',function(e){var el=e.target;if(!el||el.tagName!=='INPUT'||el.getAttribute('inputmode')!=='numeric')return;"
       "var raw=String(el.value).trim();if(!raw||/-/.test(raw))return;var n=Calc.num(raw);if(!(n>0))return;"
       "var f=n.toLocaleString('ko-KR',{maximumFractionDigits:4});if(f!==raw){el.value=f;el.dispatchEvent(new Event('input',{bubbles:true}))}},true);\n" + old)
s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)
print('patch-f3: 고침')
