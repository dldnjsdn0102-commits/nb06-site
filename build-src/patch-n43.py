#!/usr/bin/env python3
# NB06 patch-n43 (12/28 17:5x): 관점 ⑪ 처음 쓰는 사람 3명 시나리오에서 찾은 것
#  ① 급한 셀러(390, 오픈마켓 수수료 → '쿠팡' 고름): 쿠팡·11번가·G마켓·오늘의집·카카오·직접 입력은 공식 요율표를 확인하지 못해
#     칸에 예시값 3%·5%가 그대로 남는데, 결과 '정산 예정 금액'에는 아무 표시가 없어 예시 요율로 낸 금액을 그대로 믿기 쉬움
#     → 결과 바로 아래에 '예시 요율(결제 3%·판매 5%) 그대로입니다 — 판매자센터의 내 요율로 바꿔야 정확합니다' 한 줄(값이 예시와 같을 때만).
#     스마트스토어(공식 값 자동)는 안 뜸, 토스쇼핑(판매 8% 공식)은 결제 3%만 해당. 계산식 변경 0.
#  ② 화면 아래 결과 바(#p1dock 34쪽, app .dock) 배경이 97~98% 불투명이라 아래 칸 글자('부가세 별도' 등)가 비쳐 보이던 것 → 완전 불투명.
#  사용: python3 build-src/patch-n43.py <site_root>  (두 번 실행해도 같음)
import sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
changed = []
OLD_BG = 'linear-gradient(180deg,rgba(30,41,59,.97),rgba(15,23,42,.98))'
NEW_BG = 'linear-gradient(180deg,#1e293b,#0f172a)'
for p in sorted(root.rglob('*.html')):
    if 'build-src' in p.parts or '.git' in p.parts: continue
    t = p.read_text(encoding='utf-8')
    if OLD_BG in t:
        p.write_text(t.replace(OLD_BG, NEW_BG), encoding='utf-8'); changed.append(str(p.relative_to(root)))

def edit(rel, old, new):
    p = root / rel; t = p.read_text(encoding='utf-8')
    if new in t: return
    assert t.count(old) == 1, (rel, t.count(old))
    p.write_text(t.replace(old, new), encoding='utf-8')
    if rel not in changed: changed.append(rel)

edit('app/index.html', '<div class="cap" id="f_eff">실제 수수료율 0%</div>\n',
     '<div class="cap" id="f_eff">실제 수수료율 0%</div>\n<div class="cap exw" id="f_exw" hidden></div>\n')
edit('app/index.html', ".cap{color:var(--mut);font-size:16px}",
     ".cap{color:var(--mut);font-size:16px}\n.cap.exw{color:#fde68a;margin-top:6px;line-height:1.45}")
edit('app/index.html', "$('f_eff').textContent='고객 결제액 '+won(fp+fs)+' 중 수수료 '+pct(fr.eff);",
     "$('f_eff').textContent='고객 결제액 '+won(fp+fs)+' 중 수수료 '+pct(fr.eff);"
     "/*n43*/try{const mk=$('f_mk').value,ofc=mk==='ss'||!!(Calc.MARKET&&Calc.MARKET[mk]),xl=[];"
     "if(mk!=='ss'&&r1===3)xl.push('결제 3%');if(!ofc&&r2===5)xl.push('판매 5%');const w=$('f_exw');"
     "if(xl.length){w.textContent='⚠ 예시 요율('+xl.join('·')+') 그대로입니다 — 판매자센터의 내 요율로 바꿔야 정확합니다';w.hidden=false}else{w.hidden=true;w.textContent=''}}catch(e){}")
print('changed', len(changed)); [print(' ', c) for c in changed]
