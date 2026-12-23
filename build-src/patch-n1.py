#!/usr/bin/env python3
# patch-n1 — 새 계산기 '일용직 세금' (관점 ⑫, 계산기 고도화방 2026-12-23, 검색어 조사 N14 '일용직 세금 계산')
# 사용: python3 build-src/patch-n1.py <사이트 폴더>   (여러 번 돌려도 같음)
# 근거(12/23 확인): 국세청 '일용근로소득' 원천징수 안내(cntntsId=7863) — [일급(비과세 제외) − 15만 원] × 6% × (1 − 55%),
#   원천징수로 과세 종료, 소액부징수(1,000원 미만)는 '지급금액 기준' 판단(5일분을 한 번에 주면 합계로), 예시 일당 20만 원 5일 → 소득세 6,750원·지방소득세 670원.
#   일용근로자 = 같은 고용주에게 3개월 미만(건설 1년 미만) 일하고 일한 날·시간으로 받는 사람. 고용보험 근로자 실업급여 0.9%(4대보험 탭과 같은 값).
#   끝수: 소득세·지방소득세 10원 미만 버림(국세청 예시 지방소득세 675 → 670과 같은 방식).
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(root, *a)
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
def once(s, marker, old, new, what):
    if marker in s: return s
    assert s.count(old) == 1, f'{what}: 기준 문자열 {s.count(old)}개'
    return s.replace(old, new)

SLUG = 'daily-worker-tax'
TITLE = '일용직 세금 계산기'
LEAD = '일당에서 떼는 소득세·지방소득세·고용보험과 실수령액, 실수령을 맞춘 일당'
DESC_META = '일용직 일당에서 떼는 세금과 실수령액. (일당 − 15만 원) × 6% × 45%로 계산하고, 일당 20만 원이면 하루 소득세 1,350원. 1천 원 미만은 안 떼고, 며칠 치를 모아 주면 합계로 봅니다. 무료, 입력값 저장 안 함.'
NTS = 'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2232&amp;cntntsId=7863'
SRC = ('일용근로소득 원천징수: 소득세 = (일당 − 비과세 − 15만 원) × 6% × (1 − 근로소득세액공제 55%), 지방소득세 = 소득세의 10% · '
       '원천징수로 과세 끝(연말정산 없음) · 떼는 소득세가 1,000원 미만이면 안 뗌(소액부징수, 지급하는 금액 기준 — 며칠 치를 한 번에 주면 합계로 판단) · '
       '세액 10원 미만 버림 · 고용보험 근로자 실업급여 0.9% · '
       f'출처 <a href="{NTS}" target="_blank" rel="noopener">국세청 일용근로소득 원천징수 안내</a> · 확인일 2026-12-23')

# ---------------- 1) app/index.html ----------------
ap = P('app', 'index.html'); a = rd(ap)
a = once(a, 'data-t="dwt"', '<button role="tab" aria-selected="false" data-t="oth">기타소득 8.8%</button>\n',
         '<button role="tab" aria-selected="false" data-t="oth">기타소득 8.8%</button>\n<button role="tab" aria-selected="false" data-t="dwt">일용직 세금</button>\n', 'tab')
