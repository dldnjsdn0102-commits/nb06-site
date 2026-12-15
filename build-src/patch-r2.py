#!/usr/bin/env python3
"""patch-r2: 홈 아래(광고 자리 앞)에 '함께 보기' 카드 — 오늘의 한식 퀴즈(/quiz/) + DELO 앱·게임(/apps/, apps/index.html 있을 때만).
재방문 이유(출시 검수 ④) 보강. 표시 <!-- r2-more -->, 두 번 돌려도 같음. /apps/가 나중에 생기면 다시 돌리면 카드만 추가.
사용: patch-r2.py <site 폴더>"""
import sys, os, re
root = sys.argv[1]
p = os.path.join(root, 'index.html'); h = open(p, encoding='utf-8').read()
ANCHOR = '<!-- AD_SLOT: 홈 하단 -->'
Q = '<a class="card" href="/quiz/"><b>오늘의 한식 퀴즈</b><span>하루 한 문제, 공공기관 출처를 붙인 한식·식재료 퀴즈</span></a>'
A = '<a class="card" href="/apps/"><b>DELO 앱·게임</b><span>DELO가 만든 게임과 각 게임의 개인정보처리방침</span></a>'
has_apps = os.path.exists(os.path.join(root, 'apps', 'index.html'))
cards = Q + (A if has_apps else '')
block = '<!-- r2-more --><h2 id="more">함께 보기</h2><div class="grid">' + cards + '</div><!-- /r2-more -->'
if '<!-- r2-more -->' in h:
    h2 = re.sub(r'<!-- r2-more -->.*?<!-- /r2-more -->', lambda m: block, h, flags=re.S)
else:
    if h.count(ANCHOR) != 1: sys.exit('stop: anchor count %d' % h.count(ANCHOR))
    if not os.path.exists(os.path.join(root, 'quiz', 'index.html')): sys.exit('stop: quiz/index.html 없음')
    h2 = h.replace(ANCHOR, block + ANCHOR)
if h2 != h: open(p, 'w', encoding='utf-8').write(h2); print('patched', 'apps' if has_apps else 'quiz-only')
else: print('unchanged')
