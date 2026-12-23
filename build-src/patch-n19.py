#!/usr/bin/env python3
"""patch-n19: 관점 ① 요율·출처 원문 재확인(12/23) —
 ① 수입 원가: 출처였던 '찾기쉬운 생활법령(3-1-2-35)'은 여행자 담배·주류 쪽이라 일반 물품 수입 부가세 식이 없음 →
    부가가치세법 제29조제2항 원문(과세가격+관세+개별소비세·주세·교육세·농어촌특별세·교통에너지환경세)으로 출처 교체,
    끝수 안내(이 계산기는 원 미만 버림 — 세관 고지 세액과 몇 원 다를 수 있음) 추가. 계산식 변경 0.
 ② 퇴직금(고용노동부 FAQ 퇴직금 산정공식)·카카오쇼핑(카카오비즈니스 정산 가이드 수수료식) 원문 재확인 — 식 같음, 확인일만 2026-12-23.
사용: python3 build-src/patch-n19.py <사이트 루트> (두 번째 실행은 바뀌는 것 없음)."""
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
OLD_IMP = '수입 부가세 = (관세의 과세가격 + 관세 + 개별소비세 등) × 10% — 부가가치세법 제29조제2항 · 출처 <a href="https://www.easylaw.go.kr/CSA/template/hwp/csm/715/3-1-2-35/parsed/content.view.html" target="_blank" rel="noopener">찾기쉬운 생활법령정보(법제처)</a> · 확인일 2026-12-10'
NEW_IMP = '수입 부가세 = (관세의 과세가격 + 관세 + 개별소비세·주세·교육세 등) × 10% — 부가가치세법 제29조제2항 · 이 계산기는 원 미만을 버려 계산하므로 세관이 고지하는 세액과 몇 원 다를 수 있습니다 · 출처 <a href="https://www.law.go.kr/법령/부가가치세법" target="_blank" rel="noopener">국가법령정보센터(부가가치세법)</a> · 확인일 2026-12-23 · 참고용'
n = 0
def sub(path, pairs):
    global n
    p = os.path.join(root, path); s = open(p, encoding='utf-8').read(); t = s
    for old, new, cnt in pairs:
        if new in t and old not in t: continue
        c = t.count(old); assert c == cnt, (path, old[:60], c)
        t = t.replace(old, new)
    if t != s: open(p, 'w', encoding='utf-8').write(t); n += 1; print(path)
# 퇴직금·카카오: 확인일만
SEV_OLD = '출처 <a href="https://www.moel.go.kr/faq/faqView.do?seqRepeat=89" target="_blank" rel="noopener">고용노동부 자주 묻는 질문</a> · 확인일 2026-12-10'
SEV_NEW = SEV_OLD.replace('2026-12-10', '2026-12-23')
app = open(os.path.join(root, 'app/index.html'), encoding='utf-8').read()
m = re.search(r'카카오비즈니스 정산 가이드</a> · 확인일 2026-12-10', app)
KK_OLD = '카카오비즈니스 정산 가이드</a> · 확인일 2026-12-10'; KK_NEW = KK_OLD.replace('2026-12-10', '2026-12-23')
sub('app/index.html', [(OLD_IMP, NEW_IMP, 1), (SEV_OLD, SEV_NEW, app.count(SEV_OLD) or 1), (KK_OLD, KK_NEW, app.count(KK_OLD) or 1)])
sub('calc/import-cost/index.html', [(OLD_IMP, NEW_IMP, 1)])
sp = os.path.join(root, 'calc/severance-pay/index.html')
if os.path.exists(sp) and SEV_OLD in open(sp, encoding='utf-8').read():
    sub('calc/severance-pay/index.html', [(SEV_OLD, SEV_NEW, 1)])
sm = os.path.join(root, 'sitemap.xml'); s = open(sm, encoding='utf-8').read()
t = s
for u in ['import-cost', 'severance-pay']:
    t = re.sub(r'(<loc>https://delocalc.com/calc/' + u + r'/</loc>\s*<lastmod>)[^<]*', r'\g<1>2026-12-23', t)
if t != s: open(sm, 'w', encoding='utf-8').write(t); print('sitemap')
print('files', n)
# ③ 관점 ② 경계값: 음수·100% 넘는 % 값을 조용히 0/그대로 계산하던 것 → 칸 바로 아래 안내 한 줄(계산식 변경 0)
#   음수: Calc.num은 0으로 계산 → '0으로 계산했어요' / (%) 칸 100 초과(관세율 q_r 제외 — 실제 100% 넘는 품목 있음) → 확인 안내
MARK = '/*n19 input-warn*/'
JS = ('<style>' + MARK + '.iw{font-size:15px;line-height:1.45;color:#9a3412;margin:2px 0 8px;grid-column:1/-1}</style>'
 '<script>' + MARK + '(function(){var EX={q_r:1};function lab(el){var l=document.querySelector(\'label[for="\'+el.id+\'"]\');return l&&l.childNodes[0]?String(l.childNodes[0].textContent||"").trim():""}'
 'function chk(el){if(!el||el.tagName!=="INPUT"||!el.id||el.type==="date"||el.type==="checkbox"||el.type==="radio"||!el.closest||!el.closest("section.calc"))return;'
 'var v=String(el.value||""),msg="";if(/[-\\uFF0D]\\s*[0-9\\uFF10-\\uFF19]/.test(v))msg="음수는 넣을 수 없어 0으로 계산했어요.";'
 'else if(!EX[el.id]&&/\\(%\\)$/.test(lab(el))&&window.Calc&&Calc.num(v)>100)msg="100%가 넘는 값이에요. % 숫자가 맞는지 확인해 주세요.";'
 'var host=el.parentElement&&el.parentElement.classList.contains("inp")?el:el.parentElement;var w=host.nextElementSibling;'
 'if(!(w&&w.classList.contains("iw")&&w.getAttribute("data-for")===el.id)){if(!msg)return;w=document.createElement("div");w.className="iw";w.setAttribute("role","status");w.setAttribute("data-for",el.id);host.parentNode.insertBefore(w,host.nextSibling)}'
 'w.textContent=msg;w.hidden=!msg}'
 'document.addEventListener("input",function(e){chk(e.target)},true);document.addEventListener("change",function(e){chk(e.target)},true);'
 'window.addEventListener("load",function(){[].forEach.call(document.querySelectorAll("section.calc input[id]"),chk)})})();</script>')
p = os.path.join(root, 'app/index.html'); s = open(p, encoding='utf-8').read()
if MARK not in s:
    assert s.count('</body>') == 1
    s = s.replace('</body>', JS + '\n</body>'); open(p, 'w', encoding='utf-8').write(s); print('app/index.html input-warn')
