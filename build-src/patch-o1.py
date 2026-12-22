#!/usr/bin/env python3
# patch-o1 — 새 계산기 '기타소득 8.8%' (보드 행 585, 계산기 고도화방 2026-12-22)
# 사용: python3 build-src/patch-o1.py <사이트 폴더>   (여러 번 돌려도 같음)
# 요율 근거(12/22 확인): 소득세법 제21조(기타소득), 제37조·시행령 제87조(강연료 등 일시 인적용역·원고료 필요경비 60%),
#   제84조(과세최저한: 기타소득금액 건별 5만 원 이하), 제129조제1항제6호(원천징수 20%), 제14조제3항제8호(연 300만 원 이하 분리과세 선택),
#   지방소득세 = 소득세의 10%. 법률 제22151호(2026-12-22 공포) 개정문: 기타소득 원천징수세율·과세최저한 변경 없음.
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

SLUG = 'other-income'
TITLE = '기타소득 8.8% 계산기'
LEAD = '강연료·원고료에서 떼는 8.8% 세금과 실지급액, 과세최저한 여부'
DESC_META = '강연료·원고료처럼 일시적으로 받는 돈에서 떼는 기타소득세(8.8%)와 실지급액. 예: 100만 원이면 88,000원을 떼고 912,000원. 12만 5천 원 이하는 과세최저한. 무료, 입력값 저장 안 함.'
LAW = 'https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=001565&amp;chrClsCd=010102'
NTS = 'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=7701'
SRC = ('기타소득 원천징수: 소득세 = (지급액 − 필요경비) × 20%(소득세법 제129조제1항제6호) + 지방소득세 = 소득세의 10% · '
       '강연료 등 일시적 인적용역·원고료·인세 필요경비 60%(소득세법 제37조, 시행령 제87조, 실제 경비가 더 크면 실제 경비) · '
       '기타소득금액 건별 5만 원 이하 과세최저한(제84조) · 연 300만 원 이하 분리과세 선택(제14조제3항제8호) · '
       f'출처 <a href="{NTS}" target="_blank" rel="noopener">국세청 원천징수 안내</a>, '
       f'<a href="{LAW}" target="_blank" rel="noopener">국가법령정보센터 소득세법 개정문(법률 제22151호, 2026-12-22 공포 — 기타소득 세율·과세최저한 변경 없음)</a> · 확인일 2026-12-22')

# ---------------- 1) app/index.html ----------------
ap = P('app', 'index.html'); a = rd(ap)
a = once(a, 'data-t="oth"', '<button role="tab" aria-selected="false" data-t="wht">3.3% 원천징수</button>\n',
         '<button role="tab" aria-selected="false" data-t="wht">3.3% 원천징수</button>\n<button role="tab" aria-selected="false" data-t="oth">기타소득 8.8%</button>\n', 'tab')
