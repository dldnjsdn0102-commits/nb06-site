#!/usr/bin/env python3
# NB06 patch-y27 (12/13): 2027-01-01 00:00 KST부터 최저임금(w_y)·4대보험(j_y) 기준 연도 기본값을 2027로 자동 전환(시급 입력 기본값 10,320→10,700도 함께).
# 근거: 최저임금 2027 10,700원(고용노동부 고시), 국민연금 10%·건강 7.19% 동결·장기요양 건보료 대비 13.90%(보건복지부 2026-10-30 장기요양위원회, korea.kr).
# 사용: python3 patch-y27.py <site_root>  (app/index.html만, 멱등)
import sys, pathlib
root = pathlib.Path(sys.argv[1]); MARK = '/*y27*/'
a = root/'app/index.html'; t = a.read_text(encoding='utf-8')
ANCH = "seg('w3_r','w3r');seg('ln_t','lnt');"
if MARK in t: print('app already'); sys.exit()
assert t.count(ANCH) == 1
ADD = MARK + "if(Date.now()>=Date.UTC(2026,11,31,15)){setSeg('w_y','wy','2027');setSeg('j_y','jy','2027');var wh=$('w_h');if(wh&&wh.value==='10,320')wh.value='10,700';}"
a.write_text(t.replace(ANCH, ANCH + ADD), encoding='utf-8'); print('app patched')
