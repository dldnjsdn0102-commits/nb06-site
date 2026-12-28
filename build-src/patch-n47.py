#!/usr/bin/env python3
# patch-n47 — 새 계산기 '기한 후 신고 가산세' (관점 ⑫, 카드 1181, 계산기 고도화방 2026-12-28)
# 사용: python3 build-src/patch-n47.py <사이트 폴더>   (여러 번 돌려도 같음)
# 근거(국가법령정보센터, 확인 2026-12-28):
#   국세기본법 제47조의2(시행 2026-10-02, 법률 제21987호) 일반 무신고가산세 = 무신고납부세액 × 20%
#     (복식부기의무자·법인은 수입금액 × 1만분의 7과 큰 금액). 부정행위 40%·영세율 0.5%는 넣지 않음.
#   제48조② 기한 후 신고 감면: 법정신고기한 지난 뒤 1개월 이내 50% · 1~3개월 30% · 3~6개월 20%.
#   제47조의4·시행령 제27조의4 납부지연가산세 1일 10만분의 22 — 법정납부기한 다음 날부터 납부일까지.
#   (2026-07-01부터 '지정납부기한(고지서 기한) 뒤'는 매달 0.67% — 고지 전 자진 납부엔 해당 없음, 안내만)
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

SLUG = 'late-filing-penalty'
TITLE = '기한 후 신고 가산세 계산기'
SHORT = '기한 후 신고 가산세'
LEAD = '부가세·종합소득세를 늦게 신고·납부했을 때 무신고가산세(감면 후)와 납부지연가산세, 하루라도 빨리 내면 얼마 줄어드는지'
DESC_META = '부가세·종합소득세 기한 후 신고 가산세 계산. 무신고가산세 20%를 1개월 안에 신고하면 50%, 3개월 30%, 6개월 20% 감면, 납부지연가산세는 하루 0.022%. 세금 100만 원을 10일 늦게 내면 가산세 102,200원. 무료, 입력값 저장 안 함.'
LAW = 'https://www.law.go.kr/%EB%B2%95%EB%A0%B9/%EA%B5%AD%EC%84%B8%EA%B8%B0%EB%B3%B8%EB%B2%95'
LAWD = 'https://www.law.go.kr/%EB%B2%95%EB%A0%B9/%EA%B5%AD%EC%84%B8%EA%B8%B0%EB%B3%B8%EB%B2%95%EC%8B%9C%ED%96%89%EB%A0%B9'
SRC = ('국세기본법 제47조의2: 일반 무신고가산세 = 낼 세액 × 20%(복식부기의무자는 수입금액 × 0.07%와 큰 금액) · '
       '제48조②: 기한 후 신고 감면 1개월 이내 50%, 3개월 이내 30%, 6개월 이내 20% · '
       '제47조의4·시행령 제27조의4: 납부지연가산세 하루 0.022%(법정납부기한 다음 날부터 납부일까지) · '
       f'출처 <a href="{LAW}" target="_blank" rel="noopener">국가법령정보센터 국세기본법</a>, <a href="{LAWD}" target="_blank" rel="noopener">국세기본법 시행령</a> · 확인일 2026-12-28 · 참고용')

# ---------------- 1) app/index.html ----------------
ap = P('app', 'index.html'); a = rd(ap)
a = once(a, 'data-t="lpt"', '<button role="tab" aria-selected="false" data-t="vdue">부가세 납부액</button>\n',
         '<button role="tab" aria-selected="false" data-t="vdue">부가세 납부액</button>\n<button role="tab" aria-selected="false" data-t="lpt">기한 후 신고 가산세</button>\n', 'tab')