SEC = f'''<section class="calc" id="dwt"><!-- n1 -->
<div class="inp">
<label>무엇을 알고 있나요<span class="hint">같은 곳에서 3개월 미만(건설 현장은 1년 미만) 일하고 일당으로 받는 일용직 기준</span></label>
<div class="seg" id="dw_m"><button aria-pressed="true" data-v="gross">일당(세전)</button><button aria-pressed="false" data-v="net">손에 쥘 일당</button></div>
<label for="dw_a">하루 금액</label><input id="dw_a" inputmode="numeric" value="200,000">
<label for="dw_d">일한 날수<span class="hint">이번에 한꺼번에 주는 날수. 하루씩 주면 1</span></label><input id="dw_d" inputmode="numeric" value="5">
<label>주는 방법<span class="hint">떼는 세금이 1,000원 미만이면 안 떼는데, 며칠 치를 한 번에 주면 합계로 봅니다</span></label>
<div class="seg" id="dw_p"><button aria-pressed="true" data-v="once">모아서 한 번에</button><button aria-pressed="false" data-v="daily">그날그날</button></div>
<label>고용보험<span class="hint">일용직도 고용보험 근로자 몫 0.9%를 뗍니다</span></label>
<div class="seg" id="dw_e"><button aria-pressed="true" data-v="1">0.9% 뗌</button><button aria-pressed="false" data-v="0">빼고 보기</button></div>
<label for="dw_n">하루 비과세 수당<span class="hint">식대 등 비과세로 주는 돈이 있으면(없으면 0)</span></label><input id="dw_n" inputmode="numeric" value="0">
</div>
<div class="out" aria-live="polite">
<div class="cap">손에 쥐는 금액 (실수령)</div>
<div class="big" id="dw_out">0원</div>
<div class="cap" id="dw_cap"></div>
<div class="rows" id="dw_rows"></div>
<div class="src">{SRC}</div>
<button class="copy" data-copy="dw">엑셀 수식 복사</button>
</div>
</section>

'''
a = once(a, '<section class="calc" id="dwt">', '<section class="calc" id="sev">', SEC + '<section class="calc" id="sev">', 'section')
CALC = ("  dwt:function(a,days,mode,nt,emp,pay){var d=Math.min(Math.max(Math.floor(+days||0),1),366),n=Math.max(+nt||0,0),eo=emp!=='0',once=pay!=='daily';var F=function(x){return Math.floor(x/10+1e-9)*10};"
        "var f=function(g){var tx=Math.max(g-n,0),base=Math.max(tx-150000,0),di=Math.floor(base*27/1000+1e-9),it,lt,raw;if(once){raw=di*d;it=F(raw);if(it<1000)it=0;lt=F(it/10)}else{var id=F(di);if(id<1000)id=0;raw=di*d;it=id*d;lt=F(id/10)*d}var ei=eo?F(tx*d*9/1000):0;var gr=g*d;return{day:g,days:d,gross:gr,nt:Math.min(n,g)*d,taxable:tx*d,di:di,raw:raw,small:raw>0&&it===0,it:it,lt:lt,ei:ei,tax:it+lt,ded:it+lt+ei,net:gr-it-lt-ei}};"
        "if(!(a>0))return f(0);if(mode!=='net')return f(a);var T=a*d,g=a,z=f(g),k=0;while(z.net<T&&k<100000){var df=T-z.net;g+=df>40+d?Math.floor((df-40)/d):1;z=f(g);k++}return z},\n")
