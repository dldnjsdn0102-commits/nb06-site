#!/usr/bin/env python3
"""patch-n15: 관점 ⑩ 경쟁 비교(연차) — 경쟁 연차 계산기(비즈폼·글래스월렛·알법 등)는 '회계연도 기준(1월 1일)'을 같이 보여 주는데
우리 연차 계산기는 입사일 기준만 있고 '회계연도 기준 회사는 다르게 계산됩니다' 한 줄뿐이었음.
→ '연차 기준' 선택(입사일 기준 / 회계연도 기준(1월 1일)) 추가. 입사일 기준 계산은 그대로(기본값, 결과 변경 0).
회계연도 기준:
  · 입사한 해: 1개월 개근마다 1일(입사일 기준 1년 미만 월차, 최대 11일) — 근로기준법 제60조제2항
  · 다음 해 1월 1일: 비례 연차 = 15일 × 입사한 해 재직일수 ÷ 365 (7/1 입사 184일 → 7.56일, 예시: 알법 '약 7.5일'·글래스월렛 '184÷365×15≒8일')
  · 그 뒤 1월 1일: 1년(1/1~12/31)을 꽉 채운 해 수 f로 15 + (f−1)÷2(버림), 최대 25일. 1월 1일 입사면 입사일 기준과 같음.
    (중도 입사 첫해는 근속 연수에 넣지 않는 많이 쓰는 방식 — 회사 취업규칙이 우선이라고 화면에 표시)
  · 퇴직할 때 회계연도 기준 합계가 입사일 기준보다 적으면 차이를 수당으로 정산(고용노동부 행정해석, 비즈폼·글래스월렛 안내) — 결과에 '입사일 기준이라면 N일' 함께.
결과 링크(s1)·내 기본값·계산 근거 상자는 seg 등록(SEGS)으로 자동 포함.
사용: python3 build-src/patch-n15.py <사이트 루트>  (표시 /* n15 */, 두 번째 실행 'already')."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* n15 */' in s:
    print('already n15'); sys.exit(0)

def rep(old, new):
    global s
    assert s.count(old) == 1, ('not unique', old[:60], s.count(old))
    s = s.replace(old, new)

# 1) 선택 버튼
rep('<label for="lv_d">1일 통상임금 · 선택',
    '<label>연차 기준<span class="hint">회사가 해마다 1월 1일에 한꺼번에 주면 회계연도 기준</span></label>\n'
    '<div class="seg" id="lv_b"><button aria-pressed="true" data-v="hire">입사일 기준</button><button aria-pressed="false" data-v="fy">회계연도 기준</button></div>\n'
    '<label for="lv_d">1일 통상임금 · 선택')
# 2) 상태·등록
rep("lnt:'eq'};", "lnt:'eq',lvb:'hire'};")
rep("seg('ln_t','lnt');", "seg('ln_t','lnt');seg('lv_b','lvb');")
# 3) 계산식
rep('  loan:function(P,rp,n,type){',
    "  /* n15 */leaveFy:function(s,e){var a=Calc.ymd(s),b=Calc.ymd(e);if(a===null||b===null||b<a)return null;var A=new Date(a),B=new Date(b),Y0=A.getUTCFullYear(),Y=B.getUTCFullYear(),part=!(A.getUTCMonth()===0&&A.getUTCDate()===1);"
    "var d0=Math.round((Date.UTC(Y0,11,31)-a)/864e5)+1,pro=Math.round(15*d0/365*100)/100,v=Calc.svc(s,e),mo=Math.min(v.months,11);"
    "var at=function(y){if(y<=Y0)return null;var f=y-Y0-(part?1:0);if(f<1)return pro;return Math.min(15+Math.floor((f-1)/2),25)};"
    "var r={part:part,pro:pro,d0:d0,mo:mo,y0:Y0,y:Y,next:[]};if(Y===Y0){r.big=mo;r.kind='fy0'}else{r.big=at(Y);r.kind=(part&&Y===Y0+1)?'pro':'fy'}"
    "var y1=Math.max(Y+1,Y0+1);for(var y=y1;y<y1+4;y++)r.next.push([y,at(y)]);return r},\n"
    '  loan:function(P,rp,n,type){')
# 4) 화면
rep("  copies.lv='1년 미만:",
    "  /* n15 */if(lv!==null&&st.lvb==='fy'){const fy=Calc.leaveFy($('lv_s').value,$('lv_e').value);const dd=x=>String(x)+'일';"
    "$('lv_out').textContent=dd(fy.big);"
    "$('lv_cap').textContent=fy.kind==='fy0'?'입사한 해 — 1개월 개근마다 1일(지금까지 '+fy.mo+'일), '+(fy.y0+1)+'년 1월 1일에 비례 연차 '+dd(fy.pro)"
    ":fy.kind==='pro'?fy.y+'년 1월 1일 비례 연차 — 15일 × 입사한 해 재직 '+fy.d0+'일 ÷ 365':fy.y+'년 1월 1일에 생긴 연차(지난 1년 80% 이상 출근 시)';"
    "$('lv_cap').textContent+=(fy.kind==='pro'&&fy.pro%1?' (1일 미만은 회사 규정대로 1일로 올리거나 시간·수당으로)':'')+' · 퇴직할 때 입사일 기준보다 적으면 차이를 수당으로 정산';"
    "let h='';if(fy.kind!=='fy')h+=row('1년 미만 월차(최대 11일)',fy.mo+'일');"
    "h+=fy.next.map(x=>row(x[0]+'년 1월 1일',dd(x[1]))).join('');"
    "h+=row('입사일 기준이라면',dd(lv.days))+row('못 쓴 연차수당',won(lv.pay));"
    "$('lv_rows').innerHTML=h;"
    "copies.lv='입사한 해 재직일수: =DATE(YEAR(입사일),12,31)-입사일+1\\n다음 해 1월 1일 비례 연차: =15*재직일수/365\\n그 뒤 1월 1일(중도 입사): =MIN(15+INT((YEAR(기준일)-YEAR(입사일)-2)/2),25)\\n1월 1일 입사: =MIN(15+INT((YEAR(기준일)-YEAR(입사일)-1)/2),25)\\n연차수당: =1일통상임금*미사용일수'}\n"
    "  else copies.lv='1년 미만:")
# 5) 가정 문장
rep('<span data-t="leave">연차 탭은 입사일 기준이며 회계연도 기준으로 주는 회사, 출근율 80% 미만, 단시간 근로자는 다르게 계산됩니다.</span>',
    '<span data-t="leave">연차 탭의 기본은 입사일 기준입니다. \'회계연도 기준\'은 입사한 해엔 월 개근마다 1일, 다음 해 1월 1일에 15일 × 입사한 해 재직일수 ÷ 365, 그 뒤엔 1년을 꽉 채운 해 수로 가산하는 많이 쓰는 방식이며 회사 취업규칙이 우선입니다(퇴직할 때 입사일 기준보다 적으면 차이를 수당으로 정산).</span> '
    '<span data-t="leave">출근율 80% 미만, 단시간 근로자, 상시 5인 미만 사업장은 다르게 계산됩니다.</span>')
open(app, 'w', encoding='utf-8').write(s)
print('patched n15')
