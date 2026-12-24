#!/usr/bin/env python3
"""n39: 관점 ⑩ 경쟁 비교(대출 상환) — 다른 대출 계산기에 있는데 우리에게 없던 3가지:
① 만기일시상환 선택(이자만 내다 마지막 달에 원금) ② 거치 기간(처음 몇 달 이자만 — 소상공인 정책자금 흔한 조건)
③ 회차별 상환표(갚는 돈·원금·이자·남은 원금). 원리금균등·원금균등(거치 0) 결과는 그대로. 멱등.
사용: python3 build-src/patch-n39.py [저장소 경로]"""
import sys, os
R = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(R, 'app/index.html'); h = open(p, encoding='utf-8').read(); o = h
def rep(old, new, tag):
    global h
    if tag in h: return
    assert h.count(old) == 1, (old[:60], h.count(old))
    h = h.replace(old, new)

# ① 입력칸·선택
rep('<label for="ln_n">갚는 기간 (개월)</label><input id="ln_n" inputmode="numeric" value="36">',
    '<label for="ln_n">갚는 기간 (개월)<span class="hint">거치 기간을 포함한 전체 기간</span></label><input id="ln_n" inputmode="numeric" value="36">\n'
    '<label for="ln_g" id="ln_gl">거치 기간 (개월)<span class="hint">처음에 이자만 내는 기간 — 없으면 0 (정책자금에 흔함)</span></label><input id="ln_g" inputmode="numeric" value="0"><!--n39-->',
    'id="ln_g"')
rep('<button aria-pressed="false" data-v="pr">원금균등(원금 같게)</button></div>',
    '<button aria-pressed="false" data-v="pr">원금균등(원금 같게)</button><button aria-pressed="false" data-v="bl">만기일시(마지막에 원금)</button></div>',
    'data-v="bl"')
rep('<div class="rows" id="ln_rows"></div>',
    '<div class="rows" id="ln_rows"></div>\n<details class="n39" id="ln_schd"><summary>회차별 상환표 보기</summary><div class="n39w" id="ln_sch"></div></details>',
    'id="ln_sch"')

# ② 계산식(4개 인자 호출은 예전과 같은 값)
old_calc = "  loan:function(P,rp,n,type){if(P<=0||n<=0)return null;"
new_calc = ("  loan:function(P,rp,n,type,g){if(P<=0||n<=0)return null;g=Math.max(0,Math.floor(g||0));var r0=rp/1200;"
            "if(type==='bl'){var mi=P*r0;return{first:Math.round(mi),last:Math.round(P+mi),interest:Math.round(mi*n),total:Math.round(P+mi*n),grace:0,g:0}}"
            "if(g>0){if(g>=n)return null;var m=n-g,gi=P*r0*g,base=Calc.loan(P,rp,m,type);return{first:base.first,last:base.last,interest:Math.round(gi+(base.total-P)),total:Math.round(P+gi+(base.total-P)),grace:Math.round(P*r0),g:g}}"
            "var _o=Calc._loan0(P,rp,n,type);_o.grace=0;_o.g=0;return _o},\n"
            "  loanSchedule:function(P,rp,n,type,g){var L=Calc.loan(P,rp,n,type,g);if(!L)return null;g=L.g;var r=rp/1200,bal=P,rows=[],m=n-g,eqPay=r>0?P*r/(1-Math.pow(1+r,-m)):P/m;"
            "for(var k=1;k<=n;k++){var it=bal*r,pr=0;if(type==='bl'){pr=k===n?bal:0}else if(k<=g){pr=0}else if(type==='pr'){pr=k===n?bal:P/m}else{pr=k===n?bal:eqPay-it}"
            "if(pr>bal)pr=bal;bal=bal-pr;if(Math.abs(bal)<1e-6)bal=0;rows.push([k,pr+it,pr,it,bal])}return rows},\n"
            "  _loan0:function(P,rp,n,type){if(P<=0||n<=0)return null;")
rep(old_calc, new_calc, 'loanSchedule:')

# ③ 화면 표시
old_ui = "  const ln=Calc.loan(N($('ln_p').value),N($('ln_r').value),N($('ln_n').value),st.lnt);"
new_ui = ("  /*n39*/const lnG=st.lnt==='bl'?0:N($('ln_g').value);$('ln_g').style.display=$('ln_gl').style.display=st.lnt==='bl'?'none':'';"
          "const ln=Calc.loan(N($('ln_p').value),N($('ln_r').value),N($('ln_n').value),st.lnt,lnG);")