SEC = f'''<section class="calc" id="oth"><!-- o1 -->
<div class="inp">
<label>무엇을 알고 있나요<span class="hint">강연료·원고료·심사비처럼 고용 관계 없이 일시적으로 받는 돈(기타소득)</span></label>
<div class="seg" id="ot_m"><button aria-pressed="true" data-v="gross">세전 지급액</button><button aria-pressed="false" data-v="net">실제로 받을 금액</button></div>
<label for="ot_a">금액</label><input id="ot_a" inputmode="numeric" value="1,000,000">
<label>필요경비<span class="hint">강연료·원고료·인세 등은 받은 돈의 60%를 경비로 봅니다. 상금 등 경비가 없는 소득은 '경비 없음'</span></label>
<div class="seg" id="ot_k"><button aria-pressed="true" data-v="60">60% (8.8%)</button><button aria-pressed="false" data-v="real">실제 경비</button><button aria-pressed="false" data-v="0">없음 (22%)</button></div>
<label for="ot_e" id="ot_el" style="display:none">실제 필요경비<span class="hint">증빙이 있는 경비. 60% 대상 소득은 이 금액이 60%보다 클 때만 씁니다</span></label><input id="ot_e" inputmode="numeric" value="0" hidden>
</div>
<div class="out" aria-live="polite">
<div class="cap">떼는 세금 (소득세 + 지방소득세)</div>
<div class="big" id="ot_out">0원</div>
<div class="cap" id="ot_cap"></div>
<div class="rows" id="ot_rows"></div>
<div class="src">{SRC}</div>
<button class="copy" data-copy="ot">엑셀 수식 복사</button>
</div>
</section>

'''
a = once(a, '<section class="calc" id="oth">', '<section class="calc" id="sev">', SEC + '<section class="calc" id="sev">', 'section')
CALC = ("  oth:function(a,kind,mode,e){var ee=Math.max(+e||0,0);var ex=function(g){return kind==='60'?Math.floor(g*0.6+1e-9):kind==='real'?Math.min(ee,g):0};"
        "var f=function(g){var x=ex(g),inc=g-x,free=inc<=50000,it=free?0:Math.floor(inc*0.2+1e-9),lt=Math.floor(it/10+1e-9);return{gross:g,exp:x,inc:inc,free:free,it:it,lt:lt,tax:it+lt,net:g-it-lt}};"
        "if(!(a>0))return f(0);if(mode!=='net')return f(a);var z=f(a);if(z.free)return z;var r=kind==='60'?0.088:0.22;"
        "var g0=Math.round((kind==='real'?a-r*Math.min(ee,a):a)/(1-r));var g=Math.max(a,g0-80);while(f(g).net<a)g++;return f(g)},\n")
i = a.index('  ,wht:function('); j = a.index('\n', i) + 1
if '  oth:function(' not in a: a = a[:j] + CALC + a[j:]
a = once(a, "otm:'gross'", "w3m:'gross',w3r:'3',", "w3m:'gross',w3r:'3',otm:'gross',otk:'60',", 'st')
a = once(a, "seg('ot_m','otm')", "seg('w3_r','w3r');", "seg('w3_r','w3r');seg('ot_m','otm');seg('ot_k','otk');", 'seg')
RUN = r'''  /*o1*/{const real=st.otk==='real';$('ot_e').hidden=!real;$('ot_el').style.display=real?'':'none';
  const ot=Calc.oth(N($('ot_a').value),st.otk,st.otm,N($('ot_e').value));
  $('ot_out').textContent=won(ot.tax);
  $('ot_cap').textContent=ot.free&&ot.gross>0?'기타소득금액이 5만 원 이하라 떼는 세금이 없습니다(과세최저한)':st.otm==='net'?'세전 '+won(ot.gross)+'으로 주면 '+won(ot.net)+'이 들어갑니다':'받는 사람 통장에 '+won(ot.net)+' 입금';
  const er=ot.gross>0?Math.round(ot.tax/ot.gross*1000)/10:0;
  $('ot_rows').innerHTML=row('세전 지급액',won(ot.gross))+row('필요경비',won(ot.exp))+row('기타소득금액',won(ot.inc))+row('소득세 (20%)',won(ot.it))+row('지방소득세 (소득세의 10%)',won(ot.lt))+row('실제 지급액',won(ot.net))+row('지급액 대비 세금',er.toLocaleString('ko-KR')+'%');
  copies.ot=(st.otk==='60'?'필요경비: =ROUNDDOWN(지급액*60%,0)\n':st.otk==='real'?'필요경비: =MIN(실제경비,지급액)\n':'필요경비: 0\n')+'기타소득금액: =지급액-필요경비\n소득세: =IF(기타소득금액<=50000,0,ROUNDDOWN(기타소득금액*20%,0))\n지방소득세: =ROUNDDOWN(소득세*10%,0)\n실지급액: =지급액-소득세-지방소득세';}
'''
k = a.index("  copies.w3="); k = a.index('\n', k) + 1
if '/*o1*/' not in a: a = a[:k] + RUN + a[k:]
a = once(a, "oth:['기타소득 8.8%'", "  sev:['법정 퇴직금 얼마'",
         "  oth:['기타소득 8.8%','강연료·원고료처럼 일시적으로 받는 돈에서 떼는 기타소득세(보통 8.8%)와 실제 지급액, 과세최저한 여부를 알려 줍니다.'],\n  sev:['법정 퇴직금 얼마'", 'DESC')