SEC = f'''<section class="calc" id="lpt"><!-- n47 -->
<div class="inp">
<label>세금 종류</label>
<div class="seg" id="lp_k"><button aria-pressed="true" data-v="vat">부가세</button><button aria-pressed="false" data-v="inc">종합소득세</button></div>
<label for="lp_t">신고하면 낼 세금<span class="hint">늦게 신고한 신고서의 납부할 세액(가산세 빼고)</span></label><input id="lp_t" inputmode="numeric" value="1,000,000">
<label for="lp_d">원래 신고·납부 기한<span class="hint">부가세 1월 25일·7월 25일, 종합소득세 5월 31일. 주말·공휴일이면 다음 날</span></label><input id="lp_d" type="date" value="2027-01-25">
<label for="lp_f">실제 신고·납부한 날<span class="hint">신고하고 세금도 같은 날 낸다고 계산합니다</span></label><input id="lp_f" type="date" value="2027-02-04">
<label for="lp_r">수입금액 · 선택<span class="hint">종합소득세 복식부기의무자만 — 1년 매출(수입금액). 부가세·간편장부 대상자는 0</span></label><input id="lp_r" inputmode="numeric" value="0">
</div>
<div class="out" aria-live="polite">
<div class="cap">가산세 합계 (예상)</div>
<div class="big" id="lp_out">0원</div>
<div class="cap" id="lp_cap"></div>
<div class="rows" id="lp_rows"></div>
<div class="src">{SRC}</div>
<button class="copy" data-copy="lp">엑셀 수식 복사</button>
</div>
</section>

'''
a = once(a, '<section class="calc" id="lpt">', '<section class="calc" id="adc">', SEC + '<section class="calc" id="adc">', 'section')
CALC = ("  lpt:function(tax,due,filed,rev,kind){var T=Math.max(+tax||0,0),R=kind==='inc'?Math.max(+rev||0,0):0;"
        "var p=function(s){var m=/^(\\d{4})-(\\d{2})-(\\d{2})$/.exec(s||'');return m?Date.UTC(+m[1],+m[2]-1,+m[3]):NaN},d=p(due),f=p(filed);if(isNaN(d)||isNaN(f))return null;"
        "var am=function(t,k){var x=new Date(t),y=x.getUTCFullYear(),mo=x.getUTCMonth()+k,last=new Date(Date.UTC(y,mo+1,0)).getUTCDate();return Date.UTC(y,mo,Math.min(x.getUTCDate(),last))};"
        "var fm=function(t){return new Date(t).toISOString().slice(0,10)},F=function(v){return Math.floor(v+1e-6)},m1=am(d,1),m3=am(d,3),m6=am(d,6);"
        "var one=function(ff){var days=Math.round((ff-d)/864e5);if(days<=0)return{days:0,red:0,base:0,nf:0,lp:0,total:0};var red=ff<=m1?0.5:ff<=m3?0.3:ff<=m6?0.2:0,b20=T*0.2,br=R*7/10000,base=F(Math.max(b20,br)),nf=F(base*(1-red)),lp=F(T*days*22/100000);return{days:days,red:red,base:base,nf:nf,lp:lp,total:nf+lp,useRev:br>b20}};"
        "var o=one(f),o7=one(f+7*864e5);return{tax:T,rev:R,late:o.days>0,days:o.days,red:o.red,base:o.base,nf:o.nf,cut:o.base-o.nf,lp:o.lp,total:o.total,pay:T+o.total,useRev:!!o.useRev,later:o7.total-o.total,m1:fm(m1),m3:fm(m3),m6:fm(m6),long:o.days>1825}},\n")
