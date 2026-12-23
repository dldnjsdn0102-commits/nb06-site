#!/usr/bin/env python3
# patch-n27 — 새 계산기 '연장·야간·휴일수당' (관점 ⑫, 계산기 고도화방 2026-12-24)
# 사용: python3 build-src/patch-n27.py <사이트 폴더>   (여러 번 돌려도 같음)
# 근거(12/24 확인): 근로기준법 제56조 — 연장근로 통상임금 50% 이상 가산, 휴일근로 8시간 이내 50%·8시간 초과 100%,
#   야간근로(오후 10시~오전 6시) 50% 가산(찾기쉬운 생활법령정보). 제53조 연장 1주 12시간 한도.
#   상시 4명 이하 사업장은 제56조 가산 적용 안 됨(근로기준법 제11조제2항·시행령 별표1) — 일한 시간 임금(100%)은 줘야 함.
#   한 달 환산은 시급·월급 탭과 같은 365÷7÷12주.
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

SLUG = 'overtime-pay'
TITLE = '연장·야간·휴일수당 계산기'
LEAD = '시급과 일한 시간으로 연장·야간·휴일근로 가산수당과 한 달 합계, 5인 미만 사업장 차이'
DESC_META = '연장·야간·휴일근로수당 계산. 연장·휴일(8시간 이내)은 시급의 1.5배, 휴일 8시간 넘으면 2배, 밤 10시~아침 6시는 50% 더. 2026년 시급 10,320원이면 연장 1시간 15,480원. 5인 미만은 가산 없음. 무료, 입력값 저장 안 함.'
EASY = 'https://www.easylaw.go.kr/CSA/template/hwp/csm/2042/3-1-1-1/parsed/content.view.html'
SRC = ('근로기준법 제56조: 연장근로 통상임금의 50% 이상 가산 · 휴일근로 8시간 이내 50%, 8시간 초과 100% · 야간근로(오후 10시~오전 6시) 50% · '
       '제53조 연장근로 1주 12시간 한도 · 상시 4명 이하 사업장은 가산 규정 적용 제외(제11조, 시행령 별표1 — 일한 시간 임금은 지급) · 한 달 = 365÷7÷12주 · '
       f'출처 <a href="{EASY}" target="_blank" rel="noopener">찾기쉬운 생활법령정보(법제처) 연장·야간·휴일근로</a> · 확인일 2026-12-24')

# ---------------- 1) app/index.html ----------------
ap = P('app', 'index.html'); a = rd(ap)
a = once(a, 'data-t="ovt"', '<button role="tab" aria-selected="false" data-t="wage">시급·월급</button>\n',
         '<button role="tab" aria-selected="false" data-t="wage">시급·월급</button>\n<button role="tab" aria-selected="false" data-t="ovt">연장·야간·휴일수당</button>\n', 'tab')
