#!/usr/bin/env python3
"""patch-m2: 오픈마켓 수수료 계산기 '스마트스토어' 공식 요율 자동 채움 (등급 5 × 스토어·유입 4).
출처: 스마트스토어센터 sell.smartstore.naver.com/home '수수료 > 자세히 보기' 팝업 '수수료 안내'(2025-06-02 체계), 확인 2026-12-19.
사용: python3 build-src/patch-m2.py <사이트 루트>   (표시 /* m2-ss */, 두 번째 실행은 'already')"""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
CHECKED = '2026-12-19'
SRC = 'https://sell.smartstore.naver.com/home'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* m2-ss */' in s:
    print('already m2 (app)')
else:
    a = '<div class="mknote" id="f_mknote"></div>'
    assert s.count(a) == 1, 'mknote anchor'
    box = (a + '\n<div id="f_ss" hidden>'
      '<label for="f_ssg">연 매출 등급<span class="hint">네이버페이 주문관리 수수료(VAT 제외)</span></label>'
      '<select id="f_ssg"><option value="y">영세 (연 매출 3억 원 이하) 1.77%</option><option value="m1">중소1 (3억~5억 원) 2.33%</option>'
      '<option value="m2">중소2 (5억~10억 원) 2.48%</option><option value="m3">중소3 (10억~30억 원) 2.73%</option><option value="g">일반 (30억 원 이상) 3.3%</option></select>'
      '<label for="f_ssi">스토어 종류·유입 경로<span class="hint">스마트=스마트스토어, 브랜드=브랜드스토어, 마케팅 링크=판매자가 만든 마케팅 링크로 들어온 주문 · 네이버쇼핑 판매수수료(VAT 제외)</span></label>'
      '<select id="f_ssi"><option value="ss">스마트 · 네이버 유입 2.73%</option><option value="ssm">스마트 · 마케팅 링크 0.91%</option>'
      '<option value="bs">브랜드 · 네이버 유입 3.64%</option><option value="bsm">브랜드 · 마케팅 링크 1.82%</option></select></div>')
    s = s.replace(a, box)
    old_ss = [l for l in s.split('\n') if l.strip().startswith("ss:'<b>스마트스토어</b>")]
    assert len(old_ss) == 1, 'MKN.ss'
    new_ss = ("  ss:'<b>스마트스토어 공식</b>: 등급·유입 경로를 고르면 결제·주문관리 수수료(네이버페이)와 판매·카테고리 수수료(네이버쇼핑)를 "
              "<b>VAT 별도</b> 요율로 채웁니다. 배송비에 붙는 수수료는 공식 수수료 안내에 없어 아래에서 직접 고르세요. "
              "출처 <a href=\"" + SRC + "\" target=\"_blank\" rel=\"noopener\">스마트스토어센터 수수료 안내</a>(2025-06-02 체계) · 확인일 " + CHECKED + "',")
    s = s.replace(old_ss[0], new_ss)
    m_old = "function market(){const v=$('f_mk').value;"
    assert s.count(m_old) == 1, 'market()'
    helper = ("/* m2-ss */const SSG={y:1.77,m1:2.33,m2:2.48,m3:2.73,g:3.3},SSI={ss:2.73,ssm:0.91,bs:3.64,bsm:1.82};\n"
      "function mkui(){const b=$('f_ss');if(b)b.hidden=$('f_mk').value!=='ss'}\n"
      "function ssfill(){const g=SSG[$('f_ssg').value],i=SSI[$('f_ssi').value];if(g===undefined||i===undefined)return;"
      "$('f_r1').value=String(g);$('f_r2').value=String(i);setSeg('f_vx','fvx','ex');"
      "$('f_r1h').textContent='네이버페이 주문관리 수수료 — 위에서 고른 등급의 공식 값(VAT 별도)';"
      "$('f_r2h').textContent='네이버쇼핑 판매수수료 — 위에서 고른 유입 경로의 공식 값(VAT 별도)'}\n")
    m_new = helper + m_old + "mkui();if(v==='ss'){$('f_mknote').innerHTML=MKN.ss;ssfill();run();return}"
    s = s.replace(m_old, m_new)
    a2 = "$('f_mk').addEventListener('change',market);"
    assert s.count(a2) == 1, 'listener'
    s = s.replace(a2, a2 + "$('f_ssg').addEventListener('change',market);$('f_ssi').addEventListener('change',market);")
    a3 = "try{s1apply()}catch(e){}"
    assert s.count(a3) == 1, 's1apply'
    s = s.replace(a3, a3 + "try{mkui();if($('f_mk').value==='ss'){$('f_mknote').innerHTML=MKN.ss;run()}}catch(e){}")
    open(app, 'w', encoding='utf-8').write(s)
    print('patched app')
OQ = '스마트스토어·쿠팡 수수료는 왜 자동으로 안 채워지나요?'
OA = '두 마켓은 카테고리·등급별 요율이 판매자 화면 안에서만 공개되고, 이 사이트는 공식 공개 자료로 확인한 값만 자동으로 넣습니다. 판매자센터·윙의 내 요율을 직접 입력하세요.'
NQ = '스마트스토어·쿠팡 수수료는 어떻게 넣나요?'
NA = ('스마트스토어는 스마트스토어센터 공개 수수료 안내(2025-06-02 체계, ' + CHECKED + ' 확인)의 등급·유입 경로별 요율을 고르면 자동으로 채웁니다. '
      '쿠팡은 카테고리별 요율이 윙 상품 등록 화면에서 확정되므로 내 요율을 직접 입력하세요.')
n = 0
for p in [os.path.join(root, 'calc', 'market-fee', 'index.html'), os.path.join(root, 'build-src', 'calc-content.js')]:
    if not os.path.exists(p):
        continue
    t = open(p, encoding='utf-8').read()
    if OQ in t or OA in t:
        t = t.replace(OQ, NQ).replace(OA, NA)
        open(p, 'w', encoding='utf-8').write(t); n += 1
print('faq files changed', n)