i = a.index('  dwt:function('); j = a.index('\n', i) + 1
if '  lpt:function(' not in a: a = a[:j] + CALC + a[j:]
a = once(a, "lpk:'vat'", "dwm:'gross',dwp:'once',dwe:'1',", "dwm:'gross',dwp:'once',dwe:'1',lpk:'vat',", 'st')
a = once(a, "seg('lp_k','lpk')", "seg('dw_m','dwm');seg('dw_p','dwp');seg('dw_e','dwe');", "seg('dw_m','dwm');seg('dw_p','dwp');seg('dw_e','dwe');seg('lp_k','lpk');", 'seg')
RUN = r'''  /*n47*/{const lp=Calc.lpt(N($('lp_t').value),$('lp_d').value,$('lp_f').value,N($('lp_r').value),st.lpk);
  if(lp===null){$('lp_out').textContent='날짜를 넣어 주세요';$('lp_cap').textContent='원래 기한과 실제 신고·납부한 날을 모두 넣어야 계산합니다';$('lp_rows').innerHTML='';copies.lp=''}
  else if(!lp.late){$('lp_out').textContent=won(0);$('lp_cap').textContent='기한 안에 신고·납부 — 무신고·납부지연 가산세가 없습니다';$('lp_rows').innerHTML=row('낼 세금',won(lp.tax))+row('1개월 안 신고 시 50% 감면',lp.m1+'까지');copies.lp=''}
  else{const pc=x=>Math.round(x*100)+'%';$('lp_out').textContent=won(lp.total);
  $('lp_cap').textContent='기한 뒤 '+lp.days+'일 · '+(lp.red?'무신고가산세 '+pc(lp.red)+' 감면 구간':'6개월이 지나 감면 없음')+(lp.later>0?' · 일주일 더 늦으면 '+won(lp.later)+' 더':'')+(lp.long?' · 아주 오래 늦은 경우는 홈택스·세무서에서 꼭 확인하세요':'');
  $('lp_rows').innerHTML=row('늦은 날수',lp.days+'일')+row(lp.useRev?'무신고 (수입금액 0.07%)':'무신고가산세 (20%)',won(lp.base))+row('신고 감면 ('+pc(lp.red)+')',lp.cut?'−'+won(lp.cut):won(0))+row('감면 후 무신고가산세',won(lp.nf))+row('납부지연 ('+lp.days+'일)',won(lp.lp))+row('세금+가산세 함께',won(lp.pay))+(lp.red?row(pc(lp.red)+' 감면 마지막 날',lp.red===0.5?lp.m1:lp.red===0.3?lp.m3:lp.m6):'');
  copies.lp='감면율: =IF(신고일<=EDATE(기한,1),0.5,IF(신고일<=EDATE(기한,3),0.3,IF(신고일<=EDATE(기한,6),0.2,0)))\n무신고가산세: =ROUNDDOWN('+(lp.useRev?'수입금액*0.0007':'세금*0.2')+'*(1-감면율),0)\n납부지연가산세: =ROUNDDOWN(세금*0.00022*(납부일-기한),0)\n가산세 합계: =무신고가산세+납부지연가산세'}}
'''
k = a.index('  /*n1*/{const dw=')
if '/*n47*/' not in a: a = a[:k] + RUN + a[k:]
a = once(a, "lpt:['기한 후 신고 가산세'", "  dwt:['일용직 세금'",
         "  lpt:['기한 후 신고 가산세','부가세·종합소득세를 늦게 신고·납부했을 때 무신고가산세(기한 후 신고 감면 반영)와 납부지연가산세를 계산하고, 일주일 더 늦으면 얼마 늘어나는지 알려 줍니다.'],\n  dwt:['일용직 세금'", 'DESC')
NOTE = ('<span data-t="lpt">기한 후 신고 가산세 탭은 세무서 고지 전에 스스로 기한 후 신고하고 같은 날 세금을 낸 경우의 일반 무신고가산세(20%)와 납부지연가산세(하루 0.022%)만 계산하며 원 미만은 버립니다 — '
        '부정행위(40%)·과소신고·영세율 과세표준 가산세, 고지서를 받은 뒤의 납부지연(2026년 7월부터 고지서 기한 뒤 매달 0.67%), 신고일과 납부일이 다른 경우, 간이과세자 납부의무 면제, 다른 가산세(세금계산서 등)는 넣지 않았습니다. 감면 구간 경계일은 세무서 판단과 다를 수 있으니 홈택스 신고서로 확인하세요.</span> ')
a = once(a, '<span data-t="lpt">', '<span data-t="dwt">일용직 세금 탭은', NOTE + '<span data-t="dwt">일용직 세금 탭은', 'note')
wr(ap, a)