SEC = f'''<section class="calc" id="ovt"><!-- n27 -->
<div class="inp">
<label for="ov_h">시급 (통상시급)<span class="hint">기본 시급. 월급제면 월 통상임금 ÷ 209시간(주 40시간 기준)</span></label><input id="ov_h" inputmode="numeric" value="10,320">
<label>사업장 규모<span class="hint">상시 근로자 수(사장 본인 제외)</span></label>
<div class="seg" id="ov_s"><button aria-pressed="true" data-v="5">5인 이상</button><button aria-pressed="false" data-v="4">5인 미만</button></div>
<label>시간을 어떻게 넣나요</label>
<div class="seg" id="ov_p"><button aria-pressed="true" data-v="w">한 주 시간</button><button aria-pressed="false" data-v="m">한 달 시간</button></div>
<label for="ov_e">연장근로 시간<span class="hint">하루 8시간 또는 주 40시간을 넘겨 일한 시간(휴일에 일한 시간은 빼고)</span></label><input id="ov_e" inputmode="decimal" value="5">
<label for="ov_n">야간근로 시간<span class="hint">밤 10시~아침 6시에 일한 시간 전부. 연장·휴일과 겹쳐도 여기에 또 넣습니다</span></label><input id="ov_n" inputmode="decimal" value="0">
<label for="ov_d">휴일근로 시간 (8시간까지)<span class="hint">주휴일·공휴일 등 쉬는 날 일한 시간 중 하루 8시간까지</span></label><input id="ov_d" inputmode="decimal" value="0">
<label for="ov_x">휴일근로 8시간 넘은 시간<span class="hint">쉬는 날 하루 8시간을 넘겨 일한 시간</span></label><input id="ov_x" inputmode="decimal" value="0">
</div>
<div class="out" aria-live="polite">
<div class="cap" id="ov_ttl">한 달 가산 포함 수당 (세전)</div>
<div class="big" id="ov_out">0원</div>
<div class="cap" id="ov_cap"></div>
<div class="rows" id="ov_rows"></div>
<div class="src">{SRC}</div>
<button class="copy" data-copy="ov">엑셀 수식 복사</button>
</div>
</section>

'''
a = once(a, '<section class="calc" id="ovt">', '<section class="calc" id="adc">', SEC + '<section class="calc" id="adc">', 'section')
CALC = ("  ovt:function(h,ext,night,hol,holx,size,per){var H=Math.max(+h||0,0),c=function(x){return Math.min(Math.max(+x||0,0),744)},e=c(ext),n=c(night),d=c(hol),x=c(holx),sm=size==='4',r=sm?0:0.5,rx=sm?0:1,m=per==='m'?1:365/84;"
        "var ep=H*e*(1+r),np=H*n*r,dp=H*d*(1+r),xp=H*x*(1+rx),wk=ep+np+dp+xp,prem=H*(e*r+n*r+d*r+x*rx);var F=function(v){return Math.floor(v+1e-6)};"
        "return{h:H,ext:e,night:n,hol:d,holx:x,small:sm,per:per==='m'?'m':'w',ep:F(ep),np:F(np),dp:F(dp),xp:F(xp),total:F(wk),prem:F(prem),base:F(wk)-F(prem),month:F(wk*m),monthPrem:F(prem*m),over12:per!=='m'&&!sm&&e+d+x>12,rate:{ext:F(H*(1+r)),night:F(H*r),hol:F(H*(1+r)),holx:F(H*(1+rx))}}},\n")
i = a.index('  dwt:function('); j = a.index('\n', i) + 1
if '  ovt:function(' not in a: a = a[:j] + CALC + a[j:]
a = once(a, "ovs:'5'", "dwm:'gross',dwp:'once',dwe:'1',", "dwm:'gross',dwp:'once',dwe:'1',ovs:'5',ovp:'w',", 'st')
a = once(a, "seg('ov_s','ovs')", "seg('dw_m','dwm');seg('dw_p','dwp');seg('dw_e','dwe');", "seg('dw_m','dwm');seg('dw_p','dwp');seg('dw_e','dwe');seg('ov_s','ovs');seg('ov_p','ovp');", 'seg')
RUN = r'''  /*n27*/{const ov=Calc.ovt(N($('ov_h').value),N($('ov_e').value),N($('ov_n').value),N($('ov_d').value),N($('ov_x').value),st.ovs,st.ovp);
  $('ov_ttl').textContent='한 달 가산 포함 수당 (세전)';
  $('ov_out').textContent=won(ov.month);
  $('ov_cap').textContent=(ov.small?'5인 미만 사업장 — 가산(50%·100%) 없이 일한 시간만큼 시급으로 계산했습니다':'이 중 가산수당(50%·100% 더 주는 몫) '+won(ov.monthPrem))+(ov.over12?' · 연장+휴일 '+(ov.ext+ov.hol+ov.holx)+'시간 — 주 12시간 연장 한도를 넘는지 확인하세요':'');
  $('ov_rows').innerHTML=row('시급',won(ov.h))+row('연장 1시간 ('+(ov.small?'1배':'1.5배')+')',won(ov.rate.ext))+row('연장수당 ('+ov.ext+'시간)',won(ov.ep))+row('야간 가산 ('+ov.night+'시간 × '+(ov.small?'0%':'50%')+')',won(ov.np))+row('휴일수당 8시간까지 ('+ov.hol+'시간)',won(ov.dp))+row('휴일 8시간 초과 ('+ov.holx+'시간 × '+(ov.small?'1배':'2배')+')',won(ov.xp))+row(ov.per==='m'?'한 달 합계':'한 주 합계',won(ov.total))+(ov.per==='m'?'':row('한 달 환산 (×4.345주)',won(ov.month)));
  copies.ov='연장수당: =시급*연장시간*'+(ov.small?'1':'1.5')+'\n야간 가산: =시급*야간시간*'+(ov.small?'0':'0.5')+'\n휴일수당(8시간까지): =시급*휴일시간*'+(ov.small?'1':'1.5')+'\n휴일 8시간 초과: =시급*초과시간*'+(ov.small?'1':'2')+'\n'+(ov.per==='m'?'한 달 합계: =연장수당+야간가산+휴일수당+휴일초과':'한 주 합계: =연장수당+야간가산+휴일수당+휴일초과\n한 달 환산: =ROUNDDOWN(한주합계*365/7/12,0)');}
'''
k = a.index('  /*n1*/{const dw=')
if '/*n27*/' not in a: a = a[:k] + RUN + a[k:]
a = once(a, "ovt:['연장·야간·휴일수당'", "  dwt:['일용직 세금'",
         "  ovt:['연장·야간·휴일수당','시급과 일한 시간으로 연장·야간·휴일근로 가산수당을 계산합니다. 휴일 8시간 초과 2배, 야간 50% 가산, 5인 미만 사업장(가산 없음)도 고를 수 있습니다.'],\n  dwt:['일용직 세금'", 'DESC')
