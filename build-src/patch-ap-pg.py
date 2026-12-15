#!/usr/bin/env python3
"""python3 patch-ap-pg.py <apps/index.html> <Playgama 게임 주소> : 반찬 정렬 카드에 'Playgama에서 하기' 버튼(주소는 https://playgama.com/ 로 시작해야 함)"""
import sys,html
p,u=sys.argv[1],sys.argv[2]
assert u.startswith(('https://playgama.com/','https://playgama.ai/')),'playgama 주소 아님'
t=open(p,encoding='utf-8').read();assert t.count('<!-- ap1-pg -->')==1,'표시 없음 또는 이미 적용'
t=t.replace('<!-- ap1-pg -->','<div class="bt"><a href="%s" rel="noopener">Playgama에서 하기 · Play</a></div><!-- ap1-pg-done -->'%html.escape(u))
t=t.replace('Playgama에서 공개 준비 중입니다.','Playgama에서 무료로 할 수 있어요.').replace('Rolling out on Playgama.','Free to play on Playgama.')
open(p,'w',encoding='utf-8').write(t);print('ok')