# ---------------- 2) calc/late-filing-penalty/index.html (부가세 납부액 쪽 틀) ----------------
t = rd(P('calc', 'vat-payable', 'index.html'))
OLD_T = '부가세 납부액 계산기'
OLD_D = re.search(r'<meta name="description" content="([^"]+)"', t).group(1)
OLD_L = re.search(r'<p class="lead">([^<]+)</p>', t).group(1)
t = t.replace(OLD_D, DESC_META).replace(OLD_T, TITLE).replace('/calc/vat-payable/', f'/calc/{SLUG}/')
t = t.replace(f'<p class="lead">{OLD_L}</p>', f'<p class="lead">{LEAD}</p>')
t = t.replace(f'"description":"{OLD_L}"', f'"description":"{LEAD}"')
t = t.replace('embed=1&amp;t=vdue"', 'embed=1&amp;t=lpt"')
X1 = '''<!--x1--><div class="x1"><h2>실제 숫자로 풀어 보기</h2><h3>예시 1 — 부가세 100만 원을 열흘 늦게 신고·납부</h3><p>2026년 2기 부가세 확정신고 기한은 2027년 1월 25일(월)입니다. 이날을 놓치고 2월 4일에 기한 후 신고를 하면서 세금 100만 원을 같이 냈다면, 기한 다음 날부터 납부일까지 10일이 늦은 것입니다. 무신고가산세는 100만 원의 20%인 200,000원인데 한 달 안에 신고했으니 절반이 줄어 100,000원, 납부지연가산세는 100만 원 × 0.022% × 10일 = 2,200원입니다. 가산세는 모두 102,200원이고, 세금과 합쳐 1,102,200원을 냅니다. 일주일 더 늦어 2월 11일에 냈다면 납부지연가산세만 1,540원이 늘어납니다.</p><h3>예시 2 — 같은 세금을 40일 늦게</h3><p>3월 6일에 신고·납부하면 1개월이 지나 감면이 30%로 줄어듭니다. 무신고가산세 200,000원 × 70% = 140,000원, 납부지연가산세 100만 원 × 0.022% × 40일 = 8,800원으로 합계 148,800원입니다. 2월 25일과 3월 6일은 아흐레 차이지만 가산세는 4만 원 넘게 차이 납니다. 감면 구간이 바뀌는 날 직전이 가장 아까운 때입니다.</p><h3>예시 3 — 종합소득세 300만 원을 5월 31일에서 한 달 늦게</h3><p>종합소득세 신고 기한 2027년 5월 31일을 넘겨 6월 30일에 신고·납부했다면 30일이 늦었지만 '기한이 지난 뒤 1개월 이내'라서 50% 감면을 받습니다. 6월은 30일까지라 5월 31일의 한 달 뒤는 6월 30일입니다. 무신고가산세 600,000원의 절반인 300,000원에 납부지연가산세 300만 원 × 0.022% × 30일 = 19,800원이 더해져 319,800원입니다.</p><h3>예시 4 — 반년을 넘겨 버린 경우</h3><p>부가세 50만 원을 1월 25일 기한에서 8월 25일까지 미뤘다면 212일이 늦었고, 6개월(7월 25일)이 지나 감면이 없습니다. 무신고가산세 100,000원에 납부지연가산세 50만 원 × 0.022% × 212일 = 23,320원이 붙어 123,320원입니다. 납부지연가산세는 감면이 없고 하루하루 쌓이니, 늦었다면 신고 준비가 덜 됐어도 날짜를 더 끌지 않는 것이 낫습니다.</p><h3>예시 5 — 복식부기의무자는 수입금액도 봅니다</h3><p>1년 수입금액이 10억 원인 복식부기의무자가 종합소득세 50만 원을 6월 10일에 기한 후 신고·납부했다면, 세금의 20%(100,000원)와 수입금액의 0.07%(700,000원) 중 큰 금액인 700,000원이 무신고가산세 기준입니다. 한 달 안이라 절반인 350,000원, 여기에 납부지연가산세 1,100원을 더해 351,100원입니다. 세금이 적어도 매출이 크면 가산세가 커지는 구조입니다.</p><h2>언제 내느냐에 따라 (세금 100만 원, 기한 1월 25일)</h2><table><tr><th>신고·납부일</th><th>감면</th><th>가산세 합계</th></tr><tr><td>2월 4일 (10일)</td><td>50%</td><td>102,200원</td></tr><tr><td>2월 25일 (31일)</td><td>50%</td><td>106,820원</td></tr><tr><td>3월 6일 (40일)</td><td>30%</td><td>148,800원</td></tr><tr><td>4월 25일 (90일)</td><td>30%</td><td>159,800원</td></tr><tr><td>5월 5일 (100일)</td><td>20%</td><td>182,000원</td></tr><tr><td>7월 25일 (181일)</td><td>20%</td><td>199,820원</td></tr><tr><td>8월 25일 (212일)</td><td>없음</td><td>246,640원</td></tr></table><p>표의 감면 구간 끝 날짜(2월 25일·4월 25일·7월 25일)는 기한에서 1·3·6개월 뒤 같은 날로 계산했습니다.</p><h2>계산식은 어디서 나왔나</h2><p>국세기본법 제47조의2는 법정신고기한까지 신고하지 않으면 낼 세액의 20%를 무신고가산세로 매기고, 복식부기의무자는 수입금액의 1만분의 7과 비교해 큰 금액으로 정합니다. 제48조 제2항은 기한 후 신고를 한 달 안에 하면 그 가산세의 50%, 석 달 안이면 30%, 여섯 달 안이면 20%를 깎아 줍니다. 세금을 늦게 낸 데 대한 납부지연가산세는 제47조의4와 시행령 제27조의4에 따라 하루 10만분의 22(0.022%)이며, 감면 대상이 아닙니다.</p><h2>자주 하는 실수</h2><ul><li>신고만 하고 세금은 나중에 내는 것: 무신고가산세 감면은 신고일 기준이지만 납부지연가산세는 실제로 낸 날까지 계속 붙습니다.</li><li>낼 세금이 0원이면 괜찮다고 보는 것: 환급이거나 낼 세금이 없으면 무신고가산세 20% 부분도 0원이지만, 복식부기의무자는 수입금액 기준 가산세가 따로 생길 수 있습니다.</li><li>주말 기한을 놓친 줄 아는 것: 기한이 토·일요일이나 공휴일이면 다음 평일이 기한이라, 그날 낸 것은 늦은 것이 아닙니다.</li><li>고지서를 받은 뒤에도 이 방식으로 계산하는 것: 세무서가 먼저 결정·고지하면 기한 후 신고 감면을 받을 수 없고, 고지서 기한이 지나면 2026년 7월부터는 매달 0.67%로 계산합니다.</li></ul><h2>더 묻는 질문</h2><h3>간이과세자도 같은가요?</h3><p>간이과세자는 1년 매출이 납부의무 면제 기준에 못 미치면 부가세를 내지 않고, 이때는 무신고가산세도 매기지 않습니다. 그 밖에는 같은 방식이지만 낼 세액 계산이 다르니 간이과세 계산기로 세액을 먼저 확인하세요.</p><h3>세무서에서 연락이 오기 전에 내면 더 깎아 주나요?</h3><p>기한 후 신고 감면은 세무서가 세액을 결정해 알려 주기 전에 신고했을 때만 받을 수 있습니다. 연락을 기다리지 말고 홈택스에서 바로 기한 후 신고를 하는 편이 유리합니다.</p><p class="x1-note">이 설명은 2026-12-28에 국가법령정보센터에서 확인한 국세기본법·시행령으로 쓴 참고용 글입니다. 실제 가산세는 홈택스 신고서 계산이 우선이며, 판단이 어려우면 국세상담센터(126)나 세무 대리인에게 확인하세요.</p></div><!--/x1-->'''
INFO = f'''<section class="info" aria-label="{TITLE} 설명">
<h2>이 계산기로 알 수 있는 것</h2><p>신고하면 낼 세금과 원래 기한, 실제로 신고·납부한 날을 넣으면 무신고가산세를 기한 후 신고 감면(50%·30%·20%)까지 반영해 계산하고, 하루 0.022%씩 붙는 납부지연가산세와 합계, 일주일 더 늦으면 얼마가 늘어나는지 보여 줍니다.</p>
<h2>계산 방법</h2><ol><li>늦은 날수 = 실제 납부일 − 원래 기한 (기한 다음 날부터 납부일까지)</li><li>무신고가산세 = 세금 × 20% (복식부기의무자는 수입금액 × 0.07%와 큰 금액)</li><li>감면 = 기한 뒤 1개월 이내 50%, 3개월 이내 30%, 6개월 이내 20%</li><li>납부지연가산세 = 세금 × 0.022% × 늦은 날수 (감면 없음, 원 미만 버림)</li></ol>
<h2>예시</h2><div class="ex"><p><b>입력</b> 부가세 1,000,000원, 기한 2027-01-25, 2027-02-04에 신고·납부</p><p>→ 무신고가산세 200,000원 × 50% = 100,000원 + 납부지연가산세 2,200원 = 102,200원</p><p>→ 40일 늦으면(3월 6일) 148,800원</p></div>
<p class="srcline">예시 숫자는 위 계산기와 같은 계산식으로 자동 계산한 값입니다.</p>
<h2>자주 묻는 질문</h2><div class="qa"><b>하루 늦었는데도 20%를 다 내나요?</b><p>아닙니다. 한 달 안에 기한 후 신고를 하면 무신고가산세가 절반으로 줄어 낼 세금의 10%가 되고, 하루 늦은 납부지연가산세는 0.022%입니다. 늦었다는 걸 안 날 바로 신고하는 것이 가장 쌉니다.</p></div>
{X1}<h2>기준과 출처</h2><p class="srcline">{SRC}</p>
</section>
<h2>관련 해설</h2><div class="grid"><a class="card" href="/guide/seller-yearly-tax/"><b>셀러의 1년 세금</b><span>부가세·종합소득세 신고 시기와 금액을 한 해 흐름으로 확인하세요.</span></a><a class="card" href="/guide/which-calculator/"><b>어떤 계산기를 써야 하나</b><span>세금·수수료·인건비 상황별로 맞는 계산기를 고르는 법.</span></a></div>
<h2>같이 쓰는 계산기</h2><div class="grid"><a class="card" href="/calc/vat-payable/"><b>부가세 납부액</b><span>매출세액−매입세액, 환급 여부</span></a><a class="card" href="/calc/income-tax/"><b>종합소득세</b><span>소득금액·소득공제로 종소세·지방소득세 추정</span></a><a class="card" href="/calc/simplified-vat/"><b>간이과세 기준</b><span>연 매출로 간이과세 해당 여부</span></a></div>'''
i = t.index('<section class="info"'); j = t.index('</main>')
t = t[:i] + INFO + t[j:]
assert 'vat-payable/"' in t and 't=vdue' not in t and '부가세 납부액 계산기' not in t, '옛 내용'
wr(P('calc', SLUG, 'index.html'), t)