a = once(a, '연장·야간·휴일 수당은 연장·야간·휴일수당 탭에서', '<span data-t="wage">연장·야간·휴일 수당, 4대보험·세금 공제는 넣지 않았습니다.',
         '<span data-t="wage">연장·야간·휴일 수당은 연장·야간·휴일수당 탭에서 계산하고, 4대보험·세금 공제는 넣지 않았습니다.', 'wage note')
NOTE = ('<span data-t="ovt">연장·야간·휴일수당 탭은 근로기준법 제56조의 최소 가산율만 계산합니다 — 회사 규정·단체협약이 더 많이 주기로 했으면 그 기준이 우선이고, '
        '포괄임금·고정 연장수당, 단시간 근로자의 계약 시간 초과분, 통상임금에 넣을 수당 판단, 4대보험·세금 공제는 넣지 않았습니다.</span> ')
a = once(a, '<span data-t="ovt">', '<span data-t="dwt">일용직 세금 탭은', NOTE + '<span data-t="dwt">일용직 세금 탭은', 'note')
a = once(a, "oh.value==='10,320'", "var wh=$('w_h');if(wh&&wh.value==='10,320')wh.value='10,700';",
         "var wh=$('w_h');if(wh&&wh.value==='10,320')wh.value='10,700';var oh=$('ov_h');if(oh&&oh.value==='10,320')oh.value='10,700';", 'y27')
wr(ap, a)

