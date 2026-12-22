#!/usr/bin/env python3
"""patch-m3: 마진 계산기 '수수료율 합계'에 스마트스토어 공식 요율 불러오기 (등급 5 x 스토어·유입 4).
공식 요율은 VAT 제외 → 마진 계산기 입력은 '부가세 포함 요율'이라 x1.1 후 소수 둘째 자리 반올림.
출처: 스마트스토어센터 sell.smartstore.naver.com/home '수수료 > 자세히 보기' 팝업 '수수료 안내'(2025-06-02 체계), 확인 2026-12-19 (patch-m2와 같은 값).
사용: python3 build-src/patch-m3.py <사이트 루트>   (표시 /* m3-mf */, 두 번째 실행은 'already'). patch-m2 뒤·앞 어느 쪽이어도 됨."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
CHECKED = '2026-12-19'
SRC = 'https://sell.smartstore.naver.com/home'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* m3-mf */' in s:
    print('already m3'); sys.exit(0)
a = '<input id="m_f" inputmode="decimal" value="6">'
assert s.count(a) == 1, 'm_f anchor'
box = (a + '\n<!-- m3-mf --><div class="m3">'
  '<label for="m_mk">수수료율 불러오기<span class="hint">고르면 위 칸을 공식 요율(부가세 포함 환산)로 채웁니다</span></label>'
  '<select id="m_mk"><option value="">직접 입력</option><option value="ss">스마트스토어 (공식 요율)</option></select>'
  '<div id="m_ssbox" hidden>'
  '<label for="m_ssg">연 매출 등급<span class="hint">네이버페이 주문관리 수수료</span></label>'
  '<select id="m_ssg"><option value="y">영세 (연 매출 3억 원 이하) 1.77%</option><option value="m1">중소1 (3억~5억 원) 2.33%</option>'
  '<option value="m2">중소2 (5억~10억 원) 2.48%</option><option value="m3">중소3 (10억~30억 원) 2.73%</option><option value="g">일반 (30억 원 이상) 3.3%</option></select>'
  '<label for="m_ssi">스토어 종류·유입 경로<span class="hint">네이버쇼핑 판매수수료 · 마케팅 링크 = 판매자가 만든 마케팅 링크로 들어온 주문</span></label>'
  '<select id="m_ssi"><option value="ss">스마트 · 네이버 유입 2.73%</option><option value="ssm">스마트 · 마케팅 링크 0.91%</option>'
  '<option value="bs">브랜드 · 네이버 유입 3.64%</option><option value="bsm">브랜드 · 마케팅 링크 1.82%</option></select>'
  '<p class="m3n" id="m_ssn"></p></div></div>')
s = s.replace(a, box)
css_a = '</style>'
assert s.count(css_a) >= 1
s = s.replace(css_a, '.m3 select{width:100%;min-height:48px;font-size:17px}.m3n{font-size:15px;line-height:1.55;margin:8px 0 0;color:var(--mut)}.m3n b{color:var(--ink)}\n' + css_a, 1)
js = ("<script>/* m3-mf */(function(){try{var G={y:1.77,m1:2.33,m2:2.48,m3:2.73,g:3.3},I={ss:2.73,ssm:0.91,bs:3.64,bsm:1.82};"
  "var mk=document.getElementById('m_mk'),bx=document.getElementById('m_ssbox'),g=document.getElementById('m_ssg'),i=document.getElementById('m_ssi'),n=document.getElementById('m_ssn'),f=document.getElementById('m_f');"
  "if(!mk||!f)return;"
  "function fill(){var on=mk.value==='ss';bx.hidden=!on;if(!on)return;var a=G[g.value],b=I[i.value];if(a===undefined||b===undefined)return;"
  "var ex=Math.round((a+b)*100)/100,inc=Math.round(ex*110)/100;f.value=String(inc);"
  "n.innerHTML='<b>'+String(inc)+'%</b> = (주문관리 '+a+'% + 판매 '+b+'%) × 1.1 — 공식 요율은 VAT 별도라 부가세 포함으로 바꿨습니다. 배송비에 붙는 수수료는 넣지 않았습니다. '"
  "+'출처 <a href=\"" + SRC + "\" target=\"_blank\" rel=\"noopener\">스마트스토어센터 수수료 안내</a>(2025-06-02 체계) · 확인일 " + CHECKED + " · 참고용';"
  "try{f.dispatchEvent(new Event('input',{bubbles:true}))}catch(e){}try{run()}catch(e){}}"
  "mk.addEventListener('change',fill);g.addEventListener('change',fill);i.addEventListener('change',fill);"
  "f.addEventListener('input',function(e){if(e.isTrusted&&mk.value){mk.value='';bx.hidden=true}});"
  "if(mk.value==='ss')fill()"
  "}catch(e){}})();</script>")
b = '</body>'
assert s.count(b) == 1, 'body'
s = s.replace(b, js + '\n' + b)
open(app, 'w', encoding='utf-8').write(s)
print('patched m3')