# ---------------- 3) sitemap ----------------
sm = P('sitemap.xml'); s = rd(sm)
if f'/calc/{SLUG}/' not in s:
    m = re.search(r'<url><loc>https://delocalc.com/calc/vat-payable/</loc><lastmod>[0-9-]+</lastmod></url>', s)
    assert m, 'sitemap anchor'
    s = s.replace(m.group(0), m.group(0) + f'<url><loc>https://delocalc.com/calc/{SLUG}/</loc><lastmod>2026-12-28</lastmod></url>')
    s = re.sub(r'(<loc>https://delocalc.com/calc/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-28', s)
    s = re.sub(r'(<loc>https://delocalc.com/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-28', s)
    for sl in ('vat-payable', 'simplified-vat', 'about'):
        loc = f'https://delocalc.com/{sl}/' if sl == 'about' else f'https://delocalc.com/calc/{sl}/'
        s = re.sub(r'(<loc>' + re.escape(loc) + r'</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-28', s)
wr(sm, s)

# ---------------- 4) 홈 ----------------
HOMETXT = '늦게 신고·납부한 부가세·종소세 가산세, 감면 50%·30%·20%'
hp = P('index.html'); h = rd(hp)
m = re.search(r'<a class="card" href="/calc/vat-payable/">.*?</a>', h)
assert m, 'home card'
NC = f'<a class="card" href="/calc/{SLUG}/"><b>{SHORT}</b><span>{HOMETXT}</span></a>'
h = once(h, f'href="/calc/{SLUG}/"', m.group(0), m.group(0) + NC, 'home card')
h = once(h, f"'/calc/{SLUG}/':", "'/calc/daily-worker-tax/':", f"'/calc/{SLUG}/':'가산세 무신고가산세 납부지연가산세 기한후신고 기한 후 신고 신고 늦음 납부 늦음 부가세 가산세 종소세 가산세 감면','/calc/daily-worker-tax/':", 'home alias')
h = h.replace('계산기 33개', '계산기 34개')
h = re.sub(r'(<h2 id="\w+">(?:(?!</h2>).)*?)<span class="badge">\d+개</span></h2>(.*?)(?=<h2|</main>)',
           lambda mm: mm.group(1) + f'<span class="badge">{len(re.findall(chr(99)+"lass=\"card\" href=\"/calc/", mm.group(2)))}개</span></h2>' + mm.group(2), h, flags=re.S)