# ---------------- 2) calc/overtime-pay/index.html (일용직 쪽 틀) ----------------
t = rd(P('calc', 'daily-worker-tax', 'index.html'))
OLD_T = '일용직 세금 계산기'
OLD_D = re.search(r'<meta name="description" content="([^"]+)"', t).group(1)
OLD_L = '일당에서 떼는 소득세·지방소득세·고용보험과 실수령액, 실수령을 맞춘 일당'
t = t.replace(OLD_D, DESC_META).replace(OLD_T, TITLE).replace(OLD_L, LEAD).replace('/calc/daily-worker-tax/', f'/calc/{SLUG}/')
t = t.replace('embed=1&amp;t=dwt"', 'embed=1&amp;t=ovt"')
X1 = '''<!--x1--><div class="x1"><h2>실제 숫자로 풀어 보기</h2><h3>예시 1 — 평일에 매주 5시간 더 일하는 직원</h3><p>2026년 최저시급 10,320원을 받는 직원이 하루 8시간·주 40시간을 채우고 매주 5시간을 더 일했다면, 그 5시간은 연장근로입니다. 시급의 1.5배인 15,480원씩 5시간이라 한 주 77,400원이고, 이 중 25,800원이 법이 정한 가산분입니다. 한 달로 환산하면(× 365 ÷ 7 ÷ 12 = 약 4.345주) 336,321원이 기본 월급에 더 붙습니다.</p><h3>예시 2 — 같은 조건인데 직원이 4명인 가게</h3><p>상시 근로자가 4명 이하인 사업장은 근로기준법 제56조의 가산 규정이 적용되지 않습니다. 그래서 같은 5시간이라도 1.5배가 아니라 시급 그대로 10,320원 × 5시간 = 51,600원, 한 달 224,214원입니다. 가산이 없다는 뜻이지 일한 시간을 공짜로 써도 된다는 뜻은 아닙니다. 일한 시간의 임금은 그대로 줘야 하고, 최저임금도 지켜야 합니다.</p><h3>예시 3 — 밤 10시부터 아침 6시까지 일하는 편의점 야간 근무</h3><p>밤 10시부터 아침 6시까지 하루 8시간, 주 5일 일하는 사람은 연장근로는 없지만 40시간 전부가 야간근로입니다. 기본 시급은 이미 계약한 임금에 들어 있으니 야간 칸에는 '더 주는 50%'만 계산합니다. 10,320원 × 50% × 40시간 = 한 주 206,400원, 한 달 896,857원입니다. 휴게시간 1시간을 밤에 쉬었다면 그 시간은 일한 시간이 아니므로 빼고 넣으세요.</p><h3>예시 4 — 연장과 야간이 겹친 날</h3><p>아침 9시에 출근해 저녁 6시(휴게 1시간)에 끝나야 할 직원이 밤 11시까지 남았다면 연장은 5시간이고, 그중 밤 10~11시 1시간은 야간이기도 합니다. 연장 5시간 × 15,480원 = 77,400원에 야간 가산 1시간 × 5,160원이 더해져 82,560원입니다. 겹친 1시간은 시급의 2배(20,640원)를 받는 셈입니다. 계산기에서는 연장 칸에 5, 야간 칸에 1을 넣으면 됩니다.</p><h3>예시 5 — 쉬는 날 10시간 일했을 때</h3><p>주휴일에 10시간을 일했다면 8시간까지는 1.5배, 8시간을 넘은 2시간은 2배입니다. 15,480원 × 8시간 = 123,840원과 20,640원 × 2시간 = 41,280원을 더해 165,120원입니다. 휴일근로는 연장근로와 따로 계산하므로, 휴일에 일한 시간을 연장 칸에 또 넣으면 두 번 계산됩니다.</p><h2>1시간에 얼마씩 더 주나 (5인 이상)</h2><table><tr><th>구분</th><th>2026년 10,320원</th><th>2027년 10,700원</th></tr><tr><td>연장 (1.5배)</td><td>15,480원</td><td>16,050원</td></tr><tr><td>야간 가산 (50%)</td><td>5,160원</td><td>5,350원</td></tr><tr><td>휴일 8시간까지 (1.5배)</td><td>15,480원</td><td>16,050원</td></tr><tr><td>휴일 8시간 초과 (2배)</td><td>20,640원</td><td>21,400원</td></tr></table><p>야간 가산은 이미 받는 시급 위에 더 얹는 몫이라 1배분이 빠져 있습니다. 시급이 최저임금보다 높으면 그 시급을 넣으면 됩니다.</p><h2>계산식은 어디서 나왔나</h2><p>근로기준법 제56조는 연장근로에 통상임금의 50% 이상, 휴일근로는 8시간 이내 50% 이상·8시간 초과 100% 이상, 오후 10시부터 오전 6시 사이 야간근로에 50% 이상을 더 주도록 정합니다. '이상'이므로 회사 규정이 더 많이 주기로 했다면 그 기준을 따릅니다. 연장근로 자체는 제53조에 따라 당사자가 합의하면 1주 12시간까지 할 수 있어서, 5인 이상 사업장에서 연장과 휴일근로를 합쳐 한 주 12시간을 넘게 넣으면 계산기가 한도를 확인하라고 알려 줍니다.</p><h2>자주 하는 실수</h2><ul><li>월급제 직원의 시급을 월급 ÷ 30일 ÷ 8시간으로 잡는 것: 주 40시간이면 주휴시간을 포함한 월 209시간으로 나눕니다. 300만 원이면 통상시급은 약 14,354원입니다.</li><li>식대·상여금을 무조건 빼거나 넣는 것: 통상임금에 들어가는지는 정기적·일률적으로 주는지에 따라 달라 회사마다 다릅니다. 확실하지 않으면 기본급 기준으로 보고 노무사에게 확인하세요.</li><li>휴게시간을 일한 시간에 넣는 것: 쉬는 시간은 연장·야간 시간에서 뺍니다.</li><li>주 40시간을 못 채운 주의 연장을 놓치는 것: 하루 8시간을 넘긴 시간은 그 주 전체가 40시간 미만이어도 연장근로입니다. 월요일 하루 10시간을 일했다면 2시간이 연장이고, 그 주에 하루를 쉬었더라도 달라지지 않습니다.</li><li>5인 미만인지 사장 가족이나 아르바이트를 빼고 세는 것: 상시 근로자 수는 단시간 근로자도 포함해 한 달 동안 일한 연인원을 일수로 나눠 봅니다(동거 친족만 쓰는 곳은 제외).</li></ul><h2>더 묻는 질문</h2><h3>시급제 직원이 유급 주휴일에 일하면 2.5배인가요?</h3><p>시급제는 주휴일에 쉬어도 받는 주휴수당(유급분)이 따로 있고, 그날 일하면 일한 시간의 1.5배가 더해집니다. 이 계산기는 일한 시간에 대한 몫(1.5배·2배)만 계산하니, 주휴수당은 시급·월급 계산기로 따로 확인하세요.</p><h3>공휴일도 휴일근로인가요?</h3><p>5인 이상 사업장은 관공서 공휴일과 대체공휴일이 법정 유급휴일이라, 그날 일하면 휴일근로입니다. 2026년부터 노동절(5월 1일, 예전 이름 근로자의 날)과 제헌절(7월 17일)도 공휴일에 들어갔습니다.</p><h3>포괄임금으로 연장수당을 이미 주고 있다면요?</h3><p>계약서에 정한 고정 연장수당이 실제 일한 시간으로 계산한 금액보다 적으면 차액을 줘야 한다는 것이 고용노동부 지침입니다. 이 계산기로 실제 시간을 넣어 고정 금액과 비교해 보세요.</p><p class="x1-note">이 설명은 2026-12-24에 확인한 근로기준법·찾기쉬운 생활법령정보로 쓴 참고용 글입니다. 실제 지급·분쟁은 고용노동부 상담센터(1350)나 공인노무사에게 확인하세요.</p></div><!--/x1-->'''
INFO = f'''<section class="info" aria-label="{TITLE} 설명">
<h2>이 계산기로 알 수 있는 것</h2><p>시급과 한 주(또는 한 달) 동안 일한 연장·야간·휴일 시간을 넣으면 법이 정한 가산율로 수당을 계산하고 한 달 합계와 그중 가산분을 보여 줍니다. 5인 미만 사업장을 고르면 가산 없이 일한 시간만큼만 계산합니다.</p>
<h2>계산 방법</h2><ol><li>연장수당 = 시급 × 연장시간 × 1.5 (5인 미만 1배)</li><li>야간 가산 = 시급 × 야간시간 × 0.5 (5인 미만 0) — 기본 시급은 이미 임금에 들어 있음</li><li>휴일수당 = 시급 × 휴일시간(8시간까지) × 1.5 + 시급 × 8시간 넘은 시간 × 2 (5인 미만 1배)</li><li>한 달 환산 = 한 주 합계 × 365 ÷ 7 ÷ 12 (원 미만 버림)</li></ol>
<h2>예시</h2><div class="ex"><p><b>입력</b> 시급 10,320원, 5인 이상, 한 주 연장 5시간</p><p>→ 연장 1시간 15,480원 × 5시간 = 한 주 77,400원 → 한 달 336,321원(그중 가산분 112,107원)</p><p>→ 5인 미만이면 한 주 51,600원, 한 달 224,214원</p></div>
<p class="srcline">예시 숫자는 위 계산기와 같은 계산식으로 자동 계산한 값입니다.</p>
<h2>자주 묻는 질문</h2><div class="qa"><b>연장과 야간이 겹치면 2배인가요?</b><p>네. 연장 1.5배에 야간 가산 50%가 더해져 그 시간은 시급의 2배가 됩니다. 계산기에서는 연장 칸과 야간 칸에 겹친 시간을 각각 넣습니다.</p></div>
{X1}<h2>기준과 출처</h2><p class="srcline">{SRC}</p>
</section>
<h2>관련 해설</h2><div class="grid"><a class="card" href="/guide/weekly-holiday-pay/"><b>주휴수당 계산법</b><span>주 15시간 이상이면 붙는 주휴수당. 시급제가 주휴일에 일할 때 함께 보세요.</span></a><a class="card" href="/guide/employee-total-cost/"><b>직원 한 명 총 인건비</b><span>월급에 수당·4대보험 사업주 몫·퇴직금 적립까지 더한 실제 비용을 확인하세요.</span></a></div>
<!--l1--><h3 class="l1-h">이 계산기 관련 해설 더 보기 (1)</h3><ul class="l1-more"><li><a href="/guide/which-calculator/">어떤 계산기를 써야 하나 — 셀러·사장님 계산기 고르는 법</a></li></ul><!--/l1-->
<h2>같이 쓰는 계산기</h2><div class="grid"><a class="card" href="/calc/wage/"><b>시급·월급</b><span>주휴수당 포함 기본 월급 환산</span></a><a class="card" href="/calc/four-insurance/"><b>4대보험료</b><span>수당을 더한 월급의 공제·사업주 부담</span></a><a class="card" href="/calc/severance-pay/"><b>퇴직금</b><span>연장수당도 들어가는 평균임금으로 퇴직금</span></a></div>'''
i = t.index('<section class="info"'); j = t.index('</main>')
t = t[:i] + INFO + t[j:]
assert 'daily-worker-tax' not in t and '일용' not in t, '옛 내용 남음'
wr(P('calc', SLUG, 'index.html'), t)

