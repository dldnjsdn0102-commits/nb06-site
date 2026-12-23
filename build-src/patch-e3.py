# NB06 patch-e3 (12/23, 관점 ⑩ 경쟁 비교 3 → 퇴직금 계산기 통상임금 비교): 사용: python3 patch-e3.py <사이트 폴더>  (여러 번 돌려도 같은 결과)
# 고용노동부 퇴직금 계산기처럼 '1일 통상임금'을 받아, 평균임금이 통상임금보다 적으면 통상임금으로 계산(근로기준법 제2조제2항).
# 예전엔 본문 FAQ에 '그런 경우엔 통상임금으로 다시 계산하세요'만 있고 계산기는 평균임금만 썼다.
# Calc.sev(s,e,w3,bonus,lv,ord) — ord는 새 6번째 인자(생략·0이면 예전 결과 그대로). 기본값 0 → 기본 결과·예전 공유 링크 그대로.
import sys, os, re
root = sys.argv[1]
p = os.path.join(root, 'app/index.html')
s = open(p, encoding='utf-8').read()
MARK = '<!-- e3 -->'
if MARK in s:
    print('patch-e3: 이미 적용됨'); sys.exit(0)

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, f'찾는 문자열 {n}개(기대 {cnt}): {old[:80]}'
    s = s.replace(old, new)

rep('<label for="sv_l">1년 연차수당 · 선택<span class="hint">3개월분(3/12)만 더합니다</span></label><input id="sv_l" inputmode="numeric" value="0">',
    '<label for="sv_l">1년 연차수당 · 선택<span class="hint">3개월분(3/12)만 더합니다</span></label><input id="sv_l" inputmode="numeric" value="0">'
    + MARK + '<label for="sv_t">1일 통상임금 · 선택<span class="hint">평균임금이 이보다 적으면 통상임금으로 계산합니다(근로기준법 제2조제2항). 시급 × 하루 소정근로시간</span></label><input id="sv_t" inputmode="numeric" value="0">')

rep("sev:function(s,e,w3,bonus,lv){", "sev:function(s,e,w3,bonus,lv,ord){")
rep("var avg=(w3+bonus*3/12+lv*3/12)/p3;return{days:days,p3:p3,avg:Math.round(avg*100)/100,pay:Math.floor(avg*30*days/365+1e-6),ok:days>=365,years:days/365}}",
    "var avg=(w3+bonus*3/12+lv*3/12)/p3;var byOrd=ord>0&&ord>avg;var use=byOrd?ord:avg;return{days:days,p3:p3,avg:Math.round(avg*100)/100,use:Math.round(use*100)/100,byOrd:byOrd,pay:Math.floor(use*30*days/365+1e-6),ok:days>=365,years:days/365}}")

rep("const sv=Calc.sev($('sv_s').value,$('sv_e').value,N($('sv_w').value),N($('sv_b').value),N($('sv_l').value));",
    "const sv=Calc.sev($('sv_s').value,$('sv_e').value,N($('sv_w').value),N($('sv_b').value),N($('sv_l').value),Math.max(N($('sv_t').value),0));")
rep("'재직 '+sv.days.toLocaleString('ko-KR')+'일 · 1일 평균임금 '+won(sv.avg):",
    "'재직 '+sv.days.toLocaleString('ko-KR')+'일 · '+(sv.byOrd?'평균임금이 통상임금보다 적어 1일 통상임금 '+won(sv.use)+'으로 계산':'1일 평균임금 '+won(sv.avg)):")
rep("+row('1일 평균임금',won(sv.avg))+row('30일분 평균임금',won(sv.avg*30));}",
    "+row('1일 평균임금',won(sv.avg))+(sv.byOrd?row('적용한 1일 임금 (통상임금)',won(sv.use)):'')+row(sv.byOrd?'30일분 (통상임금 기준)':'30일분 평균임금',won(sv.use*30));}")
rep("\\n퇴직금: =ROUNDDOWN(1일평균임금*30*재직일수/365,0)';",
    "\\n적용 1일 임금: =MAX(1일평균임금,1일통상임금)\\n퇴직금: =ROUNDDOWN(적용1일임금*30*재직일수/365,0)';")
rep("퇴직금 = 1일 평균임금 × 30일 × 재직일수 ÷ 365 (근로자퇴직급여 보장법 제8조, 계속근로 1년 이상·4주 평균 주 15시간 이상)",
    "퇴직금 = 1일 평균임금 × 30일 × 재직일수 ÷ 365 (근로자퇴직급여 보장법 제8조, 계속근로 1년 이상·4주 평균 주 15시간 이상) · 평균임금이 통상임금보다 적으면 통상임금을 평균임금으로 봄(근로기준법 제2조제2항)")

open(p, 'w', encoding='utf-8').write(s)
print('patch-e3: 적용 끝')

# 계산기 페이지 FAQ(본문·JSON-LD)와 원본 calc-content.js 문장 갱신
OLD_FAQ = '이 계산기는 평균임금 기준이므로 그런 경우엔 통상임금으로 다시 넣어 보세요.'
NEW_FAQ = "계산기의 '1일 통상임금' 칸에 금액을 넣으면 평균임금과 비교해 더 큰 쪽으로 계산합니다."
for rel in ('calc/severance-pay/index.html', 'build-src/calc-content.js'):
    fp = os.path.join(root, rel)
    if not os.path.exists(fp):
        continue
    t = open(fp, encoding='utf-8').read()
    if OLD_FAQ in t:
        open(fp, 'w', encoding='utf-8').write(t.replace(OLD_FAQ, NEW_FAQ))
        print('patch-e3: FAQ 갱신', rel, t.count(OLD_FAQ))
