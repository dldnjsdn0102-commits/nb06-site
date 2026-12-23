#!/usr/bin/env python3
"""patch-n22: 관점 ⑪ 처음 쓰는 사람 — '하루 알바를 일용직으로 줄까 3.3%로 줄까' 사장님 시나리오.
 일용직 세금 탭엔 '이 값으로 이어서 계산'이 없어, 같은 돈을 3.3%로 주면 얼마인지 보려면 처음부터 다시 쳐야 했음.
 1) 일용직 세금 → '같은 금액을 3.3%(사업소득)로 보기' : 일당×일수 합계(세전/실수령 방식 그대로) → 3.3% 탭 w3_a, w3m
 2) 3.3% → '일당으로 받는 일용직이면' : 금액을 하루 일당으로(일수 1) → dw_a, dw_d=1, dwm
 두 링크 아래 한 줄: 일용직인지 사업소득인지는 고르는 게 아니라 일하는 방식(고용 관계·계속성)으로 정해진다(참고용).
 값은 결과 링크(s1)와 같은 ?v= 형식. 새 계산식 0.
사용: python3 build-src/patch-n22.py <사이트 루트>  (표시 /* n22 */, 두 번째 실행 'already'). patch-n11 뒤."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* n22 */' in s:
    print('already n22'); sys.exit(0)
assert '/* n11 */' in s and 'function s1enc(' in s, 'needs n11 s1'
NOTE = '<p class="n22n">일용직인지 사업소득(3.3%)인지는 고르는 게 아니라 일하는 방식(지휘·감독을 받는 고용 관계인지, 독립적으로 일을 맡는지)으로 정해집니다 — 비교는 참고용입니다.</p>'
# 1) 일용직 → 3.3%
b = '<button class="copy" data-copy="dw">엑셀 수식 복사</button>'
assert s.count(b) == 1, 'dw anchor'
s = s.replace(b, b + '\n<!-- n22-next --><nav class="m4x" id="n22_dw" aria-label="이 값으로 이어서 계산"><p class="m4h">이 값으로 이어서 계산</p>'
  '<a id="n22_dw_wht" href="/calc/withholding-3-3/">같은 금액을 3.3%(사업소득)로 주면 →</a>' + NOTE + '</nav>')
# 2) 3.3% → 일용직 (n11 nav 안에 링크 하나 더)
a = '<a id="n11_w3_oth" href="/calc/other-income/">같은 금액을 기타소득(8.8%)으로 보기 →</a></nav>'
assert s.count(a) == 1, 'w3 nav anchor'
s = s.replace(a, '<a id="n11_w3_oth" href="/calc/other-income/">같은 금액을 기타소득(8.8%)으로 보기 →</a>'
  '<a id="n22_w3_dwt" href="/calc/daily-worker-tax/">이 금액이 하루 일당(일용직)이면 →</a>' + NOTE + '</nav>')
css = '<style>/* n22 */.m4x .n22n{margin:8px 0 0;font-size:15px;line-height:1.55;color:inherit;opacity:.85;word-break:keep-all}</style>'
js = ("<script>/* n22 */(function(){try{var E=/(^|[?&])embed=1(&|$)/.test(location.search);"
  "function $i(id){return document.getElementById(id)}function g(id){var e=$i(id);return e?e.value:''}"
  "function pn(v){var n=Number(String(v).replace(/[^0-9.]/g,''));return isFinite(n)?n:0}"
  "function sv(id){var e=document.querySelector('#'+id+' [aria-pressed=true]');return e?e.dataset.v:''}"
  "function u(t,slug,i,sg){var v=s1enc({t:t,i:i,s:sg||{}});return E?('/calc/'+slug+'/?v='+v):('/app/index.html?t='+t+'&v='+v)}"
  "function set(id,href){var a=$i(id);if(!a)return;if(!href){a.hidden=true;return}a.hidden=false;a.href=href}"
  "function upd(){var da=Calc.num?Calc.num(g('dw_a')):pn(g('dw_a')),dd=Math.min(Math.max(Math.floor(pn(g('dw_d'))),1),366);"
  "set('n22_dw_wht',da>0?u('wht','withholding-3-3',{w3_a:Math.round(da*dd).toLocaleString('ko-KR')},{w3m:sv('dw_m')==='net'?'net':'gross'}):'');"
  "var wa=g('w3_a');set('n22_w3_dwt',pn(wa)>0?u('dwt','daily-worker-tax',{dw_a:wa,dw_d:'1'},{dwm:sv('w3_m')==='net'?'net':'gross'}):'')}"
  "document.addEventListener('input',function(){setTimeout(upd,0)});document.addEventListener('change',function(){setTimeout(upd,0)});document.addEventListener('click',function(){setTimeout(upd,0)});"
  "if(E){[].forEach.call(document.querySelectorAll('#n22_dw a,#n22_w3_dwt'),function(x){x.target='_top'})}"
  "setTimeout(upd,0);setTimeout(upd,400)}catch(e){}})();</script>")
i = s.rfind('</body>')
s = s[:i] + css + js + '\n' + s[i:]
open(app, 'w', encoding='utf-8').write(s)
print('n22 ok')