wr(hp, h)

# ---------------- 5) 계산기 목록(/calc/) ----------------
cp = P('calc', 'index.html'); c = rd(cp)
if f'href="/calc/{SLUG}/"' not in c:
    c = c.replace('계산기 33개', '계산기 34개')
    m = re.search(r'<section class="d2c"><a class="card" href="/calc/vat-payable/">.*?</section>', c)
    assert m, 'calc list'
    c = c.replace(m.group(0), m.group(0) + '\n' + f'<section class="d2c"><a class="card" href="/calc/{SLUG}/"><b>{SHORT}</b><span>늦게 신고·납부했을 때 무신고·납부지연 가산세, 감면 구간</span></a><ul class="d2g"><li><a href="/guide/seller-yearly-tax/">사업자 세금 계산 — 연 매출 1.1억 셀러의 1년 부가세+종소세 예시</a></li></ul></section>')
    c = c.replace('"numberOfItems":33,', '"numberOfItems":34,')
    last = max(int(x) for x in re.findall(r'"position":(\d+),"url":"https://delocalc.com/calc/', c))
    k = c.index(']', c.index('"@type":"ItemList"'))
    c = c[:k] + f',{{"@type":"ListItem","position":{last+1},"url":"https://delocalc.com/calc/{SLUG}/","name":"{SHORT}"}}' + c[k:]
    def fix(mm):
        body = mm.group(3)
        return mm.group(1) + str(len(re.findall(r'<section class="d2c"><a class="card" href="/calc/', body))) + mm.group(2) + body
    c = re.sub(r'(<h2[^>]*>(?:(?!</h2>).)*?<span class="badge">)\d+(개</span></h2>)((?:(?!<h2).)*)', fix, c, flags=re.S)