wr(ap, a)

# ---------------- 2) calc/other-income/index.html (3.3% 쪽 틀을 그대로 써서 같은 머리·바닥·스크립트) ----------------
t = rd(P('calc', 'withholding-3-3', 'index.html'))
OLD_T, OLD_D = '프리랜서 3.3% 원천징수 계산기', re.search(r'<meta name="description" content="([^"]+)"', t).group(1)
OLD_L = '외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액'
t = t.replace(OLD_D, DESC_META).replace(OLD_T, TITLE).replace(OLD_L, LEAD).replace('/calc/withholding-3-3/', f'/calc/{SLUG}/')
t = t.replace('embed=1&amp;t=wht"', 'embed=1&amp;t=oth"')
t = t.replace('"name":"' + TITLE + '","item"', '"name":"' + TITLE + '","item"')
X1 = '''<!--x1--><div class="x1"><h2>실제 숫자로 풀어 보기</h2><h3>예시 1 — 외부 강연료 100만 원</h3><p>회사 밖에서 한 번 강연하고 강연료 1,000,000원을 받기로 했다면, 주는 쪽은 먼저 60%인 600,000원을 필요경비로 빼고 남은 기타소득금액 400,000원에 20%를 곱해 소득세 80,000원, 그 10%인 지방소득세 8,000원을 뗍니다. 합계 88,000원을 떼고 912,000원을 보냅니다. 지급액 기준으로 보면 정확히 8.8%라서 '강연료는 8.8%'라는 말이 생겼습니다.</p><h3>예시 2 — '손에 100만 원 쥐여 드릴게요'</h3><p>강사에게 실수령 100만 원을 약속했다면 세전 금액을 거꾸로 잡아야 합니다. 1,000,000 ÷ 0.912로 대략 구한 뒤 원 미만 버림까지 맞추면 세전 1,096,490원이 나오고, 이때 떼는 세금은 96,490원입니다. 주최 측 예산은 강연료 100만 원이 아니라 약 110만 원으로 잡아야 한다는 뜻입니다.</p><h3>예시 3 — 원고료 30만 원과 13만 원</h3><p>잡지 원고료 300,000원이면 기타소득금액 120,000원, 세금 26,400원, 지급액 273,600원입니다. 원고료 130,000원이면 기타소득금액이 52,000원으로 5만 원을 조금 넘어 세금 11,440원을 뗍니다. 반대로 125,000원 이하라면 60%를 뺀 기타소득금액이 50,000원 이하가 되어 과세최저한에 걸리고, 떼는 세금 없이 전액을 보냅니다.</p><h3>예시 4 — 경비가 없는 소득과 실제 경비가 큰 소득</h3><p>필요경비를 인정받지 못하는 기타소득 500,000원이라면 금액 전체에 20%와 2%가 붙어 110,000원(22%)을 떼고 390,000원을 받습니다. 거꾸로 실제로 쓴 경비가 많은 경우, 예를 들어 2,000,000원을 받으면서 증빙된 경비가 1,500,000원이면 기타소득금액은 500,000원, 세금 110,000원, 지급액 1,890,000원입니다. 60% 대상 소득도 실제 경비가 60%보다 크면 실제 경비를 쓸 수 있습니다.</p><h2>8.8%는 어디서 나온 숫자인가</h2><p>기타소득은 소득세법 제21조에 열거된, 사업성 없이 일시적으로 생기는 소득입니다. 원천징수할 때는 받은 돈 전체가 아니라 '기타소득금액'(받은 돈 − 필요경비)에 20%를 곱합니다(제129조제1항제6호). 강연료처럼 일시적으로 인적용역을 제공하고 받는 대가, 문예·학술·미술 창작품 원작자가 받는 원고료·인세 등은 소득세법 시행령 제87조에 따라 받은 금액의 60%를 경비로 봅니다. 그래서 40% × 20% = 8%가 소득세, 그 10%인 0.8%가 지방소득세로 합계 8.8%가 됩니다. 경비 의제가 없는 소득은 22%, 80%를 경비로 보는 소득(공익법인이 주는 일정한 상금 등)은 4.4%처럼 비율이 달라집니다.</p><p>2026년 12월 22일 공포된 소득세법 개정(법률 제22151호)은 사업소득 3.3%를 2.2%로 낮췄지만, 기타소득 원천징수세율 20%와 과세최저한 5만 원은 바꾸지 않았습니다. 그래서 2027년에도 강연료 8.8% 계산은 그대로입니다.</p><h2>과세최저한과 분리과세</h2><p>기타소득금액이 건별로 5만 원 이하이면 소득세를 과세하지 않습니다(소득세법 제84조). 60% 경비 대상이면 지급액 125,000원까지가 여기에 해당합니다. '건별'이라 같은 사람에게 여러 번 줘도 건마다 따로 봅니다. 다만 한 건을 일부러 쪼개 지급하면 실질에 따라 합쳐 볼 수 있으니 계약 단위대로 처리하세요.</p><p>받는 사람 쪽에서는 1년 동안의 기타소득금액(받은 돈이 아니라 경비를 뺀 금액) 합계가 300만 원 이하이면 원천징수로 끝내는 분리과세와 다음 해 5월 종합소득세 합산 신고 중에서 고를 수 있습니다. 60% 대상이면 1년에 받은 돈 750만 원이 대략 그 경계입니다. 다른 소득이 적어 세율이 낮은 사람은 합산 신고로 떼인 세금 일부를 돌려받기도 하고, 소득이 많은 사람은 분리과세로 끝내는 편이 나을 수 있습니다. 300만 원을 넘으면 합산 신고 대상입니다.</p><table><tr><th>지급액(60% 경비)</th><th>떼는 세금</th><th>받는 돈</th></tr><tr><td>125,000원</td><td>0원(과세최저한)</td><td>125,000원</td></tr><tr><td>200,000원</td><td>17,600원</td><td>182,400원</td></tr><tr><td>500,000원</td><td>44,000원</td><td>456,000원</td></tr><tr><td>3,000,000원</td><td>264,000원</td><td>2,736,000원</td></tr></table><h2>3.3%와 8.8% 가르는 법</h2><ul><li>같은 일을 반복·계속해서 하고 그것으로 돈을 번다면 사업소득(3.3%, 2027년 지급분부터 2.2%)입니다. 전업 강사·작가·디자이너의 강연료와 원고료는 대개 사업소득입니다.</li><li>본업이 따로 있고 어쩌다 한 번 강연·기고·심사를 했다면 기타소득(8.8%)으로 보는 경우가 많습니다.</li><li>회사 직원에게 회사가 주는 강의 수당은 근로소득일 수 있습니다. 고용 관계 안에서 받는 돈인지 먼저 보세요.</li><li>어느 쪽인지 애매하면 받는 사람에게 사업자등록·업종 여부를 묻고, 판단이 어려우면 국세청 126이나 세무 전문가에게 확인하세요.</li></ul><h2>자주 하는 실수</h2><ul><li>지급액 전체에 22%를 곱하기 — 강연료·원고료라면 60%를 먼저 빼야 합니다. 경비를 빼지 않으면 세금이 2.5배로 잡힙니다.</li><li>12만 원짜리 원고료에서 세금을 떼기 — 60% 대상이면 기타소득금액이 5만 원 이하라 떼지 않습니다.</li><li>뗀 세금을 다음 달 10일까지 내지 않기 — 원천징수한 달의 다음 달 10일까지 신고·납부하고, 기타소득 지급명세서도 정해진 때까지 제출해야 합니다.</li><li>상금·사례금을 모두 8.8%로 처리하기 — 경비 의제 비율은 소득 종류마다 달라, 사례금처럼 경비가 없는 소득은 22%입니다.</li></ul><h2>더 묻는 질문</h2><h3>과세최저한이라 세금을 안 뗐으면 신고도 안 하나요?</h3><p>떼는 세금은 없어도 지급한 쪽의 지급명세서 제출 의무가 남는 경우가 있습니다. 홈택스 안내를 확인하세요.</p><h3>4대보험료도 빠지나요?</h3><p>기타소득은 근로소득이 아니라 직장 4대보험료를 떼지 않습니다. 다만 소득이 커지면 지역 건강보험료 산정에 반영될 수 있습니다.</p><h3>원 단위는 어떻게 처리하나요?</h3><p>필요경비, 소득세, 지방소득세 모두 원 미만을 버리고 계산합니다.</p><p class="x1-note">이 설명은 2026-12-22에 확인한 기준으로 쓴 참고용 글입니다. 세금·법률 판단은 국세청·홈택스 안내나 세무 전문가에게 확인하세요.</p></div><!--/x1-->'''
INFO = f'''<section class="info" aria-label="{TITLE} 설명">
<h2>이 계산기로 알 수 있는 것</h2><p>강연료·원고료·심사비처럼 일시적으로 받는 기타소득에서 떼는 세금(보통 8.8%)과 실제 지급액, 실수령을 맞춘 세전 금액, 과세최저한에 걸리는지를 알려 줍니다.</p>
<h2>계산 방법</h2><ol><li>필요경비 = 지급액 × 60% (강연료·원고료 등, 원 미만 버림) — 실제 경비가 더 크면 실제 경비, 경비가 없는 소득은 0</li><li>기타소득금액 = 지급액 − 필요경비</li><li>기타소득금액이 5만 원 이하이면 세금 0원(과세최저한)</li><li>소득세 = 기타소득금액 × 20%, 지방소득세 = 소득세 × 10% (원 미만 버림)</li><li>실지급액 = 지급액 − 소득세 − 지방소득세</li></ol>
<h2>예시</h2><div class="ex"><p><b>입력</b> 강연료 1,000,000원 (필요경비 60%)</p><p>→ 기타소득금액 400,000원 → 세금 88,000원, 실지급 912,000원</p><p>→ 실수령 1,000,000원이 되려면 세전 1,096,490원</p></div>
<p class="srcline">예시 숫자는 위 계산기와 같은 계산식으로 자동 계산한 값입니다.</p>
<h2>자주 묻는 질문</h2><div class="qa"><b>2027년에 기타소득 세율도 바뀌나요?</b><p>2026년 12월 22일 공포된 소득세법 개정(법률 제22151호)은 사업소득 원천징수를 3%에서 2%로 낮췄지만, 기타소득 원천징수세율 20%와 과세최저한(건별 5만 원)은 그대로입니다. 강연료·원고료 8.8%는 2027년에도 같습니다.</p></div>
{X1}<h2>기준과 출처</h2><p class="srcline">{SRC}</p>
</section>
<h2>관련 해설</h2><div class="grid"><a class="card" href="/guide/withholding-3-3-calculation/"><b>프리랜서 3.3% 계산법 — 100만 원 주면 얼마 들어가나</b><span>외주비 100만 원이면 소득세 3만 원 + 지방소득세 3천 원을 떼고 96만 7천 원을 보냅니다. 실수령 100만 원을 맞추려면 세전 1,034,125원.</span></a><a class="card" href="/guide/income-tax-brackets/"><b>종합소득세 구간표와 계산법 — 소득 3,000만 원이면 얼마</b><span>소득금액 3,000만 원에서 본인 기본공제 150만 원을 빼면 과세표준 2,850만 원, 15% 구간 → 종소세 301만 5천 원, 지방소득세 포함 331만 6,500원.</span></a></div>
<!--l1--><h3 class="l1-h">이 계산기 관련 해설 더 보기 (1)</h3><ul class="l1-more"><li><a href="/guide/which-calculator/">어떤 계산기를 써야 하나 — 셀러·사장님 계산기 30개 고르는 법</a></li></ul><!--/l1-->
<h2>같이 쓰는 계산기</h2><div class="grid"><a class="card" href="/calc/withholding-3-3/"><b>프리랜서 3.3% 원천징수</b><span>사업소득(반복·계속)이면 3.3%, 2027년 지급분부터 2.2%</span></a><a class="card" href="/calc/income-tax/"><b>종합소득세</b><span>합산 신고하면 세금이 얼마인지 추정</span></a><a class="card" href="/calc/four-insurance/"><b>4대보험료</b><span>직원으로 쓸 때 월급 공제·총 인건비</span></a></div>'''
i = t.index('<section class="info"'); j = t.index('</main>')
t = t[:i] + INFO + t[j:]
assert 'withholding-3-3/"' not in t.split('<section class="info"')[0], 'head에 옛 주소'
wr(P('calc', SLUG, 'index.html'), t)