i = a.index('  ,wht:function('); j = a.index('\n', i) + 1
if '  dwt:function(' not in a: a = a[:j] + CALC + a[j:]
a = once(a, "dwm:'gross'", "otm:'gross',otk:'60',", "otm:'gross',otk:'60',dwm:'gross',dwp:'once',dwe:'1',", 'st')
a = once(a, "seg('dw_m','dwm')", "seg('ot_m','otm');seg('ot_k','otk');", "seg('ot_m','otm');seg('ot_k','otk');seg('dw_m','dwm');seg('dw_p','dwp');seg('dw_e','dwe');", 'seg')
RUN = r'''  /*n1*/{const dw=Calc.dwt(N($('dw_a').value),N($('dw_d').value),st.dwm,N($('dw_n').value),st.dwe,st.dwp);
  $('dw_out').textContent=won(dw.net);
  $('dw_cap').textContent=dw.small?'떼는 소득세가 1,000원 미만('+won(dw.raw)+')이라 세금을 떼지 않습니다(소액부징수)'+(st.dwp==='daily'&&dw.days>1?' — 모아서 한 번에 주면 달라질 수 있어요':''):st.dwm==='net'?'일당 '+won(dw.day)+'으로 정하면 하루 '+won(Math.floor(dw.net/dw.days))+'씩 손에 쥡니다':dw.days>1?dw.days+'일 치 '+won(dw.gross)+'에서 '+won(dw.ded)+'을 뗍니다':'일당 '+won(dw.gross)+'에서 '+won(dw.ded)+'을 뗍니다';
  $('dw_rows').innerHTML=row('일당',won(dw.day))+row('지급 총액 ('+dw.days+'일)',won(dw.gross))+(dw.nt>0?row('비과세 수당',won(dw.nt)):'')+row('하루 소득세 (계산)',won(dw.di))+row('소득세',won(dw.it))+row('지방소득세 (소득세의 10%)',won(dw.lt))+row('고용보험 (근로자 0.9%)',won(dw.ei))+row('떼는 돈 합계',won(dw.ded))+row('실수령',won(dw.net));
  copies.dw='하루 세금: =ROUNDDOWN(MAX(일당-비과세-150000,0)*6%*45%,0)\n'+(st.dwp==='daily'?'소득세: =IF(ROUNDDOWN(하루세금,-1)<1000,0,ROUNDDOWN(하루세금,-1))*일수\n지방소득세: =ROUNDDOWN(IF(ROUNDDOWN(하루세금,-1)<1000,0,ROUNDDOWN(하루세금,-1))*10%,-1)*일수\n':'소득세: =IF(ROUNDDOWN(하루세금*일수,-1)<1000,0,ROUNDDOWN(하루세금*일수,-1))\n지방소득세: =ROUNDDOWN(소득세*10%,-1)\n')+(st.dwe==='0'?'고용보험: 0\n':'고용보험: =ROUNDDOWN((일당-비과세)*일수*0.9%,-1)\n')+'실수령: =일당*일수-소득세-지방소득세-고용보험';}
'''
k = a.index("  copies.ot="); k = a.index('\n', k) + 1
if '/*n1*/' not in a: a = a[:k] + RUN + a[k:]
a = once(a, "dwt:['일용직 세금'", "  sev:['법정 퇴직금 얼마'",
         "  dwt:['일용직 세금','일당에서 떼는 소득세·지방소득세·고용보험과 실수령액을 알려 줍니다. 며칠 치를 모아 줄 때와 그날그날 줄 때의 차이, 실수령을 맞춘 일당도 계산합니다.'],\n  sev:['법정 퇴직금 얼마'", 'DESC')
a = a.replace('근로소득·일용직은 계산 방식이 다르고, 강연료·원고료 같은 기타소득은 기타소득 8.8% 탭에서 계산합니다.',
              '근로소득은 계산 방식이 다르고, 일용직은 일용직 세금 탭, 강연료·원고료 같은 기타소득은 기타소득 8.8% 탭에서 계산합니다.')
NOTE = ('<span data-t="dwt">일용직 세금 탭은 일용근로자(같은 고용주에게 3개월 미만, 건설 현장 1년 미만) 원천징수와 고용보험 근로자 몫 0.9%만 계산합니다 — '
        '한 달 이상 계속 일하고 월 8일 이상 일하는 등 조건에 해당할 때 붙는 국민연금·건강보험, 고용보험의 월 단위 정산, 3개월 이상 일해 일반 근로자로 바뀌는 경우(간이세액표)는 넣지 않았습니다.</span> ')
a = once(a, '<span data-t="dwt">', '<span data-t="sev">퇴직금 탭은', NOTE + '<span data-t="sev">퇴직금 탭은', 'note')
wr(ap, a)

