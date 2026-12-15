#!/usr/bin/env python3
"""python3 patch-d1.py <site> : 폰(600px 이하)에서 날짜 입력칸을 한 줄 전체로(연도 잘림 해결). app/index.html만, 두 번 돌려도 같음."""
import sys,os
p=os.path.join(sys.argv[1],'app/index.html');t=open(p,encoding='utf-8').read()
M='/* d1-date */'
if M in t: print('already');sys.exit(0)
css=M+'@media(max-width:600px){.inp .f:has(input[type=date]){grid-column:1/-1}.inp input[type=date]{min-height:52px}}'
assert t.count('</style>')>=1,'no style'
i=t.index('</style>');t=t[:i]+css+t[i:]
open(p,'w',encoding='utf-8').write(t);print('patched')