# ---------------- 3) sitemap ----------------
sm = P('sitemap.xml'); s = rd(sm)
s = once(s, f'/calc/{SLUG}/', '<url><loc>https://delocalc.com/calc/withholding-3-3/</loc><lastmod>2026-12-10</lastmod></url>',
         f'<url><loc>https://delocalc.com/calc/withholding-3-3/</loc><lastmod>2026-12-10</lastmod></url><url><loc>https://delocalc.com/calc/{SLUG}/</loc><lastmod>2026-12-22</lastmod></url>', 'sitemap')
wr(sm, s)

# ---------------- 4) 홈 ----------------
hp = P('index.html'); h = rd(hp)
h = once(h, f'href="/calc/{SLUG}/"', '<a class="card" href="/calc/withholding-3-3/"><b>프리랜서 3.3% 원천징수</b><span>외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액</span></a>',
         '<a class="card" href="/calc/withholding-3-3/"><b>프리랜서 3.3% 원천징수</b><span>외주비에서 떼는 세금과 실지급액, 실수령 맞춘 세전 금액</span></a>'
         f'<a class="card" href="/calc/{SLUG}/"><b>기타소득 8.8%</b><span>강연료·원고료에서 떼는 세금, 과세최저한</span></a>', 'home card')
h = once(h, f"'/calc/{SLUG}/':", "'/calc/withholding-3-3/':'프리랜서 원천세 3.3 사업소득 외주',",
         f"'/calc/withholding-3-3/':'프리랜서 원천세 3.3 사업소득 외주','/calc/{SLUG}/':'기타소득 강연료 원고료 강의료 심사비 자문료 인세 8.8 원천징수 과세최저한',", 'home alias')