# ---------------- 2) calc/daily-worker-tax/index.html (기타소득 쪽 틀) ----------------
t = rd(P('calc', 'other-income', 'index.html'))
OLD_T, OLD_D = '기타소득 8.8% 계산기', re.search(r'<meta name="description" content="([^"]+)"', t).group(1)
OLD_L = '강연료·원고료에서 떼는 8.8% 세금과 실지급액, 과세최저한 여부'
t = t.replace(OLD_D, DESC_META).replace(OLD_T, TITLE).replace(OLD_L, LEAD).replace('/calc/other-income/', f'/calc/{SLUG}/')
t = t.replace('embed=1&amp;t=oth"', 'embed=1&amp;t=dwt"')
X1 = '''<!--x1--><div class="x1"><h2>실제 숫자로 풀어 보기</h2><h3>예시 1 — 일당 20만 원, 5일 치를 금요일에 한 번에</h3><p>하루 일당 200,000원에서 근로소득공제 150,000원을 빼면 50,000원이 남습니다. 여기에 세율 6%를 곱하면 3,000원, 근로소득세액공제 55%인 1,650원을 빼면 하루 소득세는 1,350원입니다. 5일 치 1,000,000원을 한 번에 주면 소득세 6,750원, 지방소득세는 그 10%에서 10원 미만을 버린 670원입니다. 고용보험 근로자 몫 0.9%(9,000원)까지 떼면 손에 쥐는 돈은 983,580원입니다. 국세청 안내의 예시(일당 20만 원·5일, 소득세 6,750원·지방소득세 670원)와 같은 숫자입니다.</p><h3>예시 2 — 일당 18만 원은 주는 방법에 따라 세금이 갈린다</h3><p>일당 180,000원이면 하루 소득세가 30,000 × 6% × 45% = 810원입니다. 그날그날 주면 한 번에 떼는 세금이 1,000원 미만이라 떼지 않습니다(소액부징수). 그런데 5일 치 900,000원을 한 번에 주면 세금도 5일 치를 합쳐 4,050원이 되어 1,000원을 넘기 때문에 소득세 4,050원과 지방소득세 400원을 뗍니다. 국세청은 1,000원 미만인지를 '지급하는 금액 기준'으로 본다고 안내합니다. 같은 일을 시켜도 언제 주느냐에 따라 떼는 돈이 달라지니, 계산기의 '주는 방법'을 실제 지급 방식대로 고르세요.</p><h3>예시 3 — 일당 25만 원 하루</h3><p>일당 250,000원이면 공제 뒤 100,000원 × 6% × 45% = 소득세 2,700원, 지방소득세 270원입니다. 고용보험 2,250원까지 떼면 실수령은 244,780원입니다. 세금만 보면 일당의 1.2% 정도라, 같은 금액을 3.3%로 처리할 때(소득세 7,500원·지방소득세 750원)보다 훨씬 적습니다.</p><h3>예시 4 — '손에 20만 원 쥐여 주세요'</h3><p>실수령 200,000원을 약속했다면 일당을 거꾸로 잡아야 합니다. 하루 지급, 고용보험을 뗀다고 하면 일당 203,410원으로 정해야 소득세 1,440원·지방소득세 140원·고용보험 1,830원을 떼고 정확히 200,000원이 남습니다. 고용보험을 빼고 보면 201,520원입니다. 계산기에서 '손에 쥘 일당'을 누르고 금액을 넣으면 이 값을 바로 구합니다.</p><h2>계산식은 어디서 나왔나</h2><p>일용근로소득은 일반 월급과 달리 연말정산을 하지 않고, 줄 때 떼는 세금으로 과세가 끝납니다. 국세청이 안내하는 식은 '[일급(비과세 제외) − 15만 원] × 6% × (1 − 55%)'입니다. 15만 원은 하루 근로소득공제, 6%는 원천징수세율, 55%는 근로소득세액공제입니다. 세 숫자를 합치면 '15만 원을 넘는 금액의 2.7%'가 소득세가 되고, 지방소득세 10%를 더하면 약 2.97%입니다. 그래서 일당 187,000원(하루 세금 999원)까지는 하루씩 줄 때 떼는 세금이 없습니다. 아래 표는 하루씩 지급할 때 기준입니다. 떼는 세금은 소득세와 지방소득세를 더한 값(일당 20만 원이면 1,350원 + 130원)이고, 마지막 칸은 같은 일당을 3.3%로 뗐을 때의 합계입니다.</p><table><tr><th>일당</th><th>떼는 세금</th><th>3.3%라면</th></tr><tr><td>150,000원</td><td>0원</td><td>4,950원</td></tr><tr><td>187,000원</td><td>0원(999원)</td><td>6,171원</td></tr><tr><td>200,000원</td><td>1,480원</td><td>6,600원</td></tr><tr><td>250,000원</td><td>2,970원</td><td>8,250원</td></tr><tr><td>300,000원</td><td>4,450원</td><td>9,900원</td></tr></table><h2>일용직인지 먼저 확인</h2><ul><li>같은 고용주에게 3개월 미만 고용되고, 일한 날이나 시간에 따라 받는 사람이 일용근로자입니다. 건설공사 현장은 1년 미만입니다.</li><li>처음부터 3개월 이상 일하기로 했다면 중간에 그만두더라도 일반 근로자로 보고 간이세액표로 뗍니다. 계약 기간을 기준으로 판단하세요.</li><li>일용직을 3.3% 프리랜서로 처리하면 받는 사람은 세금을 더 떼이고, 주는 쪽은 근로내용확인신고·지급명세서 같은 신고를 빠뜨리기 쉽습니다. 고용 관계가 있으면 일용근로소득으로 처리하는 것이 원칙입니다.</li></ul><h2>세금 말고 챙길 것</h2><ul><li>지급명세서: 일당을 준 달의 다음 달 말일까지 일용근로소득 지급명세서를 냅니다. 떼는 세금이 0원이어도 제출 대상입니다.</li><li>원천세 납부: 뗀 세금은 원칙적으로 다음 달 10일까지 신고·납부합니다(반기납부 승인 사업장은 반기).</li><li>고용보험·산재보험: 일용직도 근로내용확인신고를 하고 고용보험 근로자 몫을 뗍니다. 한 달 이상 계속 일하면서 월 8일 이상 일하는 등 조건에 해당하면 국민연금·건강보험도 붙을 수 있는데, 이 계산기에는 넣지 않았습니다.</li></ul><h2>더 묻는 질문</h2><h3>일당이 15만 원 이하면 신고도 안 하나요?</h3><p>떼는 세금은 없지만 지급명세서와 근로내용확인신고는 그대로 해야 합니다.</p><h3>여러 곳에서 일하면 합쳐서 계산하나요?</h3><p>국세청 안내는 사업장별로 계산해 1,000원 미만 여부를 판단한다고 합니다. 이 계산기는 한 사업장에서 받는 금액 기준입니다. 오늘은 A 현장, 내일은 B 현장에서 일당 18만 원씩 받았다면 두 곳 모두 하루 세금이 810원이라 각각 떼지 않습니다.</p><h3>2027년에 바뀌는 게 있나요?</h3><p>2026년 12월 공포된 소득세법 개정은 프리랜서 3.3%를 2.2%로 낮췄고, 일용근로소득의 하루 15만 원 공제·6% 세율·55% 세액공제를 바꾼다는 내용은 확인되지 않았습니다(2026-12-23 기준). 바뀌면 이 계산기와 설명을 고칩니다.</p><p class="x1-note">이 설명은 2026-12-23에 확인한 국세청 안내로 쓴 참고용 글입니다. 실제 처리와 신고는 홈택스 안내나 국세청 126, 세무 전문가에게 확인하세요.</p></div><!--/x1-->'''
INFO = f'''<section class="info" aria-label="{TITLE} 설명">
<h2>이 계산기로 알 수 있는 것</h2><p>일용직 일당에서 떼는 소득세·지방소득세·고용보험과 실제로 손에 쥐는 금액, 실수령을 맞추려면 일당을 얼마로 정해야 하는지, 며칠 치를 모아서 줄 때와 그날그날 줄 때 세금이 어떻게 달라지는지 알려 줍니다.</p>
<h2>계산 방법</h2><ol><li>하루 소득세 = (일당 − 비과세 수당 − 150,000원) × 6% × 45% (원 미만 버림, 15만 원 이하면 0)</li><li>이번에 주는 소득세 = 하루 소득세 × 날수(10원 미만 버림) — 1,000원 미만이면 0원(소액부징수)</li><li>지방소득세 = 소득세 × 10% (10원 미만 버림)</li><li>고용보험 = (일당 − 비과세) × 날수 × 0.9% (10원 미만 버림)</li><li>실수령 = 일당 × 날수 − 소득세 − 지방소득세 − 고용보험</li></ol>
<h2>예시</h2><div class="ex"><p><b>입력</b> 일당 200,000원 × 5일, 모아서 한 번에, 고용보험 뗌</p><p>→ 소득세 6,750원, 지방소득세 670원, 고용보험 9,000원 → 실수령 983,580원</p><p>→ 하루씩 받는 사람이 실수령 200,000원이 되려면 일당 203,410원</p></div>
<p class="srcline">예시 숫자는 위 계산기와 같은 계산식으로 자동 계산한 값입니다.</p>
<h2>자주 묻는 질문</h2><div class="qa"><b>일용직도 3.3%를 떼나요?</b><p>아닙니다. 고용 관계가 있는 일용직은 일용근로소득으로 (일당 − 15만 원) × 6% × 45%를 떼고, 일당 18만 7천 원 이하를 하루씩 주면 떼는 세금이 없습니다. 3.3%는 고용 관계 없이 일하는 사업소득(프리랜서)에 쓰는 방식입니다.</p></div>
{X1}<h2>기준과 출처</h2><p class="srcline">{SRC}</p>
</section>
<h2>관련 해설</h2><div class="grid"><a class="card" href="/guide/withholding-3-3-calculation/"><b>프리랜서 3.3% 계산법(2027년 2.2%) — 100만 원 주면 얼마 들어가나</b><span>고용 관계 없이 일하는 사업소득은 3.3%(2027년 지급분부터 2.2%)를 뗍니다. 일용직과 무엇이 다른지 비교해 보세요.</span></a><a class="card" href="/guide/four-insurance-calculation/"><b>4대보험 계산법 — 월급 300만 원이면 얼마 빠지나</b><span>계속 일하는 직원으로 바뀌면 국민연금·건강보험까지 붙습니다. 월급 기준 공제액과 사업주 부담을 확인하세요.</span></a></div>
<!--l1--><h3 class="l1-h">이 계산기 관련 해설 더 보기 (1)</h3><ul class="l1-more"><li><a href="/guide/which-calculator/">어떤 계산기를 써야 하나 — 셀러·사장님 계산기 고르는 법</a></li></ul><!--/l1-->
<h2>같이 쓰는 계산기</h2><div class="grid"><a class="card" href="/calc/wage/"><b>시급·월급</b><span>시급으로 일당·주휴수당 포함 월급 환산</span></a><a class="card" href="/calc/withholding-3-3/"><b>프리랜서 3.3% 원천징수</b><span>고용 관계 없는 외주비라면 이쪽</span></a><a class="card" href="/calc/four-insurance/"><b>4대보험료</b><span>계속 일하는 직원의 월급 공제·총 인건비</span></a></div>'''
i = t.index('<section class="info"'); j = t.index('</main>')
t = t[:i] + INFO + t[j:]
assert 'other-income' not in t, '옛 주소 남음'
wr(P('calc', SLUG, 'index.html'), t)