# ---------------- 3) sitemap ----------------
sm = P('sitemap.xml'); s = rd(sm)
if f'/calc/{SLUG}/' not in s:
    m = re.search(r'<url><loc>https://delocalc.com/calc/daily-worker-tax/</loc><lastmod>[0-9-]+</lastmod></url>', s)
    assert m, 'sitemap anchor'
    s = s.replace(m.group(0), m.group(0) + f'<url><loc>https://delocalc.com/calc/{SLUG}/</loc><lastmod>2026-12-24</lastmod></url>')
    s = re.sub(r'(<loc>https://delocalc.com/calc/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-24', s)
    s = re.sub(r'(<loc>https://delocalc.com/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-24', s)
wr(sm, s)

# ---------------- 4) 홈 ----------------
hp = P('index.html'); h = rd(hp)
m = re.search(r'<a class="card" href="/calc/wage/">.*?</a>', h)
assert m, 'home wage card'
NC = f'<a class="card" href="/calc/{SLUG}/"><b>연장·야간·휴일수당</b><span>시급 1.5배·2배·야간 50% 가산, 5인 미만 차이</span></a>'
h = once(h, f'href="/calc/{SLUG}/"', m.group(0), m.group(0) + NC, 'home card')
h = once(h, f"'/calc/{SLUG}/':", "'/calc/daily-worker-tax/':", f"'/calc/{SLUG}/':'연장근로수당 야간수당 휴일수당 가산수당 초과근무 잔업 야근 특근 1.5배 2배 통상시급 5인 미만','/calc/daily-worker-tax/':", 'home alias')
h = h.replace('무료 계산기 32개와 해설', '무료 계산기 33개와 해설').replace('공식 출처 기준 무료 계산기 32개"', '공식 출처 기준 무료 계산기 33개"')
h = re.sub(r'(<h2 id="\w+">(?:(?!</h2>).)*?)<span class="badge">\d+개</span></h2>(.*?)(?=<h2|</main>)',
           lambda mm: mm.group(1) + f'<span class="badge">{len(re.findall(chr(99)+"lass=\"card\" href=\"/calc/", mm.group(2)))}개</span></h2>' + mm.group(2), h, flags=re.S)