h = h.replace('무료 계산기 30개와 해설', '무료 계산기 31개와 해설').replace('공식 출처 기준 무료 계산기 30개"', '공식 출처 기준 무료 계산기 31개"')
wr(hp, h)

# ---------------- 5) 3.3% 계산기·해설·고르는 법에서 연결 ----------------
wp = P('calc', 'withholding-3-3', 'index.html'); w = rd(wp)
w = once(w, f'href="/calc/{SLUG}/"', '기타소득(8.8%)일 수 있습니다.', f'기타소득(8.8%)일 수 있습니다(<a href="/calc/{SLUG}/">기타소득 8.8% 계산기</a>).', '3.3 link')
wr(wp, w)
gp = P('guide', 'withholding-3-3-calculation', 'index.html'); g = rd(gp)
g = once(g, f'href="/calc/{SLUG}/"', '기타소득(강연료 등 8.8%)', f'기타소득(<a href="/calc/{SLUG}/">강연료 등 8.8%</a>)', 'guide link')
g = g.replace('<span>소득금액·소득공제로 종소세·지방소득세 추정</span></a></div><h2>같이 읽을 해설</h2>',
              f'<span>소득금액·소득공제로 종소세·지방소득세 추정</span></a><a class="card" href="/calc/{SLUG}/"><b>기타소득 8.8%</b><span>강연료·원고료에서 떼는 세금, 과세최저한</span></a></div><h2>같이 읽을 해설</h2>', 1) if f'<a class="card" href="/calc/{SLUG}/">' not in g else g
wr(gp, g)
cp = P('guide', 'which-calculator', 'index.html'); c = rd(cp)
c = once(c, f'href="/calc/{SLUG}/"', '<a href="/calc/withholding-3-3/">프리랜서 3.3% 원천징수</a></td>',
         f'<a href="/calc/withholding-3-3/">프리랜서 3.3% 원천징수</a>, <a href="/calc/{SLUG}/">기타소득 8.8%</a></td>', 'which link')
wr(cp, c)
print('patch-o1 ok')
