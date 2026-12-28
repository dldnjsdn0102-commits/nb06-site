#!/usr/bin/env python3
# patch-n54 — 관점 ⑦ 검색: 기한 후 신고 가산세 계산기 쪽 어디에도 사람들이 붙여 쓰는 검색어 '기한후신고'가 없었음(0회, '기한 후 신고'만).
#  국세청·세무 글은 '기한후신고'를 흔히 붙여 씀 → 설명문(meta·og)·첫 문장(lead·WebApplication description)에 자연스럽게 한 번씩. 계산·숫자 변경 0.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'calc', 'late-filing-penalty', 'index.html'); s = open(p, encoding='utf-8').read()
R = [
 ('content="부가세·종합소득세 기한 후 신고 가산세 계산.', 'content="부가세·종합소득세 기한후신고 가산세 계산.', 2),
 ('부가세·종합소득세를 늦게 신고·납부했을 때 무신고가산세(감면 후)와', '부가세·종합소득세 신고 기한을 놓쳐 기한후신고할 때 무신고가산세(감면 후)와', 2),
]
n = 0
for old, new, cnt in R:
    if s.count(new) >= cnt and old not in s: continue
    assert s.count(old) == cnt, (old, s.count(old)); s = s.replace(old, new); n += 1
open(p, 'w', encoding='utf-8').write(s)
print('바뀐 곳', n)