# ---------------- 3) sitemap ----------------
sm = P('sitemap.xml'); s = rd(sm)
m = re.search(r'<url><loc>https://delocalc.com/calc/other-income/</loc><lastmod>[0-9-]+</lastmod></url>', s)
assert m or f'/calc/{SLUG}/' in s
s = once(s, f'/calc/{SLUG}/', m.group(0) if m else 'x', (m.group(0) if m else '') + f'<url><loc>https://delocalc.com/calc/{SLUG}/</loc><lastmod>2026-12-23</lastmod></url>', 'sitemap')
s = re.sub(r'(<loc>https://delocalc.com/calc/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-23', s)
wr(sm, s)

# ---------------- 4) 홈 ----------------
hp = P('index.html'); h = rd(hp)
OC = '<a class="card" href="/calc/other-income/"><b>기타소득 8.8%</b><span>강연료·원고료에서 떼는 세금, 과세최저한</span></a>'
NC = f'<a class="card" href="/calc/{SLUG}/"><b>일용직 세금</b><span>일당에서 떼는 세금·고용보험과 실수령</span></a>'
h = once(h, f'href="/calc/{SLUG}/"', OC, OC + NC, 'home card')
h = once(h, f"'/calc/{SLUG}/':", "'/calc/other-income/':", f"'/calc/{SLUG}/':'일용직 일용근로 일당 세금 원천징수 노가다 단기 알바 소액부징수 15만 6% 고용보험 실수령','/calc/other-income/':", 'home alias')
h = h.replace('무료 계산기 31개와 해설', '무료 계산기 32개와 해설').replace('공식 출처 기준 무료 계산기 31개"', '공식 출처 기준 무료 계산기 32개"')
# 묶음 배지 숫자 = 실제 카드 수(o1 때 세금 6개로 남아 있던 것도 같이 바로잡음)
h = re.sub(r'(<h2 id="\w+">(?:(?!</h2>).)*?)<span class="badge">\d+개</span></h2>(.*?)(?=<h2|</main>)',
           lambda mm: mm.group(1) + f'<span class="badge">{len(re.findall(chr(99)+"lass=\"card\" href=\"/calc/", mm.group(2)))}개</span></h2>' + mm.group(2), h, flags=re.S)
