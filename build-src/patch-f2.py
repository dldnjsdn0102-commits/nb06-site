# NB06 patch-f2 (12/23, 관점 ⑪ 처음 쓰는 사람 시나리오 — '숫자 약한 사장님'): 사용: python3 patch-f2.py <사이트 폴더>  (여러 번 돌려도 같은 결과)
# 발견: 4대보험에 월급을 '300만'으로 치면 300원으로 읽혀 근로자 19,480원·실수령 -19,180원이 나왔다(국민연금 하한 41만 적용).
#   '3백만'·'2억 3천만'·'1.5만'도 같은 문제, 휴대폰 전각 숫자 '３００００００'은 0원.
# 고침: Calc.num이 전각 숫자·점을 반각으로 바꾸고, 만·억·천·백이 있으면 한국식 단위로 읽는다(예: 300만 → 3,000,000).
#   단위 글자가 없는 입력은 예전과 똑같이 읽는다(29,900원 → 29900, 0.9% → 0.9, 음수·글자만 → 0).
import sys, os
root = sys.argv[1]
p = os.path.join(root, 'app/index.html')
s = open(p, encoding='utf-8').read()
MARK = '/*f2*/'
if MARK in s:
    print('patch-f2: 이미 적용됨'); sys.exit(0)
old = "num:function(s){var n=parseFloat(String(s).replace(/[^0-9.\\-]/g,''));return isFinite(n)&&n>0?n:0},"
assert s.count(old) == 1, 'num 함수 못 찾음'
new = ("num:function(s){" + MARK + "s=String(s==null?'':s).replace(/[\\uFF10-\\uFF19\\uFF0E\\uFF0D]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-0xFEE0)});"
       "if(/[0-9.][\\s,]*[만억천백]|^[\\s]*[만억천백]/.test(s)&&!/-/.test(s)){var t=s.replace(/[^0-9.만억천백]/g,''),tot=0,sec=0,cur='',U={'백':100,'천':1000,'만':1e4,'억':1e8};"
       "for(var i=0;i<t.length;i++){var ch=t[i];if(U[ch]){var v=cur?parseFloat(cur):(ch==='만'||ch==='억'?0:1);if(!isFinite(v))v=0;"
       "if(ch==='백'||ch==='천'){sec+=(cur?v:1)*U[ch]}else{sec+=v;tot+=(sec||1)*U[ch];sec=0}cur=''}else cur+=ch}"
       "var r=tot+sec+(cur?(parseFloat(cur)||0):0);return isFinite(r)&&r>0?r:0}"
       "var n=parseFloat(s.replace(/[^0-9.\\-]/g,''));return isFinite(n)&&n>0?n:0},")
s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)
print('patch-f2: 고침')