rep(old_ui, new_ui, '/*n39*/const lnG')
rep("$('ln_cap').textContent='대출금과 기간을 0보다 크게 넣어 주세요';$('ln_rows').innerHTML=''}",
    "$('ln_cap').textContent=(lnG>0&&lnG>=N($('ln_n').value))?'거치 기간은 전체 기간보다 짧아야 해요':'대출금과 기간을 0보다 크게 넣어 주세요';$('ln_rows').innerHTML='';$('ln_sch').innerHTML=''}",
    "거치 기간은 전체 기간보다 짧아야")
old_txt = ("  else{$('ln_k').textContent=st.lnt==='pr'?'첫 달 갚는 돈':'매달 갚는 돈';$('ln_out').textContent=won(ln.first);$('ln_out').classList.remove('neg');$('ln_cap').textContent=st.lnt==='pr'?'마지막 달 '+won(ln.last)+'까지 매달 줄어듭니다':'원금과 이자를 합쳐 매달 같은 돈';\n"
           "    $('ln_rows').innerHTML=row('총 이자',won(ln.interest))+row('총 갚는 돈',won(ln.total))+row('한 달 이자 부담(평균)',won(ln.interest/N($('ln_n').value)));}")
new_txt = ("  else{const gp=ln.g>0?ln.g+'개월 거치 뒤 ':'';$('ln_k').textContent=st.lnt==='bl'?'매달 내는 이자':st.lnt==='pr'?gp+'첫 달 갚는 돈':gp+'매달 갚는 돈';$('ln_out').textContent=won(ln.first);$('ln_out').classList.remove('neg');"
           "$('ln_cap').textContent=(ln.g>0?'처음 '+ln.g+'개월은 이자만 매달 '+won(ln.grace)+' · ':'')+(st.lnt==='bl'?'마지막 달에 원금까지 '+won(ln.last):st.lnt==='pr'?'마지막 달 '+won(ln.last)+'까지 매달 줄어듭니다':'원금과 이자를 합쳐 매달 같은 돈');\n"
           "    $('ln_rows').innerHTML=row('총 이자',won(ln.interest))+row('총 갚는 돈',won(ln.total))+row('한 달 이자 부담(평균)',won(ln.interest/N($('ln_n').value)));if(window.n39sch)n39sch();}")
rep(old_txt, new_txt, "const gp=ln.g>0")
old_cp = "  copies.ln=st.lnt==='pr'?"
new_cp = ("  copies.ln=st.lnt==='bl'?'월 이자: =대출금*연이율/12\\n마지막 달: =대출금+월이자\\n총 이자: =월이자*개월':(lnG>0?'거치 기간 월 이자: =대출금*연이율/12\\n거치 뒤 상환 개월: =개월-거치개월\\n':'')+(st.lnt==='pr'?"
          "'월 원금: =대출금/'+(lnG>0?'(개월-거치개월)':'개월')+'\\n첫 달: =월원금+대출금*연이율/12\\n총 이자: ='+(lnG>0?'거치이자합+':'')+'대출금*연이율/12*('+(lnG>0?'개월-거치개월':'개월')+'+1)/2'"
          ":'월 상환액: =PMT(연이율/12,'+(lnG>0?'개월-거치개월':'개월')+',-대출금)\\n총 이자: ='+(lnG>0?'거치이자합+':'')+'월상환액*'+(lnG>0?'(개월-거치개월)':'개월')+'-대출금');/*n39cp*/void (st.lnt===\'pr\')?")
rep(old_cp, new_cp, '/*n39cp*/')