wr(hp, h)

# ---------------- 5) 계산기 목록(/calc/) ----------------
cp = P('calc', 'index.html'); c = rd(cp)
if f'href="/calc/{SLUG}/"' not in c:
    c = c.replace('셀러·사장님 계산기 32개', '셀러·사장님 계산기 33개').replace('<p class="lead">계산기 32개를', '<p class="lead">계산기 33개를')
    m = re.search(r'<section class="d2c"><a class="card" href="/calc/wage/">.*?</section>', c)
    assert m, 'calc list wage'
    c = c.replace(m.group(0), m.group(0) + '\n' + f'<section class="d2c"><a class="card" href="/calc/{SLUG}/"><b>연장·야간·휴일수당</b><span>시급과 시간으로 가산수당·한 달 합계, 5인 미만 차이</span></a><ul class="d2g"><li><a href="/guide/weekly-holiday-pay/">주휴수당 계산법</a></li></ul></section>')
    c = c.replace('"numberOfItems":32,', '"numberOfItems":33,')
    last = max(int(x) for x in re.findall(r'"position":(\d+),"url":"https://delocalc.com/calc/', c))
    k = c.index(']', c.index('"@type":"ItemList"'))
    c = c[:k] + f',{{"@type":"ListItem","position":{last+1},"url":"https://delocalc.com/calc/{SLUG}/","name":"연장·야간·휴일수당"}}' + c[k:]
    # 묶음 배지 = 실제 카드 수
    def fix(mm):
        body = mm.group(3)
        return mm.group(1) + str(len(re.findall(r'<section class="d2c"><a class="card" href="/calc/', body))) + mm.group(2) + body
    c = re.sub(r'(<h2[^>]*>(?:(?!</h2>).)*?<span class="badge">)\d+(개</span></h2>)((?:(?!<h2).)*)', fix, c, flags=re.S)
