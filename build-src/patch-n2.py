#!/usr/bin/env python3
# patch-n2 — 관점 ④ 모바일 390: 한국어 줄바꿈을 낱말 단위로 (계산기고도화방 2026-12-23 15:5x)
# 문제: 좁은 화면에서 안내 문장이 낱말 가운데서 끊김('1년 미|만', '뗍니|다', '숫자 약한 사장님'이 '사장|님') — 읽기 불편.
# 고침: 사이트 공통 CSS(assets/site.css)와 계산기 본체(app/index.html)의 body에 word-break:keep-all + overflow-wrap:break-word
#  (긴 주소·숫자처럼 한 낱말이 칸보다 길면 그때만 끊음). 이미 break-all을 준 요소(긴 주소 링크)는 그대로.
# 사용: python3 build-src/patch-n2.py <사이트 폴더>  (여러 번 돌려도 같음). 계산 결과 변경 없음.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
RULE = 'body{word-break:keep-all;overflow-wrap:break-word}/*n2*/'
p = os.path.join(root, 'assets', 'site.css'); s = open(p, encoding='utf-8').read()
if '/*n2*/' not in s:
    s = s.rstrip('\n') + '\n' + RULE + '\n'; open(p, 'w', encoding='utf-8').write(s)
p = os.path.join(root, 'app', 'index.html'); a = open(p, encoding='utf-8').read()
if '/*n2*/' not in a:
    i = a.index('</style>'); a = a[:i] + RULE + a[i:]; open(p, 'w', encoding='utf-8').write(a)
print('n2 ok')
