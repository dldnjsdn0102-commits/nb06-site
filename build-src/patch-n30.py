# n30 (관점 ⑤ 결과 설명): 연장·야간·휴일수당 — 5인 미만이면 결과 제목에서 '가산 포함'을 빼고 '가산 없음'으로(계산식 변경 0). 멱등.
import sys,io
p=sys.argv[1] if len(sys.argv)>1 else 'app/index.html'
s=io.open(p,encoding='utf-8').read()
old="$('ov_ttl').textContent='한 달 가산 포함 수당 (세전)';"
new="$('ov_ttl').textContent=ov.small?'한 달 수당 (세전 · 가산 없음)':'한 달 가산 포함 수당 (세전)';/*n30*/"
if '/*n30*/' in s: print('n30 already'); sys.exit()
assert s.count(old)==1, s.count(old)
s=s.replace(old,new); io.open(p,'w',encoding='utf-8').write(s); print('n30 ok')
