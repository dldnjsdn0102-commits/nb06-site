#!/usr/bin/env python3
"""patch-n13: 관점 ⑤ 결과 설명·근거 펼쳐 보기 — 계산기 32개 결과 아래 '계산 근거 펼쳐 보기'(접힘 기본).
펼치면 ① 지금 넣은 값(칸 이름: 값, 고른 버튼) ② 이 결과에 쓴 식(엑셀 수식 복사와 같은 copies[key] 내용)을 바로 보여 줌.
값을 바꾸면 열린 상자도 따라 바뀜. 계산식 변경 0(보여 주기만).
사용: python3 build-src/patch-n13.py <사이트 루트>  (표시 /* n13 */, 두 번째 실행 'already')."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* n13 */' in s:
    print('already n13'); sys.exit(0)
assert 'const copies={}' in s and s.count('</body>') == 1
css = ("<style>/* n13 */.n13{margin:12px 0 0;border:1px solid var(--line);border-radius:12px;padding:0 14px}"
       ".n13>summary{min-height:44px;display:flex;align-items:center;cursor:pointer;font-size:15px;font-weight:600}"
       ".n13 h4{margin:10px 0 6px;font-size:15px}.n13 dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:4px 12px;font-size:15px}"
       ".n13 dt{opacity:.82}.n13 dd{margin:0;text-align:right;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}"
       ".n13 pre{margin:0 0 6px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px;line-height:1.55;font-family:inherit}"
       ".n13 p{margin:6px 0 12px;font-size:15px;opacity:.82}</style>")
js = ("<script>/* n13 */(function(){try{"
  "function lab(el){var al=el.getAttribute('aria-label');if(al)return al;var l=el.id?document.querySelector('label[for=\"'+el.id+'\"]'):null;if(!l){var p=el.previousElementSibling;if(p&&p.tagName==='LABEL'&&!p.htmlFor)l=p}if(!l)return '';var t='';for(var n of l.childNodes){if(n.nodeType===3)t+=n.textContent}return t.trim()}"
  "function esc(x){return String(x).replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}"
  "function fill(d){if(!d.open)return;var sec=d.closest('section.calc');var k=d.dataset.k;var rows='';"
  "for(var el of sec.querySelectorAll('.inp input[id],.inp select[id],.inp .seg')){if(el.offsetParent===null)continue;var n=lab(el);if(!n)continue;var v;"
  "if(el.classList.contains('seg')){var b=el.querySelector('[aria-pressed=true]');if(!b)continue;v=b.textContent}else if(el.tagName==='SELECT'){var o=el.options[el.selectedIndex];v=o?o.textContent:''}else v=el.value;"
  "rows+='<dt>'+esc(n)+'</dt><dd>'+esc(v)+'</dd>'}"
  "var f=(window.n13copies&&window.n13copies[k])||'';"
  "d.querySelector('.n13b').innerHTML='<h4>지금 넣은 값</h4><dl>'+rows+'</dl>'+(f?'<h4>이 결과에 쓴 식</h4><pre>'+esc(f)+'</pre>':'')+'<p>원 단위 반올림·올림은 식에 적힌 대로입니다. 공통 가정은 아래 \\'모든 계산기의 계산 가정 보기\\'에, 법령·요율 출처는 계산기 쪽 아래 \\'출처\\'에 있습니다. 참고용 계산입니다.</p>'}"
  "var all=[];for(var b of document.querySelectorAll('.copy[data-copy]')){if(!b.closest('section.calc'))continue;var a=b;while(a.nextElementSibling&&a.nextElementSibling.classList.contains('copy'))a=a.nextElementSibling;"
  "var d=document.createElement('details');d.className='n13';d.dataset.k=b.dataset.copy;d.innerHTML='<summary>계산 근거 펼쳐 보기</summary><div class=\"n13b\"></div>';a.after(d);all.push(d);d.addEventListener('toggle',function(){fill(this)})}"
  "function up(){setTimeout(function(){for(var d of all)if(d.open)fill(d)},30)}"
  "document.addEventListener('input',up);document.addEventListener('change',up);document.addEventListener('click',up)"
  "}catch(e){}})();</script>")
s = s.replace('const copies={};', 'const copies={};window.n13copies=copies;', 1)
s = s.replace('</body>', css + js + '\n</body>')
open(app, 'w', encoding='utf-8').write(s)
print('patched n13')
