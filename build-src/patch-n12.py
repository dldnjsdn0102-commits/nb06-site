#!/usr/bin/env python3
"""patch-n12: 관점 ⑪ 처음 쓰는 사람 — 시급·월급 계산기에서 '2027년 10,700원'을 눌러도 시급 칸이 10,320원 그대로라
'2027년 최저임금보다 낮습니다'(빨간 결과)만 뜨던 문제. 시급 칸이 다른 해 최저임금 그대로(손대지 않은 값)일 때만 고른 해 최저임금으로 바꿈
(1/1 자동 전환 y27과 같은 규칙: 10,320 ↔ 10,700). 직접 넣은 시급은 그대로. 계산식 변경 0.
최저임금: 2026 10,320원·2027 10,700원(고용노동부 고시, 12/23 재확인 n10).
사용: python3 build-src/patch-n12.py <사이트 루트>  (표시 /* n12 */, 두 번째 실행 'already')."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* n12 */' in s:
    print('already n12'); sys.exit(0)
assert 'id="w_y"' in s and 'id="w_h"' in s
js = ("<script>/* n12 */(function(){try{var MW={'2026':'10,320','2027':'10,700'};var y=document.getElementById('w_y'),h=document.getElementById('w_h');if(!y||!h)return;"
  "y.addEventListener('click',function(e){var b=e.target.closest('button[data-v]');if(!b||!MW[b.dataset.v])return;var to=MW[b.dataset.v];"
  "for(var k in MW){if(k!==b.dataset.v&&h.value===MW[k]){h.value=to;try{h.dispatchEvent(new Event('input',{bubbles:true}))}catch(_){}break}}})}catch(e){}})();</script>")
assert s.count('</body>') == 1
s = s.replace('</body>', js + '\n</body>')
open(app, 'w', encoding='utf-8').write(s)
print('patched n12')
