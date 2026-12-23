#!/usr/bin/env python3
"""patch-n26: 관점 ① 출처 재확인(간이과세) — 간이과세 기준 계산기가 매출만으로 '해당'이라 보여 주고
 업종·지역 배제를 말하지 않던 것에 한 줄 추가.
 근거: 부가가치세법 제61조제1항·시행령 제109조(광업·제조업·도매업·부동산매매업·전문직 등은 매출과 관계없이 간이과세 배제),
  국세청 간이과세 배제 지역 정비(정책브리핑 2026-04-21, 2026년 7월부터 약 544곳·4만여 명 새로 간이과세) — 확인일 2026-12-24.
 바꾸는 것: app/index.html·calc/simplified-vat/index.html 의 출처 줄 앞에 안내 한 줄. 계산식·판정 변경 0.
사용: python3 build-src/patch-n26.py <사이트 루트> (표시 n26, 두 번째 실행 '바뀐 파일 0')."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
OLD = '부가가치세법 제61조제2항) · 출처'
NEW = ('부가가치세법 제61조제2항) · <b>매출이 기준 미만이어도</b> 광업·제조업·도매업·부동산매매업·전문직 등 배제 업종(부가가치세법 시행령 제109조)이나 '
       '국세청이 고시한 간이과세 배제 지역·종목이면 간이과세를 받을 수 없습니다(배제 지역은 2026년 7월 정비, '
       '<a href="https://www.korea.kr/news/policyNewsView.do?newsId=148963113" target="_blank" rel="noopener">정책브리핑 2026-04-21</a>, 확인일 2026-12-24) — 최종 판단은 홈택스·세무서 확인<!--n26--> · 출처')
changed = 0
for f in ['app/index.html', 'calc/simplified-vat/index.html']:
    p = os.path.join(root, f); h = open(p, encoding='utf-8').read()
    if '<!--n26-->' in h: continue
    assert h.count(OLD) == 1, f
    open(p, 'w', encoding='utf-8').write(h.replace(OLD, NEW)); changed += 1
# /sources/ 두 줄: 국세청 '부가가치세란?'(cntntsId=7693) 원문으로 12-24 재확인 — 일반 10%, 간이 업종별 부가가치율(2021-07-01 이후 표) 그대로
p = os.path.join(root, 'sources', 'index.html'); h = open(p, encoding='utf-8').read()
R = [('<span>부가가치세법 · 확인일 2026-12-09</span><a href="https://www.law.go.kr" rel="nofollow noopener" target="_blank">www.law.go.kr</a>',
      '<span>부가가치세법 제30조 · 국세청 부가가치세 안내 · 확인일 2026-12-24</span><a href="https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=7693" rel="nofollow noopener" target="_blank">www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=7693</a>'),
     ('<span>국세청 부가가치세 세율 안내 · 확인일 2026-12-10</span><a href="https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2275&amp;cntntsId=7696" rel="nofollow noopener" target="_blank">www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2275&amp;cntntsId=7696</a>',
      '<span>국세청 부가가치세 안내(2021-07-01 이후 업종별 부가가치율 표) · 확인일 2026-12-24</span><a href="https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=7693" rel="nofollow noopener" target="_blank">www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=7693</a>')]
n = 0
for a, b in R:
    if a in h: h = h.replace(a, b); n += 1
if n: open(p, 'w', encoding='utf-8').write(h); changed += 1
print('바뀐 파일', changed)
