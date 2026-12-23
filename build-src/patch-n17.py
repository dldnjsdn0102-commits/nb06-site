#!/usr/bin/env python3
"""patch-n17: 카드 769 — 부가세 계산기 '여러 금액 한 번에 나누기'.
엑셀 열을 붙여넣으면(줄마다 금액 하나, 쉼표·원·만 허용, 탭으로 나뉜 줄은 마지막 칸) 건별로 기존 1건 식 그대로 나눈 뒤 더한
공급가액·부가세·합계 + '모두 더해 한 번에 나눈 부가세'와의 끝수 차이 + 건별 표(엑셀에 붙여넣기용 복사).
계산식 변경 없음(Calc.vatFromTotal / vatFromSupply 재사용). 목록이 비었거나 접혀 있으면 기존 1건 계산 그대로.
함께 고친 곳: 결과 링크(s1 — textarea 포함, 1,200자 이하), 계산 근거 상자(n13 — 목록은 'N건'으로 요약). 내 기본값(u1)은 마진 칸만 다뤄 변경 불필요.
사용: python3 build-src/patch-n17.py <사이트 루트> (두 번째 실행은 바뀌는 것 없음)."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
f = os.path.join(root, 'app', 'index.html')
s = open(f, encoding='utf-8').read()
if '/* n17 */' in s:
    print('already'); sys.exit(0)

def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old[:60], s.count(old))
    s = s.replace(old, new)

# 1) 입력: 금액 칸 아래 접힌 '여러 금액' 상자
rep('<label for="v_a">금액</label><input id="v_a" inputmode="numeric" value="110,000">\n</div>',
    '<label for="v_a">금액</label><input id="v_a" inputmode="numeric" value="110,000">\n'
    '<details class="n17" id="v_md"><summary>여러 금액 한 번에 나누기</summary>'
    '<label for="v_list">금액 목록<span class="hint">줄마다 금액 하나 — 엑셀 열을 그대로 붙여넣기(쉼표·원·만 단위 OK). 위에서 고른 기준(합계/공급가)으로 나눕니다. 비우면 위 금액 1건만 계산합니다.</span></label>'
    '<textarea id="v_list" rows="6" spellcheck="false" autocomplete="off" placeholder="110,000\n55,000\n3만 3천"></textarea>'
    '</details>\n</div>')

# 2) 결과: 건별 표 자리
rep('<div class="rows" id="v_rows"></div>\n<button class="copy" data-copy="v">엑셀 수식 복사</button>',
    '<div class="rows" id="v_rows"></div>\n<div class="n17o" id="v_mo" hidden><p class="n17n" id="v_mn"></p><ol class="n17l" id="v_ml"></ol><button type="button" class="n17c" id="v_mc">건별 표 복사(엑셀에 붙여넣기)</button></div>\n<button class="copy" data-copy="v">엑셀 수식 복사</button>')

# 3) 계산: 목록이 있으면 건별 합계로
old_run = ("  const a=N($('v_a').value);const v=st.vmode==='total'?Calc.vatFromTotal(a):Calc.vatFromSupply(a);\n"
           "  $('v_out').textContent=won(v.vat);\n"
           "  $('v_rows').innerHTML=row('공급가액',won(v.supply))+row('부가세',won(v.vat))+row('합계금액',won(v.total));\n"
           "  copies.v=st.vmode==='total'?'공급가액: =ROUND(합계*10/11,0)\\n부가세: =합계-공급가액':'부가세: =ROUNDDOWN(공급가액*0.1,0)\\n합계: =공급가액+부가세';\n")
new_run = ("  /* n17 */const vml=(($('v_md')&&$('v_md').open)?vList($('v_list').value):null);const vcap=document.querySelector('#vat .out .cap');\n"
           "  if(vml&&vml.items.length){const vf=st.vmode==='total'?Calc.vatFromTotal:Calc.vatFromSupply;let S=0,V=0,T=0,A=0;const li=[];vml.items.forEach((x,i)=>{const r=vf(x);S+=r.supply;V+=r.vat;T+=r.total;A+=x;if(i<200)li.push('<li><span>'+won(x)+'</span><span>공급가 '+won(r.supply)+' · 부가세 '+won(r.vat)+'</span></li>')});\n"
           "  const one=vf(A);vcap.textContent='부가세 합계('+vml.items.length+'건)';$('v_out').textContent=won(V);\n"
           "  $('v_rows').innerHTML=row('공급가액 합계(건별)',won(S))+row('부가세 합계(건별)',won(V))+row('합계금액 합계(건별)',won(T))+row('모두 더해 한 번에 나눈 부가세',won(one.vat))+row('차이(건별 − 한 번에)',won(V-one.vat));\n"
           "  $('v_mn').textContent=(V===one.vat?'건별로 나눠도 한 번에 나눈 값과 같습니다.':'건마다 원 미만 끝수를 처리해서 한 번에 나눈 값과 '+won(Math.abs(V-one.vat))+' 차이가 납니다. 세금계산서·영수증은 장마다 세액을 따로 적으니 건별 값과 맞춰 보세요.')+(vml.bad?' 숫자로 읽지 못한 줄 '+vml.bad+'개는 뺐습니다.':'')+(vml.items.length>200?' 표는 앞 200건만 보여 줍니다(합계는 전체).':'');\n"
           "  $('v_ml').innerHTML=li.slice(0,10).join('')+(li.length>10?'<li class=\"n17m\"><details><summary>나머지 '+(li.length-10)+'건 보기</summary><ol start=\"11\">'+li.slice(10).join('')+'</ol></details></li>':'');$('v_mo').hidden=false;window.n17tsv=(st.vmode==='total'?'합계금액':'공급가액')+'\\t공급가액\\t부가세\\t합계금액\\n'+vml.items.map(x=>{const r=vf(x);return x+'\\t'+r.supply+'\\t'+r.vat+'\\t'+r.total}).join('\\n');\n"
           "  copies.v=(st.vmode==='total'?'금액이 A열(합계, A2부터)일 때 건별: 공급가액 B2: =ROUND(A2*10/11,0) · 부가세 C2: =A2-B2':'금액이 A열(공급가액, A2부터)일 때 건별: 부가세 B2: =ROUNDDOWN(A2*0.1,0) · 합계 C2: =A2+B2')+'\\n아래로 채운 뒤 합계: =SUM(B:B), =SUM(C:C)\\n모두 더해 한 번에 나눈 값과 비교: '+(st.vmode==='total'?'=SUM(A:A)-ROUND(SUM(A:A)*10/11,0)':'=ROUNDDOWN(SUM(A:A)*0.1,0)');}\n"
           "  else{if($('v_mo'))$('v_mo').hidden=true;if(vcap)vcap.textContent='부가세(세액)';\n"
           + old_run.replace('\n', '\n  ', 3).rstrip('\n') + "}\n")
rep(old_run, new_run)

# 4) 목록 읽기 함수 + 이벤트 + 복사 (Calc 정의 뒤, run 정의 앞에 둘 필요 없음: run 안에서 호출 시점에 정의돼 있으면 됨)
rep('const copies={};window.n13copies=copies;',
    "const copies={};window.n13copies=copies;\n"
    "/* n17 */function vList(t){const items=[];let bad=0;String(t||'').split(/\\r?\\n/).forEach(l=>{if(!l.trim())return;const c=l.split('\\t').map(x=>x.trim()).filter(Boolean);const cell=c.length?c[c.length-1]:'';if(!/[0-9０-９]/.test(cell)){bad++;return}const n=Calc.num(cell);if(!isFinite(n)){bad++;return}items.push(Math.round(n))});return{items:items,bad:bad}}")

# 5) 스타일
rep('</head>', '<style>/* n17 */.n17{margin:14px 0 0;border:1px solid var(--line);border-radius:12px;padding:0 14px}.n17>summary{min-height:48px;display:flex;align-items:center;cursor:pointer;font-size:17px;font-weight:600}.n17[open]{padding-bottom:12px}.n17 label{margin-top:4px}.n17 textarea{display:block;width:100%;box-sizing:border-box;min-height:150px;font:500 17px "Inter Tight","Noto Sans KR",sans-serif;line-height:1.5;padding:10px 14px;border-radius:12px;border:1px solid var(--line);background:inherit;color:var(--ink);text-align:right;resize:vertical}.n17 textarea:focus{outline:none;border-color:var(--gold,#d4af37);box-shadow:0 0 0 3px rgba(212,175,55,.3)}.n17o{margin:10px 0 0}.n17n{margin:0 0 8px;font-size:15px;line-height:1.5}.n17l{margin:0 0 8px;padding:0 0 0 2.2em;font-size:15px;line-height:1.5;font-variant-numeric:tabular-nums}.n17l li span{display:inline-block}.n17l li span+span{margin-left:8px;opacity:.85}.n17l li.n17m{list-style:none;margin-left:-2.2em}.n17m summary{min-height:44px;display:flex;align-items:center;cursor:pointer;font-weight:600}.n17m ol{padding-left:2.2em}.n17c{min-height:44px;padding:8px 14px;border-radius:10px;border:1px solid var(--line);background:transparent;color:inherit;font:600 15px "Noto Sans KR",sans-serif;cursor:pointer}</style>\n</head>')

# 6) 결과 링크(s1): textarea도 담고 되살림
rep("for(const el of sec.querySelectorAll('input[id],select[id]'))i[el.id]=el.value;",
    "for(const el of sec.querySelectorAll('input[id],select[id]'))i[el.id]=el.value;/* n17 */for(const el of sec.querySelectorAll('textarea[id]'))if(el.value.trim()&&el.value.length<=1200&&el.closest('details')&&el.closest('details').open)i[el.id]=el.value;")
rep("if(el&&sec.contains(el)&&/^(INPUT|SELECT)$/.test(el.tagName)&&typeof o.i[id]==='string'&&o.i[id].length<40)el.value=o.i[id]}",
    "if(el&&sec.contains(el)&&/^(INPUT|SELECT)$/.test(el.tagName)&&typeof o.i[id]==='string'&&o.i[id].length<40)el.value=o.i[id];else if(el&&sec.contains(el)&&el.tagName==='TEXTAREA'&&typeof o.i[id]==='string'&&o.i[id].length<=1200){el.value=o.i[id];const dd=el.closest('details');if(dd)dd.open=true}}")

# 7) 입력 이벤트: textarea·상자 열고 닫기 → run, 건별 표 복사
rep("for(const el of document.querySelectorAll('select'))if(el.id!=='f_mk'&&el.id!=='pick')el.addEventListener('change',run);",
    "for(const el of document.querySelectorAll('select'))if(el.id!=='f_mk'&&el.id!=='pick')el.addEventListener('change',run);\n"
    "/* n17 */if($('v_list')){$('v_list').addEventListener('input',run);$('v_md').addEventListener('toggle',run);$('v_mc').addEventListener('click',async()=>{const b=$('v_mc');try{await navigator.clipboard.writeText(window.n17tsv||'');b.textContent='복사했습니다 — 엑셀 A1에 붙여넣기'}catch(e){b.textContent='복사하지 못했어요 — 표를 직접 선택해 복사하세요'}setTimeout(()=>b.textContent='건별 표 복사(엑셀에 붙여넣기)',2500)})}")

# 8) 계산 근거(n13): textarea는 'N건'으로 요약
rep("for(var el of sec.querySelectorAll('.inp input[id],.inp select[id],.inp .seg')){if(el.offsetParent===null)continue;var n=lab(el);if(!n)continue;var v;if(el.classList.contains('seg'))",
    "for(var el of sec.querySelectorAll('.inp input[id],.inp select[id],.inp textarea[id],.inp .seg')){if(el.offsetParent===null)continue;var n=lab(el);if(!n)continue;var v;if(el.tagName==='TEXTAREA'){var ln=el.value.split(/\\r?\\n/).filter(function(x){return x.trim()}).length;if(!ln)continue;v=ln+'줄'}else if(el.classList.contains('seg'))")

open(f, 'w', encoding='utf-8').write(s)
print('patched app/index.html')
