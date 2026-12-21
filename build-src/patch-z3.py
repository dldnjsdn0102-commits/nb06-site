# patch-z3 — 관점 ② 경계값 고침 (여러 번 돌려도 같은 결과): 사용 python3 build-src/patch-z3.py <사이트 폴더>
# ① '-0원'·'-0%'·'-0명' 표시 없애기(반올림 뒤 부호 판단) ② 음수 입력은 0으로 계산(빈칸과 같게)하고 칸에도 0 표시 ③ 전환율 100% 넘게 넣으면 100%로 계산 ④ 4대보험 월급 0원이면 국민연금 0원(하한 41만 원 기준을 0원에 적용하지 않음)
import sys,os
p=os.path.join(sys.argv[1],'app','index.html');s=open(p,encoding='utf-8').read()
if '/* z3-fmt */' in s: print('already');sys.exit(0)
R=[("const won=n=>(n<0?'-':'')+Math.abs(Math.round(n)).toLocaleString('ko-KR')+'원';",
    "/* z3-fmt */const won=n=>{const r=Math.round(n);return (r<0?'-':'')+Math.abs(r).toLocaleString('ko-KR')+'원'};"),
   ("const pct=n=>(Math.round(n*10)/10).toLocaleString('ko-KR')+'%';","const pct=n=>(Math.round(n*10)/10+0).toLocaleString('ko-KR')+'%';"),
   ("const pct2=n=>(Math.round(n*100)/100).toLocaleString('ko-KR')+'%';","const pct2=n=>(Math.round(n*100)/100+0).toLocaleString('ko-KR')+'%';"),
   ("const cnt=n=>n.toLocaleString('ko-KR')+'개';","const cnt=n=>(n+0).toLocaleString('ko-KR')+'개';"),
   ("const ppl=n=>n.toLocaleString('ko-KR')+'명';","const ppl=n=>(n+0).toLocaleString('ko-KR')+'명';"),
   ("const kg=n=>(Math.round(n*10)/10).toLocaleString('ko-KR')+'kg';","const kg=n=>(Math.round(n*10)/10+0).toLocaleString('ko-KR')+'kg';"),
   ("num:function(s){var n=parseFloat(String(s).replace(/[^0-9.\\-]/g,''));return isFinite(n)?n:0},",
    "num:function(s){var n=parseFloat(String(s).replace(/[^0-9.\\-]/g,''));return isFinite(n)&&n>0?n:0},"),
   ("var base=Math.min(Math.max(Math.floor(pay/1000)*1000,Calc.NPMIN),Calc.NPMAX);","var base=pay>0?Math.min(Math.max(Math.floor(pay/1000)*1000,Calc.NPMIN),Calc.NPMAX):0;"),
   ("goal:function(t,a,cv,cpc,d){if(a<=0||cv<=0)return null;","goal:function(t,a,cv,cpc,d){if(a<=0||cv<=0)return null;cv=Math.min(cv,100);"),
   ("if(v&&/^[0-9,\\s원]+$/.test(v)){el.value=Calc.num(v).toLocaleString('ko-KR')}","if(v&&/^-?[0-9,\\s원]+$/.test(v)){el.value=Calc.num(v).toLocaleString('ko-KR')}"),
]
for a,b in R:
    n=s.count(a)
    if n!=1: print('anchor',n,a[:60]);sys.exit(1)
    s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s);print('ok')
