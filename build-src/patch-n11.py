#!/usr/bin/env python3
"""patch-n11: 남은 기능 목록(행 611 ★★★) 1·2번.
 1) 마진 계산기 '수수료율 불러오기'에 토스쇼핑 추가 — 판매 수수료 8%(VAT 별도, 공식) + 결제 수수료(등급별이라 직접 입력, VAT 별도) → ×1.1 부가세 포함 요율로 채움.
    출처: 토스쇼핑 판매자 가이드(정산) shopping-docs.toss.im/shopping-operations/order/settlement — 판매 수수료 8% VAT 별도 (12/23 재확인, 커밋 46965b1 n6).
 2) '이 값으로 이어서 계산'(m4는 마진만) → 시급·월급→4대보험, 4대보험→퇴직금, 3.3%↔기타소득 8.8%, 공급가→마진.
    값은 결과 링크(s1)와 같은 ?v= 형식 → 받는 계산기 s1apply가 채움. 새 계산식 0(퇴직금 3개월 임금 = 월급×3만).
사용: python3 build-src/patch-n11.py <사이트 루트>  (표시 /* n11 */, 두 번째 실행 'already'). patch-m3·m4·s1 뒤."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
if '/* n11 */' in s:
    print('already n11'); sys.exit(0)
assert '/* m3-mf */' in s and '/* m4-next */' in s and 'function s1enc(' in s, 'needs m3 m4 s1'
TOSS_SRC = 'https://shopping-docs.toss.im/shopping-operations/order/settlement'
CHECKED = '2026-12-23'

# 1) 토스쇼핑 옵션 + 결제 수수료 입력칸
a = '<option value="ss">스마트스토어 (공식 요율)</option></select>'
assert s.count(a) == 1, 'm_mk anchor'
s = s.replace(a, '<option value="ss">스마트스토어 (공식 요율)</option><option value="toss">토스쇼핑 (판매 수수료 공식)</option></select>'
  '<div id="m_tsbox" hidden><label for="m_tsp">결제 수수료율 (%) · VAT 별도<span class="hint">영중소 등급·토스페이 청약에 따라 달라요 — 판매자센터 정산 화면의 내 요율</span></label>'
  '<input id="m_tsp" inputmode="decimal" value="0"><p class="m3n" id="m_tsn"></p></div>')

# 2) 이어서 계산 링크 자리
NAV = {
  'w':  ('n11_w', [('n11_w_ins', '/calc/four-insurance/', '이 월급으로 4대보험 보기 →')]),
  'j':  ('n11_j', [('n11_j_sev', '/calc/severance-pay/', '이 월급으로 퇴직금 보기 (3개월 임금 = 월급 × 3) →')]),
  'w3': ('n11_w3', [('n11_w3_oth', '/calc/other-income/', '같은 금액을 기타소득(8.8%)으로 보기 →')]),
  'ot': ('n11_ot', [('n11_ot_wht', '/calc/withholding-3-3/', '같은 금액을 사업소득(3.3%)으로 보기 →')]),
  's':  ('n11_s', [('n11_s_m', '/calc/margin/', '이 공급가로 마진 확인 →')]),
}
for k, (nid, links) in NAV.items():
    b = '<button class="copy" data-copy="%s">엑셀 수식 복사</button>' % k
    assert s.count(b) == 1, 'copy anchor ' + k
    nav = ('<nav class="m4x" id="%s" aria-label="이 값으로 이어서 계산"><p class="m4h">이 값으로 이어서 계산</p>' % nid
           + ''.join('<a id="%s" href="%s">%s</a>' % l for l in links) + '</nav>')
    s = s.replace(b, b + '\n<!-- n11-next -->' + nav)

js = ("<script>/* n11 */(function(){try{var E=/(^|[?&])embed=1(&|$)/.test(location.search);"
  "function $i(id){return document.getElementById(id)}function g(id){var e=$i(id);return e?e.value:''}"
  "function num(id){var e=$i(id);var tx=e?(e.textContent||''):'';if(/-|−/.test(tx))return '';var n=tx.replace(/[^0-9]/g,'');return (n&&n!=='0')?Number(n).toLocaleString('ko-KR'):''}"
  "function pn(v){var n=Number(String(v).replace(/[^0-9.]/g,''));return isFinite(n)?n:0}"
  "function sv(id){var e=document.querySelector('#'+id+' [aria-pressed=true]');return e?e.dataset.v:''}"
  "function u(t,slug,i,sg){var v=s1enc({t:t,i:i,s:sg||{}});return E?('/calc/'+slug+'/?v='+v):('/app/index.html?t='+t+'&v='+v)}"
  "function set(id,href){var a=$i(id);if(!a)return;if(!href){a.hidden=true;return}a.hidden=false;a.href=href}"
  "function upd(){"
  "var m=num('w_out');set('n11_w_ins',m?u('ins','four-insurance',{j_p:m},{jy:sv('w_y')}):'');"
  "var jp=pn(g('j_p'));set('n11_j_sev',jp>0?u('sev','severance-pay',{sv_w:Math.round(jp*3).toLocaleString('ko-KR')}):'');"
  "var a=g('w3_a');set('n11_w3_oth',pn(a)>0?u('oth','other-income',{ot_a:a},{otm:sv('w3_m')}):'');"
  "var b=g('ot_a');set('n11_ot_wht',pn(b)>0?u('wht','withholding-3-3',{w3_a:b},{w3m:sv('ot_m')}):'');"
  "var c=num('s_out');set('n11_s_m',c?u('margin','margin',{m_p:g('s_p'),m_c:c,m_s:g('s_s'),m_f:g('s_f')}):'')}"
  "document.addEventListener('input',function(){setTimeout(upd,0)});document.addEventListener('change',function(){setTimeout(upd,0)});document.addEventListener('click',function(){setTimeout(upd,0)});"
  "if(E){[].forEach.call(document.querySelectorAll('nav[id^=n11_] a'),function(x){x.target='_top'})}"
  "setTimeout(upd,0);setTimeout(upd,400);"
  # 토스쇼핑 채우기
  "var mk=$i('m_mk'),tb=$i('m_tsbox'),tp=$i('m_tsp'),tn=$i('m_tsn'),f=$i('m_f');"
  "if(mk&&tb&&f){function tf(){var on=mk.value==='toss';tb.hidden=!on;if(!on)return;var p=pn(tp.value);if(p>20)p=20;"
  "var inc=Math.round((8+p)*110)/100;f.value=String(inc);"
  "tn.innerHTML='<b>'+String(inc)+'%</b> = (판매 수수료 8% + 결제 수수료 '+p+'%) × 1.1 — 공식 요율은 VAT 별도라 부가세 포함으로 바꿨습니다.'+(p?'':' <b>결제 수수료를 넣지 않아 실제보다 적게 나옵니다.</b>')+' 광고로 판매된 상품은 판매 수수료 면제, 2026-01-19 결제분부터 판매 수수료는 판매가 − 셀러 부담 쿠폰 기준입니다. '"
  "+'출처 <a href=\"" + TOSS_SRC + "\" target=\"_blank\" rel=\"noopener\">토스쇼핑 판매자 가이드(정산)</a> · 확인일 " + CHECKED + " · 참고용';"
  "try{f.dispatchEvent(new Event('input',{bubbles:true}))}catch(e){}try{run()}catch(e){}}"
  "mk.addEventListener('change',tf);tp.addEventListener('input',tf);"
  "f.addEventListener('input',function(e){if(e.isTrusted&&mk.value==='')tb.hidden=true});"
  "if(mk.value==='toss')tf()}"
  "}catch(e){}})();</script>")
css = ('.m4x{margin-top:14px;display:grid;gap:8px}.m4x .m4h{margin:0;font-size:15px;color:inherit;opacity:.85}'
  '.m4x a{display:flex;align-items:center;min-height:48px;padding:10px 14px;border-radius:12px;font-size:16px;font-weight:600;text-decoration:none;'
  'color:#1e1b2e;background:linear-gradient(180deg,#fff,#eef1f6);border:1px solid #cbd5e1;box-shadow:inset 0 1px 0 #fff,0 2px 0 #94a3b8}'
  '.m4x a:focus-visible{outline:3px solid #d4af37;outline-offset:2px}.m4x a[hidden]{display:none}.m4x:not(:has(a:not([hidden]))){display:none}')
s = s.replace('</style>', css + '\n</style>', 1)
assert s.count('</body>') == 1
s = s.replace('</body>', js + '\n</body>')
open(app, 'w', encoding='utf-8').write(s)
print('patched n11')
