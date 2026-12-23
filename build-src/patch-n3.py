#!/usr/bin/env python3
# patch-n3 — 관점 ⑥ 다음 계산기 연결: 2027 최저임금 해설에서 일용직 세금 계산기로 (계산기고도화방 2026-12-23 16:1x)
# 2027 최저임금 시간급 10,700원(고용노동부 고시, 2026-08-05) × 8시간 = 일당 85,600원 → 일용근로소득 15만 원 공제 이하라 소득세 0원,
# 고용보험 근로자 0.9% = 770원(10원 미만 버림) — 일용직 세금 계산기(Calc.dwt) 값과 같음.
# 사용: python3 build-src/patch-n3.py <사이트 폴더> (여러 번 돌려도 같음). 계산 결과 변경 없음.
import sys, os, re
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'guide', 'minimum-wage-2027-monthly', 'index.html'); s = open(p, encoding='utf-8').read()
if 'daily-worker-tax' not in s:
    old = '2027년 1월 급여부터 새 금액을 적용하세요.</li></ul>'
    assert s.count(old) == 1
    s = s.replace(old, '2027년 1월 급여부터 새 금액을 적용하세요.</li><li>하루씩 일당으로 쓰는 일용직은 세금 떼는 방식이 다릅니다. 최저시급으로 하루 8시간(일당 85,600원)이면 일당이 15만 원 이하라 떼는 소득세는 없고 고용보험 근로자 몫 0.9%(770원)만 뗍니다. <a href="/calc/daily-worker-tax/">일용직 세금 계산기</a>로 일당별로 확인하세요.</li></ul>')
    old2 = '<span>월 보수로 근로자 공제액·사업주 부담·총 인건비</span></a></div><h2>같이 읽을 해설</h2>'
    assert s.count(old2) == 1
    s = s.replace(old2, '<span>월 보수로 근로자 공제액·사업주 부담·총 인건비</span></a><a class="card" href="/calc/daily-worker-tax/"><b>일용직 세금</b><span>일당으로 줄 때 떼는 소득세·고용보험과 실수령</span></a></div><h2>같이 읽을 해설</h2>')
    open(p, 'w', encoding='utf-8').write(s)
sm = os.path.join(root, 'sitemap.xml'); m = open(sm, encoding='utf-8').read()
m = re.sub(r'(<loc>https://delocalc.com/guide/minimum-wage-2027-monthly/</loc><lastmod>)[0-9-]+', r'\g<1>2026-12-23', m)
open(sm, 'w', encoding='utf-8').write(m)
print('n3 ok')