wr(hp, h)

# ---------------- 5) 계산기 목록(/calc/) ----------------
cp = P('calc', 'index.html'); c = rd(cp)
c = c.replace('셀러·사장님 계산기 31개', '셀러·사장님 계산기 32개').replace('<p class="lead">계산기 31개를', '<p class="lead">계산기 32개를')
OL = '<section class="d2c"><a class="card" href="/calc/other-income/"><b>기타소득 8.8%</b><span>강연료·원고료에서 떼는 세금, 과세최저한</span></a><ul class="d2g"><li><a href="/guide/withholding-3-3-calculation/">프리랜서 3.3% 계산법(2027년 2.2%) — 100만 원 주면 얼마 들어가나</a></li></ul></section>'
NL = f'<section class="d2c"><a class="card" href="/calc/{SLUG}/"><b>일용직 세금</b><span>일당에서 떼는 소득세·고용보험과 실수령, 모아서 줄 때 차이</span></a></section>'
if f'href="/calc/{SLUG}/"' not in c:
    assert c.count(OL) == 1, 'calc list other-income'
    c = c.replace(OL, OL + '\n' + NL)
    c = c.replace('원천징수 <span class="badge">6개</span>', '원천징수 <span class="badge">7개</span>')
    c = c.replace('"numberOfItems":31,', '"numberOfItems":32,')
    m = re.search(r'\{"@type":"ListItem","position":(\d+),"url":"https://delocalc.com/calc/other-income/","name":"기타소득 8.8%"\}', c)
    assert m, 'ItemList other-income'
    # 맨 끝 위치 번호로 추가(순서는 목록 안 위치와 무관)
    last = max(int(x) for x in re.findall(r'"position":(\d+),"url":"https://delocalc.com/calc/', c))
    k = c.index(']', c.index('"@type":"ItemList"'))
    c = c[:k] + f',{{"@type":"ListItem","position":{last+1},"url":"https://delocalc.com/calc/{SLUG}/","name":"일용직 세금"}}' + c[k:]