wr(cp, c)

# ---------------- 6) 소개·고르는 법·세금 계산기에서 연결 ----------------
abp = P('about', 'index.html'); ab = rd(abp)
ab = ab.replace('계산기 33개', '계산기 34개'); wr(abp, ab)
gp = P('guide', 'which-calculator', 'index.html'); g = rd(gp)
if f'href="/calc/{SLUG}/"' not in g:
    m = re.search(r'<a href="/calc/vat-payable/">[^<]*</a>', g)
    if m: g = g.replace(m.group(0), m.group(0) + f', <a href="/calc/{SLUG}/">{SHORT}</a>', 1)
wr(gp, g)
HOMETXT = '늦게 신고·납부한 부가세·종소세 가산세, 감면 50%·30%·20%'
for sl, txt in (('vat-payable', HOMETXT), ('simplified-vat', HOMETXT)):  # 종합소득세 쪽은 이미 5장(n24 상한) — 새 쪽에서만 연결
    fp = P('calc', sl, 'index.html'); f = rd(fp)
    if f'href="/calc/{SLUG}/"' not in f:
        o = '<h2>같이 쓰는 계산기</h2><div class="grid">'
        assert f.count(o) == 1, sl + ' grid'
        f = f.replace(o, o + f'<a class="card" href="/calc/{SLUG}/"><b>{SHORT}</b><span>{txt}</span></a>')
    wr(fp, f)

# ---------------- 7) 기준·출처 ----------------
sp = P('sources', 'index.html'); so = rd(sp)
if '기한 후 신고 가산세' not in so:
    ADD = f'<div class="src"><b>기한 후 신고 가산세: 무신고가산세 20%(복식부기의무자 수입금액 0.07%와 큰 금액), 기한 후 신고 감면 1개월 50%·3개월 30%·6개월 20%, 납부지연가산세 하루 0.022%</b><span>국세기본법 제47조의2·제48조②·제47조의4, 시행령 제27조의4 · 확인일 2026-12-28</span><a href="{LAW}" rel="nofollow noopener" target="_blank">www.law.go.kr 국세기본법</a></div>\n'
    o = '<div class="src"><b>연차 유급휴가'
    assert so.count(o) == 1, 'sources anchor'
    so = so.replace(o, ADD + o)
wr(sp, so)
# which-calculator 본문에 링크를 더했으니 lastmod도(n38 --check 규칙)
s = rd(sm); s = re.sub(r'(<loc>https://delocalc.com/guide/which-calculator/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-28', s); wr(sm, s)
print('patch-n47 ok')
