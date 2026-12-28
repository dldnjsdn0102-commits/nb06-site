#!/usr/bin/env python3
# patch-n48 — 관점 ② 계산식 정확도: 기한 후 신고 가산세(lpt) 감면 구간 마지막 날이 '기한이 달 말일'일 때 하루~사흘 짧던 것
# 사용: python3 build-src/patch-n48.py <사이트 폴더>   (여러 번 돌려도 같음)
# 근거: 국세기본법 제4조(기간 계산은 민법에 따름) → 민법 제157조(첫날 빼고 다음 날부터 셈)·제160조
#   ② 월의 처음부터 세지 않으면 마지막 달에서 시작일에 해당하는 날의 전날로 끝남 ③ 마지막 달에 해당일이 없으면 그 달 말일로 끝남.
#   → '법정신고기한이 지난 후 1개월 이내'(제48조②)는 기한 다음 날부터 1개월.
#   예) 기한 6/30(성실신고확인대상자 종합소득세): 7/1부터 세어 7/31에 끝남. n47은 기한 날짜에 한 달을 더해 7/30으로 계산(틀림).
#       기한 2/28(평년): 3/1부터 → 3/31(n47은 3/28). 기한 1/25·5/31·3/31 같은 흔한 경우는 결과 같음(바뀌는 계산 없음).
# 엑셀 식도 같은 규칙으로: 마감 = IF(DAY(EDATE(기한+1,k))<DAY(기한+1), EDATE(기한+1,k), EDATE(기한+1,k)-1)
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(root, *a)
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
changed = 0
def once(s, marker, old, new, what):
    global changed
    if marker in s: return s
    assert s.count(old) == 1, f'{what}: 기준 문자열 {s.count(old)}개'
    changed += 1
    return s.replace(old, new)

ap = P('app', 'index.html'); a = rd(ap)
# 1) Calc.lpt: m1·m3·m6를 민법 기간 계산으로
a = once(a, 'pe=function(t,k){/*n48',
    'm1=am(d,1),m3=am(d,3),m6=am(d,6);',
    'pe=function(t,k){/*n48 민법160*/var s=new Date(t+864e5),y=s.getUTCFullYear(),mo=s.getUTCMonth()+k,dd=s.getUTCDate(),last=new Date(Date.UTC(y,mo+1,0)).getUTCDate();return dd>last?Date.UTC(y,mo,last):Date.UTC(y,mo,dd)-864e5},m1=pe(d,1),m3=pe(d,3),m6=pe(d,6);',
    'lpt 기간')
# 2) 엑셀 식
a = once(a, '감면 1개월 마감: =IF(DAY(EDATE(',
    "copies.lp='감면율: =IF(신고일<=EDATE(기한,1),0.5,IF(신고일<=EDATE(기한,3),0.3,IF(신고일<=EDATE(기한,6),0.2,0)))\\n",
    "copies.lp='감면 1개월 마감: =IF(DAY(EDATE(기한+1,1))<DAY(기한+1),EDATE(기한+1,1),EDATE(기한+1,1)-1)\\n(3개월·6개월 마감은 식의 1을 3·6으로 — 기한 다음 날부터 세는 민법 기간 계산)\\n감면율: =IF(신고일<=마감1,0.5,IF(신고일<=마감3,0.3,IF(신고일<=마감6,0.2,0)))\\n",
    '엑셀 식')
wr(ap, a)

# 3) 계산기 쪽 본문: 기한이 달 말일인 경우 한 줄
cp = P('calc', 'late-filing-penalty', 'index.html'); c = rd(cp)
c = once(c, '7월 31일에 끝납니다',
    '6월은 30일까지라 5월 31일의 한 달 뒤는 6월 30일입니다.',
    '6월은 30일까지라 5월 31일의 한 달 뒤는 6월 30일입니다. 기간은 기한 다음 날부터 세므로(국세기본법 제4조·민법 제160조), 성실신고확인대상자처럼 기한이 6월 30일이면 7월 1일부터 세어 한 달이 7월 31일에 끝납니다.',
    '본문')
wr(cp, c)
print('바뀐 곳', changed)
