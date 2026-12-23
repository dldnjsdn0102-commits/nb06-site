#!/usr/bin/env python3
# patch-n5 — 관점 ② 계산식 정확도: 퇴직금 평균임금 산정기간(퇴직일 이전 3개월)의 월말 넘침 고침 (계산기고도화방 2026-12-23 17시)
# 전: Date.setUTCMonth(-3)이 없는 날짜를 다음 달로 넘김 → 퇴직일 5/31이면 시작 '2/31'=3/3, 산정기간 89일(3/3~5/30) → 평균임금이 2~3% 높게 나옴.
#     퇴직일 29~31일(3개월 전 달에 그 날이 없을 때)만 해당. 89일은 '3/1 시작(91일)'·'2월 말일 시작(92일)' 어느 해석으로도 나오지 않는 값.
# 후: 3개월 전 같은 날이 없으면 그다음 달 1일부터(퇴직일 12/31 → 10/1~12/30 91일과 같은 규칙: '9/31'이 없으니 10/1).
#     민법 제160조제3항(해당일이 없으면 그 월의 말일로 만료)을 거꾸로 센 것 — 기존 해설 예시(12/31 퇴직, 91일)와 같은 방식.
#     → 5/31 퇴직이면 3/1~5/30, 91일(전 89일), 5/30 퇴직이면 3/1~5/29, 90일(전 89일). 그 밖의 날짜는 결과 같음.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'app', 'index.html'); s = open(p, encoding='utf-8').read()
old = 'var d=new Date(b);d.setUTCMonth(d.getUTCMonth()-3);var p3=Math.round((b-d.getTime())/864e5);'
new = 'var d=new Date(b),dm=d.getUTCDate();d.setUTCDate(1);d.setUTCMonth(d.getUTCMonth()-3);if(dm>new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate())d.setUTCMonth(d.getUTCMonth()+1);else d.setUTCDate(dm);var p3=Math.round((b-d.getTime())/864e5);'
if new not in s:
    assert s.count(old) == 1; s = s.replace(old, new); open(p, 'w', encoding='utf-8').write(s)
print('n5 ok')
# 계산기 쪽 '계산 방법'에 규칙 한 줄
c = os.path.join(root, 'calc', 'severance-pay', 'index.html'); t = open(c, encoding='utf-8').read()
if 'n5-p3' not in t:
    o = '÷ 그 3개월 일수</li>'; assert t.count(o) == 1
    t = t.replace(o, '÷ 그 3개월 일수 <span data-k="n5-p3">(퇴직일 이전 3개월 = 3개월 전 같은 날부터 마지막 근무일까지. 그런 날이 없으면 다음 달 1일부터 — 예: 5월 31일 퇴직이면 3월 1일~5월 30일, 91일)</span></li>')
    open(c, 'w', encoding='utf-8').write(t)
import re
sm = os.path.join(root, 'sitemap.xml'); m = open(sm, encoding='utf-8').read()
m = re.sub(r'(<loc>https://delocalc.com/calc/severance-pay/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-23', m); open(sm, 'w', encoding='utf-8').write(m)
print('n5 page ok')