wr(cp, c)

# ---------------- 6) 소개·3.3%·고르는 법에서 연결 ----------------
abp = P('about', 'index.html'); ab = rd(abp)
ab = ab.replace('지금 계산기 31개와', '지금 계산기 32개와'); wr(abp, ab)
wp = P('calc', 'withholding-3-3', 'index.html'); w = rd(wp)
if f'href="/calc/{SLUG}/"' not in w:
    w = w.replace('<h2>같이 쓰는 계산기</h2><div class="grid">', f'<h2>같이 쓰는 계산기</h2><div class="grid"><a class="card" href="/calc/{SLUG}/"><b>일용직 세금</b><span>고용 관계가 있는 일용직은 3.3%가 아니라 일용근로소득으로</span></a>', 1)
    assert f'href="/calc/{SLUG}/"' in w, '3.3 link'
wr(wp, w)
gp = P('guide', 'which-calculator', 'index.html'); g = rd(gp)
g = once(g, f'href="/calc/{SLUG}/"', '<a href="/calc/other-income/">기타소득 8.8%</a></td>', f'<a href="/calc/other-income/">기타소득 8.8%</a>, <a href="/calc/{SLUG}/">일용직 세금</a></td>', 'which link')
wr(gp, g)
print('patch-n1 ok')

