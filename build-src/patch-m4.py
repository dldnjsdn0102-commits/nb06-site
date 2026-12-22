#!/usr/bin/env python3
"""patch-m4: 마진 계산기 결과 아래 '이 값으로 이어서 계산' 링크 3개 (손익분기·마켓 비교·부가세).
값은 결과 링크(s1)와 같은 ?v= 형식으로 넘김 → 받는 계산기의 s1apply가 채움. 새 계산식 0.
사용: python3 build-src/patch-m4.py <사이트 루트>   (표시 /* m4-next */, 두 번째 실행 'already'). patch-s1 뒤(s1enc 필요)."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* m4-next */' in s:
    print('already m4'); sys.exit(0)
assert 'function s1enc(' in s, 'needs s1'
a = '<button class="copy" data-copy="m">엑셀 수식 복사</button>\n</div>\n</section>'
assert s.count(a) == 1, 'margin out anchor'
box = ('<button class="copy" data-copy="m">엑셀 수식 복사</button>\n'
  '<!-- m4-next --><nav class="m4" aria-label="이 값으로 이어서 계산"><p class="m4h">이 값으로 이어서 계산</p>'
  '<a id="m4_bep" href="/calc/break-even/">이 이익으로 손익분기 판매량 →</a>'
  '<a id="m4_cmp" href="/calc/market-compare/">같은 상품 마켓 2곳 비교 →</a>'
  '<a id="m4_vat" href="/calc/vat/">판매가 부가세 나눠 보기 →</a></nav>\n</div>\n</section>')
s = s.replace(a, box)
s = s.replace('</style>', '.m4{margin-top:14px;display:grid;gap:8px}.m4h{margin:0;font-size:15px;color:inherit;opacity:.85}'
  '.m4 a{display:flex;align-items:center;min-height:48px;padding:10px 14px;border-radius:12px;font-size:16px;font-weight:600;text-decoration:none;'
  'color:#1e1b2e;background:linear-gradient(180deg,#fff,#eef1f6);border:1px solid #cbd5e1;box-shadow:inset 0 1px 0 #fff,0 2px 0 #94a3b8}'
  '.m4 a:focus-visible{outline:3px solid #d4af37;outline-offset:2px}.m4 a[hidden]{display:none}\n</style>', 1)
js = ("<script>/* m4-next */(function(){try{var E=/(^|[?&])embed=1(&|$)/.test(location.search);"
  "var SL={bep:'break-even',cmp:'market-compare',vat:'vat'};"
  "function g(id){var e=document.getElementById(id);return e?e.value:''}"
  "function u(t,i){var v=s1enc({t:t,i:i,s:{}});return E?('/calc/'+SL[t]+'/?v='+v):('/app/index.html?t='+t+'&v='+v)}"
  "function upd(){var o=document.getElementById('m_out');if(!o)return;var tx=o.textContent||'';var neg=/-|−/.test(tx);var n=tx.replace(/[^0-9]/g,'');"
  "var b=document.getElementById('m4_bep');if(neg||!n||n==='0'){b.hidden=true}else{b.hidden=false;b.href=u('bep',{b_u:Number(n).toLocaleString('ko-KR')})}"
  "document.getElementById('m4_cmp').href=u('cmp',{x_p:g('m_p'),x_c:g('m_c'),x_s:g('m_s'),x_a:g('m_f')});"
  "document.getElementById('m4_vat').href=u('vat',{v_a:g('m_p')})}"
  "var sec=document.getElementById('margin');if(!sec)return;"
  "['input','change','click'].forEach(function(ev){sec.addEventListener(ev,function(){setTimeout(upd,0)})});"
  "if(E){[].forEach.call(document.querySelectorAll('.m4 a'),function(a){a.target='_top'})}"
  "upd()}catch(e){}})();</script>")
assert s.count('</body>') == 1
s = s.replace('</body>', js + '\n</body>')
open(app, 'w', encoding='utf-8').write(s)
print('patched m4')