wr(cp, c)

# ---------------- 6) 소개·고르는 법·시급 계산기·퇴직금에서 연결 ----------------
abp = P('about', 'index.html'); ab = rd(abp)
ab = ab.replace('지금 계산기 32개와', '지금 계산기 33개와'); wr(abp, ab)
gp = P('guide', 'which-calculator', 'index.html'); g = rd(gp)
if f'href="/calc/{SLUG}/"' not in g:
    m = re.search(r'<a href="/calc/wage/">[^<]*</a>', g)
    assert m, 'which wage'
    g = g.replace(m.group(0), m.group(0) + f', <a href="/calc/{SLUG}/">연장·야간·휴일수당</a>', 1)
wr(gp, g)
wgp = P('calc', 'wage', 'index.html'); wg = rd(wgp)
if f'href="/calc/{SLUG}/"' not in wg:
    o = '<h2>같이 쓰는 계산기</h2><div class="grid">'
    assert wg.count(o) == 1, 'wage grid'
    wg = wg.replace(o, o + f'<a class="card" href="/calc/{SLUG}/"><b>연장·야간·휴일수당</b><span>더 일한 시간의 1.5배·2배·야간 가산</span></a>')
wr(wgp, wg)
for sl, txt in (('severance-pay', '연장수당도 평균임금에 들어갑니다 — 3개월 치 수당 계산'), ('four-insurance', '수당을 더한 월급으로 보험료를 다시 볼 때')):
    fp = P('calc', sl, 'index.html'); f = rd(fp)
    if f'href="/calc/{SLUG}/"' not in f:
        o = '<h2>같이 쓰는 계산기</h2><div class="grid">'
        assert f.count(o) == 1, sl + ' grid'
        f = f.replace(o, o + f'<a class="card" href="/calc/{SLUG}/"><b>연장·야간·휴일수당</b><span>{txt}</span></a>')
    wr(fp, f)

# ---------------- 7) 기준·출처 ----------------
sp = P('sources', 'index.html'); so = rd(sp)
if '연장·야간·휴일근로 가산' not in so:
    ADD = f'<div class="src"><b>연장·야간·휴일근로 가산: 연장 50%, 휴일 8시간 이내 50%·초과 100%, 야간(22시~06시) 50%, 상시 4명 이하 적용 제외</b><span>근로기준법 제56조·제53조·제11조, 시행령 별표1 · 찾기쉬운 생활법령정보 · 확인일 2026-12-24</span><a href="{EASY}" rel="nofollow noopener" target="_blank">www.easylaw.go.kr 연장·야간·휴일근로</a></div>\n'
    o = '<div class="src"><b>연차 유급휴가'
    assert so.count(o) == 1, 'sources anchor'
    so = so.replace(o, ADD + o)
wr(sp, so)
print('patch-n27 ok')
