#!/usr/bin/env python3
"""patch-n16: 관점 ⑦ 검색 — n15로 연차 계산기에 회계연도 기준이 생겨 설명 문구를 맞춤('연차 계산기 회계연도' 검색어).
'입사일로 올해 연차 일수와 못 쓴 연차수당' → '입사일·회계연도 기준 올해 연차 일수와 못 쓴 연차수당' (계산기 쪽·목록 카드·홈·site-build 원본).
guide/ 는 해설 담당 방 파일이라 건드리지 않음. sitemap /calc/annual-leave/ lastmod 갱신.
사용: python3 build-src/patch-n16.py <사이트 루트> (두 번째 실행은 바뀌는 것 없음)."""
import sys, os, glob, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
OLD = '입사일로 올해 연차 일수와 못 쓴 연차수당'; NEW = '입사일·회계연도 기준 올해 연차 일수와 못 쓴 연차수당'
O2 = '입사일로 올해 생기는 연차 일수와 못 쓴 연차수당을 알려 줍니다.'; N2 = '입사일 기준 또는 회계연도(1월 1일) 기준으로 올해 생기는 연차 일수와 못 쓴 연차수당을 알려 줍니다.'
files = [os.path.join(root, 'build-src', 'site-build.js'), os.path.join(root, 'app', 'index.html'), os.path.join(root, 'index.html')] + glob.glob(os.path.join(root, 'calc', '**', 'index.html'), recursive=True)
n = 0
for f in files:
    s = open(f, encoding='utf-8').read(); t = s.replace(OLD, NEW).replace(O2, N2)
    if t != s: open(f, 'w', encoding='utf-8').write(t); n += 1; print('changed', os.path.relpath(f, root))
sm = os.path.join(root, 'sitemap.xml'); s = open(sm, encoding='utf-8').read()
t = re.sub(r'(<loc>https://delocalc.com/calc/annual-leave/</loc>\s*<lastmod>)[^<]*', r'\g<1>2026-12-23', s)
if t != s: open(sm, 'w', encoding='utf-8').write(t); print('sitemap lastmod')
print('files', n)
