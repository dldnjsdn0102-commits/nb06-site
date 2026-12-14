#!/usr/bin/env python3
"""patch-h3: 코드로 그린 '%' 모노그램 로고(header .mark)를 빼고 글자 로고만 남김(지시 행 229 ①, Icons8 도구 없는 동안의 대안).
'셀러' + 금색 밑줄 '계산기' 글자 로고. 사용: patch-h3.py <site 폴더>"""
import sys, glob, os
root = sys.argv[1]
OLD = '<a class="logo" href="/"><span class="mark" aria-hidden="true">%</span>셀러 계산기</a>'
NEW = '<a class="logo" href="/" aria-label="셀러 계산기 홈"><span class="lw">셀러</span><span class="lw2">계산기</span></a>'
CSS = '\n/* h3-wordmark */.logo{gap:4px;font-size:21px;letter-spacing:-.03em}.logo .lw{color:var(--ink)}.logo .lw2{color:var(--navy,#0f172a);background:linear-gradient(transparent 62%,rgba(212,175,55,.55) 62%);padding:0 2px}\n'
n = 0
for p in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
    h = open(p, encoding='utf-8').read()
    A = '<div class="brand"><span class="mark" aria-hidden="true">%</span>'
    if OLD in h or A in h:
        open(p, 'w', encoding='utf-8').write(h.replace(OLD, NEW).replace(A, '<div class="brand">')); n += 1
cp = os.path.join(root, 'assets', 'site.css'); c = open(cp, encoding='utf-8').read()
if 'h3-wordmark' not in c: open(cp, 'w', encoding='utf-8').write(c + CSS)
print('patched', n)