# ④ 상환표 표시(열었을 때만 그림)
css_js = ('<style>/* n39 */.n39{margin:12px 0 0;border:1px solid var(--line);border-radius:12px;padding:0 14px}.n39>summary{min-height:44px;display:flex;align-items:center;cursor:pointer;font-size:15px;font-weight:600}'
          '.n39w{max-height:420px;overflow:auto;margin:0 -14px;padding:0 14px 12px;-webkit-overflow-scrolling:touch}.n39 table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}'
          '.n39 th,.n39 td{padding:6px 4px;text-align:right;white-space:nowrap;border-bottom:1px solid var(--line)}.n39 th{position:sticky;top:0;background:#141c2e;color:#f8fafc;font-weight:600}.n39 p.n39h{display:none;margin:0 0 6px}@media(max-width:440px){.n39 p.n39h{display:block}.n39 table{font-size:13px}.n39 th,.n39 td{padding:6px 3px}}.n39 td:first-child,.n39 th:first-child{text-align:center}.n39 tfoot td{font-weight:700}.n39 p{font-size:14px;opacity:.82;margin:8px 0 0;white-space:normal}</style>'
          '<script>/* n39 */(function(){try{var d=document.getElementById("ln_schd");if(!d)return;function w(x){return Math.round(x).toLocaleString("ko-KR")}'
          'window.n39sch=function(){if(!d.open)return;var N=Calc.num,s=document.querySelector("#ln_t [aria-pressed=true]"),t=s?s.dataset.v:"eq",g=t==="bl"?0:N(document.getElementById("ln_g").value);'
          'var R=Calc.loanSchedule(N(document.getElementById("ln_p").value),N(document.getElementById("ln_r").value),N(document.getElementById("ln_n").value),t,g),el=document.getElementById("ln_sch");'
          'if(!R){el.innerHTML="";return}var sp=0,si=0,b="";for(var i=0;i<R.length;i++){var x=R[i];sp+=x[2];si+=x[3];b+="<tr><td>"+x[0]+"</td><td>"+w(x[1])+"</td><td>"+w(x[2])+"</td><td>"+w(x[3])+"</td><td>"+w(x[4])+"</td></tr>"}'
          'el.innerHTML="<p class=\\"n39h\\">표를 옆으로 밀면 남은 원금까지 보여요</p><table><thead><tr><th>회차</th><th>갚는 돈</th><th>원금</th><th>이자</th><th>남은 원금</th></tr></thead><tbody>"+b+"</tbody><tfoot><tr><td>합계</td><td>"+w(sp+si)+"</td><td>"+w(sp)+"</td><td>"+w(si)+"</td><td></td></tr></tfoot></table>'
          '<p>칸마다 원 단위로 반올림해 보여 줘서 줄을 더하면 합계와 몇 원 다를 수 있습니다. 은행은 일 단위 이자·회차별 끝수 처리가 달라 실제 상환 스케줄과 조금 다를 수 있습니다(참고용).</p>"};'
          'd.addEventListener("toggle",window.n39sch);document.addEventListener("input",function(){setTimeout(window.n39sch,0)});document.addEventListener("click",function(){setTimeout(window.n39sch,0)})}catch(e){}})();</script>\n')
if '/* n39 */' not in h:
    i = h.rfind('</body>'); assert i > 0
    h = h[:i] + css_js + h[i:]

# ⑤ 가정 문장
rep('<span data-t="ovt">연장·야간·휴일수당 탭은',
    '<span data-t="loan">대출 상환 탭은 매달 같은 이자율(연 이자율÷12)로 계산합니다 — 실제 대출은 일 단위 이자·변동금리·중도상환 수수료·보증료가 붙을 수 있어 대출 기관의 상환 스케줄이 우선입니다. 거치 기간은 처음에 이자만 내고, 남은 기간에 고른 방식으로 원금을 갚는다고 봅니다.</span> <span data-t="ovt">연장·야간·휴일수당 탭은',
    'data-t="loan">대출 상환 탭은')
if h != o: open(p, 'w', encoding='utf-8').write(h)

# ⑥ 계산기 쪽 FAQ 2곳: 이제 계산기에서 바로 고를 수 있음
q = os.path.join(R, 'calc/loan-payment/index.html'); c = open(q, encoding='utf-8').read(); c0 = c
a1 = '원금이 줄지 않아 총이자가 가장 많습니다.</p>'
if '갚는 방식에서 \'만기일시\'를' not in c:
    assert c.count(a1) == 1
    c = c.replace(a1, '원금이 줄지 않아 총이자가 가장 많습니다. 위 계산기의 갚는 방식에서 \'만기일시\'를 고르면 매달 이자와 마지막 달 금액, 회차별 상환표를 바로 볼 수 있습니다.</p>')
a2 = '남은 기간을 이 계산기의 기간 칸에 넣으면 거치 뒤 월 상환액을 볼 수 있습니다.'
if a2 in c:
    c = c.replace(a2, "위 계산기의 '거치 기간' 칸에 이자만 내는 개월 수를, '갚는 기간'에 거치 기간을 포함한 전체 개월 수를 넣으면 거치 중 이자와 거치 뒤 월 상환액을 함께 볼 수 있습니다.")
if h and c != c0: open(q, 'w', encoding='utf-8').write(c)
print('n39 app', 'changed' if h != o else 'same', '/ calc page', 'changed' if c != c0 else 'same')
