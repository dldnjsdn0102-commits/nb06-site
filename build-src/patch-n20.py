#!/usr/bin/env python3
"""patch-n20: 관점 ④·② — 결과 표(.rows) 값 칸이 줄바꿈 금지(nowrap)라 '불가(수수료+마진 100% 이상)' 같은 긴 안내가 1280에서 상자 밖으로 나가던 것
 → 띄어쓰기에서만 줄바꿈(word-break:keep-all, 숫자는 안 끊김). + 관점 ① 종합소득세 기본세율 8구간·누진공제 국세청(7675) 원문 재확인 → 같음, 확인일 2026-12-23.
사용: python3 build-src/patch-n20.py <사이트 루트> (두 번째 실행은 바뀌는 것 없음)."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
OLD = '.rows b{font:700 19px "Inter Tight",sans-serif;white-space:nowrap}'
NEW = '.rows b{font:700 19px "Inter Tight",sans-serif;white-space:normal;word-break:keep-all;text-align:right}'
IT_OLD = '국세청 종합소득세 세율</a> · 확인일 2026-12-10'; IT_NEW = IT_OLD.replace('2026-12-10', '2026-12-23')
for path, pairs in [('app/index.html', [(OLD, NEW), (IT_OLD, IT_NEW)]), ('calc/income-tax/index.html', [(IT_OLD, IT_NEW)])]:
    p = os.path.join(root, path); s = open(p, encoding='utf-8').read(); t = s
    for o, n in pairs:
        if n in t and o not in t: continue
        assert t.count(o) == 1, (path, o[:40], t.count(o)); t = t.replace(o, n)
    if t != s: open(p, 'w', encoding='utf-8').write(t); print(path)
import re
sm = os.path.join(root, 'sitemap.xml'); s = open(sm, encoding='utf-8').read()
t = re.sub(r'(<loc>https://delocalc.com/calc/income-tax/</loc>\s*<lastmod>)[^<]*', r'\g<1>2026-12-23', s)
if t != s: open(sm, 'w', encoding='utf-8').write(t); print('sitemap')