# ---------------- 7) 3.3% 해설의 '일용직' 문장에서 연결(관점 ⑥) ----------------
gp2 = P('guide', 'withholding-3-3-calculation', 'index.html'); g2 = rd(gp2)
g2 = once(g2, f'href="/calc/{SLUG}/"', '(<a href="/calc/other-income/">강연료 등 8.8%</a>)·일용직은 방식이 다릅니다.',
          f'(<a href="/calc/other-income/">강연료 등 8.8%</a>)·<a href="/calc/{SLUG}/">일용직</a>은 방식이 다릅니다.', '3.3 guide link')
wr(gp2, g2)
print('patch-n1 7) ok')

# ---------------- 8) 시급·월급 계산기 '같이 쓰는 계산기'에 연결(관점 ⑥) ----------------
wgp = P('calc', 'wage', 'index.html'); wg = rd(wgp)
if f'href="/calc/{SLUG}/"' not in wg:
    o = '<h2>같이 쓰는 계산기</h2><div class="grid"><a class="card" href="/calc/four-insurance/">'
    assert wg.count(o) == 1, 'wage grid'
    wg = wg.replace(o, f'<h2>같이 쓰는 계산기</h2><div class="grid"><a class="card" href="/calc/{SLUG}/"><b>일용직 세금</b><span>하루 일당으로 주면 떼는 세금·고용보험과 실수령</span></a><a class="card" href="/calc/four-insurance/">')
wr(wgp, wg)
print('patch-n1 8) ok')

# ---------------- 9) 기준·출처 쪽(/sources/) — 12/10 이후 더한 계산기 출처가 빠져 있던 것 보충(관점 ⑤·①) ----------------
sp = P('sources', 'index.html'); so = rd(sp)
LAWR = 'https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=001565&amp;chrClsCd=010102'
ADD = (f'<div class="src"><b>프리랜서(인적용역 사업소득) 원천징수 3% + 지방소득세 0.3%, 2027-01-01 지급분부터 2% + 0.2%</b><span>소득세법 제129조제1항제3호 · 법률 제22151호(2026-12-22 공포) · 확인일 2026-12-22</span><a href="{LAWR}" rel="nofollow noopener" target="_blank">www.law.go.kr 소득세법 개정문</a></div>\n'
       f'<div class="src"><b>기타소득 원천징수 20%(강연료·원고료 등 필요경비 60% → 8.8%), 과세최저한 건별 5만 원</b><span>소득세법 제129조제1항제6호·제84조, 시행령 제87조 · 확인일 2026-12-22</span><a href="{LAWR}" rel="nofollow noopener" target="_blank">www.law.go.kr 소득세법 개정문</a></div>\n'
       f'<div class="src"><b>일용근로소득 원천징수 (일당 − 15만 원) × 6% × (1 − 55%), 1,000원 미만 안 뗌(지급금액 기준)</b><span>국세청 일용근로소득 원천징수 안내 · 확인일 2026-12-23</span><a href="{NTS}" rel="nofollow noopener" target="_blank">www.nts.go.kr 일용근로소득</a></div>\n')
if '일용근로소득 원천징수 (일당' not in so:
    o = '<div class="src"><b>토스쇼핑 판매 수수료'
    assert so.count(o) == 1, 'sources anchor'
    so = so.replace(o, ADD + o)
so = so.replace('<b>고용보험 실업급여 1.8%(노사 절반)</b><span>고용노동부 고용보험기금 개요 · 확인일 2026-12-10</span>',
                '<b>고용보험 실업급여 1.8%(노사 절반) · 사업주 고용안정·직업능력개발 0.25~0.85%(사업장 규모별)</b><span>고용노동부 고용보험료율 · 확인일 2026-12-23</span>')
so = so.replace('<span>금융위원회 보도자료 · 확인일 2026-12-09</span>', '<span>금융위원회 보도자료 · 2026-08-11 하반기 영세·중소가맹점 선정 때 요율 변동 없음 · 확인일 2026-12-23</span>')
wr(sp, so)
print('patch-n1 9) ok')
