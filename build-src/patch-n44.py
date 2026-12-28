#!/usr/bin/env python3
# NB06 patch-n44 (12/28 18:1x): 관점 ⑪ 이어서 — 급한 셀러가 가장 많이 쓰는 마진 계산기도 '플랫폼 수수료율 합계' 기본값 6%(예시)가
#   그대로인 채 판매가·원가만 바꾸고 결과를 믿기 쉬움(칸 설명에 '예시'라는 말이 없음) → n43과 같은 방식:
#   칸 설명에 '기본 6%는 예시' 추가, 수수료 '직접 입력'인데 값이 6이면 결과 아래 '⚠ 수수료율 6%는 예시값입니다 — …' 한 줄.
#   불러오기(스마트스토어·토스)로 채운 값이면 안 뜸. 계산식 변경 0.  사용: python3 build-src/patch-n44.py <site_root> (두 번 실행해도 같음)
import sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
changed = []
def edit(rel, old, new):
    p = root / rel; t = p.read_text(encoding='utf-8')
    if new in t: return
    assert t.count(old) == 1, (rel, t.count(old))
    p.write_text(t.replace(old, new), encoding='utf-8')
    if rel not in changed: changed.append(rel)
A='app/index.html'
edit(A,'<span class="hint">판매·결제 수수료를 직접 입력(부가세 포함 요율)</span>',
       '<span class="hint">판매·결제 수수료를 직접 입력(부가세 포함 요율) — 기본 6%는 예시</span>')
edit(A,'<div class="cap" id="m_rate">마진율 0%</div>\n',
       '<div class="cap" id="m_rate">마진율 0%</div>\n<div class="cap exw" id="m_exw" hidden></div>\n')
edit(A,"$('m_rate').textContent='마진율 '+pct(r.rate)+(gen?' (부가세 제외 매출 기준)':'');",
       "$('m_rate').textContent='마진율 '+pct(r.rate)+(gen?' (부가세 제외 매출 기준)':'');"
       "/*n44*/try{const w=$('m_exw'),mk=$('m_mk');if(w){if(f===6&&(!mk||!mk.value)){w.textContent='⚠ 수수료율 6%는 예시값입니다 — 마켓 요율을 불러오거나 판매자센터의 내 요율로 바꿔야 정확합니다';w.hidden=false}else{w.hidden=true;w.textContent=''}}}catch(e){}")
print('changed', changed)
