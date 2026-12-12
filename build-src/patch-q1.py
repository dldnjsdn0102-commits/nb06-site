#!/usr/bin/env python3
"""patch-q1 (12/13, QA-12130254-3): 390px에서 글씨 16px 이상 + 단독/표 안 링크 터치 높이 44px 이상.
usage: python3 patch-q1.py <dist>   (멱등: 마커 있으면 건너뜀)
- assets/site.css 끝에 /* q1-16px */ 블록 추가 (m1-compact 뒤라 우선)
- app/index.html </style> 첫 번째 앞에 /* q1-16px */ 블록 추가
인라인 링크는 padding-block만 늘려(줄 배치 변화 없음) 터치 영역을 키운다."""
import sys, os
d = sys.argv[1]
SITE = """
/* q1-16px */
.badge,.ad,.tblh,.note,.card span,.src span,.src a,footer,table,pre,.srcline,.lead,.qa p{font-size:16px}
@media(max-width:600px){.lead{font-size:16px}}
.note a,td a,.srcline a,article p a,article li a,main p a,main li a{padding-block:12px}
"""
APP = """
/* q1-16px */
.hint,.f .hint,.mknote,.leg,.src,.note,.dock span{font-size:16px}
.src{line-height:2.1}
.src a,.note a,.mknote a{padding-block:12px}
"""
n = 0
p = os.path.join(d, 'assets/site.css')
s = open(p, encoding='utf-8').read()
if '/* q1-16px */' not in s:
    open(p, 'w', encoding='utf-8').write(s.rstrip('\n') + '\n' + SITE); n += 1
p = os.path.join(d, 'app/index.html')
if os.path.exists(p):
    s = open(p, encoding='utf-8').read()
    if '/* q1-16px */' not in s:
        i = s.index('</style>')
        open(p, 'w', encoding='utf-8').write(s[:i] + APP + s[i:]); n += 1
print('patch-q1 changed files:', n)
