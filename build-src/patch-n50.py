#!/usr/bin/env python3
# patch-n50 — 관점 ⑪·⑤: 기한 후 신고 가산세 '원래 신고·납부 기한' 칸 안내에 성실신고확인대상자 종합소득세 기한 6월 30일 추가
#   (n48로 6/30 기한 감면 구간이 맞게 계산되므로, 해당 사업자가 5/31을 넣어 감면·납부지연 날수를 잘못 보지 않게). 근거: 소득세법 제70조의2제2항.
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'app', 'index.html'); s = open(p, encoding='utf-8').read()
old = '부가세 1월 25일·7월 25일, 종합소득세 5월 31일. 주말·공휴일이면 다음 날'
new = '부가세 1월 25일·7월 25일, 종합소득세 5월 31일(성실신고확인대상자 6월 30일). 주말·공휴일이면 다음 날'
if new not in s:
    assert s.count(old) == 1; s = s.replace(old, new); open(p, 'w', encoding='utf-8').write(s); print('바뀐 곳 1')
else: print('바뀐 곳 0')
