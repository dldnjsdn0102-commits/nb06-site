#!/usr/bin/env python3
"""patch-n25: 관점 ⑨ 최신성 — '기준·출처'(/sources/) 표가 계산기 화면과 어긋나던 것 맞춤.
 왜(12/24 점검): 계산기 화면은 12/19~12/23에 다시 확인한 출처·확인일을 쓰는데 /sources/ 표는 12/09~12/10 그대로였고,
  ① 첫 문장이 '공식 공개 요율표가 없는 마켓(스마트스토어·…)'이라 했지만 마진·수수료 계산기는 스마트스토어 공식
    수수료 안내(2025-06-02 체계, 확인일 2026-12-19)로 요율을 채움(patch-m2) → 문장 모순
  ② 표에 없는 계산 근거: 스마트스토어 수수료·퇴직금(근퇴법 제8조)·연차(근로기준법 제60조)·간이과세 4,800만(임대·유흥)과 12개월 환산
  ③ 4대보험 줄에 2027 장기요양 비율·국민연금 상하한·고용안정 요율이 계산기와 다름(표엔 일부만)
  ④ 오픈마켓 수수료 계산기 토스쇼핑 안내만 '확인일 2026-12-10'(같은 출처를 마진 계산기는 12-23 확인 표시)
 바꾸는 것: sources/index.html 표 문구·확인일(계산기에 표시된 확인일과 같은 날짜만, 새로 지어낸 날짜 없음),
  app/index.html 토스쇼핑 안내 확인일 1곳·카드 수수료 확인일 2곳(app·calc/card-fee, 12-22→12-23, 행 988 재확인). 계산식·기본값 변경 0.
사용: python3 build-src/patch-n25.py <사이트 루트>  (표시 <!--n25-->, 두 번째 실행 '바뀐 파일 0')."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
changed = 0

def src(title, meta, url, label=None):
    label = label or url.replace('https://', '').replace('&', '&amp;')
    return ('<div class="src"><b>%s</b><span>%s</span><a href="%s" rel="nofollow noopener" target="_blank">%s</a></div>'
            % (title, meta, url.replace('&', '&amp;'), label))

ROWS = [
 src('부가가치세 일반세율 10%', '부가가치세법 · 확인일 2026-12-09', 'https://www.law.go.kr'),
 src('간이과세 기준 연 1억 400만 원 미만(부동산임대업·과세유흥장소 4,800만 원 미만, 2024-07-01 시행) · 새로 시작한 해는 12개월로 환산',
     '정책브리핑(국세청 발표 2024-06-18) · 부가가치세법 제61조제2항 · 확인일 2026-12-23(2027 변경 없음)',
     'https://www.korea.kr/news/policyNewsView.do?newsId=148930428'),
 src('간이과세자 업종별 부가가치율(소매 15%·제조 20%·숙박 25%·서비스 30%·임대 등 40%), 매입 공제 0.5%',
     '국세청 부가가치세 세율 안내 · 확인일 2026-12-10',
     'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2275&cntntsId=7696'),
 src('종합소득세 기본세율 8구간·누진공제', '국세청 종합소득세 세율 안내·중간예납 안내(2026년 기본세율표) · 확인일 2026-12-23',
     'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2246&cntntsId=7675'),
 src('수입 부가세 = (관세 과세가격 + 관세 + 개별소비세 등) × 10%', '부가가치세법 제29조제2항 · 국가법령정보센터 · 확인일 2026-12-23',
     'https://www.law.go.kr/법령/부가가치세법', 'www.law.go.kr/법령/부가가치세법'),
 src('신용카드·체크카드 우대수수료율(2025-02-14 시행)',
     '금융위원회 보도자료 · 2026-08-11 하반기 영세·중소가맹점 선정 때 요율 변동 없음 · 확인일 2026-12-23',
     'https://www.fsc.go.kr/edu/news/84133'),
 src('최저임금 2026년 10,320원', '정책브리핑·고용노동부 · 확인일 2026-12-23',
     'https://www.korea.kr/news/policyNewsView.do?newsId=148945858'),
 src('최저임금 2027년 10,700원', '고용노동부 보도자료 · 확인일 2026-12-23',
     'https://www.moel.go.kr/news/enews/report/enewsView.do?news_seq=19744'),
 src('국민연금 2026년 9.5% · 2027년 10.0%, 기준소득월액 41만~659만 원(2026.7~2027.6)',
     '보건복지부 연금개혁 Q&amp;A · 국민연금공단 · 확인일 2026-12-23',
     'https://www.mohw.go.kr/menu.es?mid=a10714060000'),
 src('건강보험 7.19%(2026·2027 동결)', '정책브리핑 · 보건복지부 · 확인일 2026-12-23',
     'https://www.korea.kr/news/policyNewsView.do?newsId=148971715'),
 src('장기요양 건강보험료의 13.14%(소득 대비 0.9448%), 2027년 13.90%(0.9994%)', '정책브리핑 · 보건복지부 · 확인일 2026-12-23',
     'https://www.korea.kr/news/policyNewsView.do?newsId=148974757'),
 src('고용보험 실업급여 1.8%(노사 절반, 2027년 인상은 법령 개정 전이라 미반영) · 사업주 고용안정·직업능력개발 0.25~0.85%(사업장 규모별)',
     '고용노동부 고용보험료율 · 확인일 2026-12-23',
     'https://www.moel.go.kr/info/astmgmt/employ/employList.do'),
 src('퇴직금 = 1일 평균임금 × 30일 × 재직일수 ÷ 365(계속근로 1년 이상·4주 평균 주 15시간 이상), 평균임금이 통상임금보다 적으면 통상임금',
     '근로자퇴직급여 보장법 제8조·근로기준법 제2조제2항 · 고용노동부 자주 묻는 질문 · 확인일 2026-12-23',
     'https://www.moel.go.kr/faq/faqView.do?seqRepeat=89'),
 src('연차 유급휴가: 1년 미만 1개월 개근마다 1일(최대 11일), 80% 이상 출근 시 15일, 3년 이상 매 2년 1일 가산(최대 25일), 상시 5인 이상',
     '근로기준법 제60조 · 정책브리핑 · 법제처 법령해석(제60조제4항) · 확인일 2026-12-23',
     'https://www.korea.kr/multi/visualNewsView.do?newsId=148940502'),
 src('프리랜서(인적용역 사업소득) 원천징수 3% + 지방소득세 0.3%, 2027-01-01 지급분부터 2% + 0.2%',
     '소득세법 제129조제1항제3호 · 법률 제22151호(2026-12-22 공포) · 확인일 2026-12-22',
     'https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=001565&chrClsCd=010102', 'www.law.go.kr 소득세법 개정문'),
 src('기타소득 원천징수 20%(강연료·원고료 등 필요경비 60% → 8.8%), 과세최저한 건별 5만 원',
     '소득세법 제129조제1항제6호·제84조, 시행령 제87조 · 확인일 2026-12-22',
     'https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=001565&chrClsCd=010102', 'www.law.go.kr 소득세법 개정문'),
 src('일용근로소득 원천징수 (일당 − 15만 원) × 6% × (1 − 55%), 1,000원 미만 안 뗌(지급금액 기준)',
     '국세청 일용근로소득 원천징수 안내 · 확인일 2026-12-23',
     'https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?mi=2232&cntntsId=7863', 'www.nts.go.kr 일용근로소득'),
 src('스마트스토어 수수료: 네이버페이 결제·주문관리 수수료(등급별) + 네이버쇼핑 판매 수수료(유입 경로별), VAT 별도(2025-06-02 체계)',
     '스마트스토어센터 수수료 안내 · 확인일 2026-12-19',
     'https://sell.smartstore.naver.com/home'),
 src('토스쇼핑 판매 수수료 기본 8%(VAT 별도), 2026-01-19 결제분부터 판매가 − 셀러 부담 쿠폰 기준, 광고 판매분 판매 수수료 면제',
     '토스쇼핑 판매자 가이드(정산) · 확인일 2026-12-23',
     'https://shopping-docs.toss.im/shopping-operations/order/settlement'),
 src('카카오쇼핑 수수료 계산식 (상품주문금액 − 판매자 할인) × 수수료율', '카카오비즈니스 톡스토어 정산 안내 · 확인일 2026-12-23',
     'https://kakaobusiness.gitbook.io/main/tool/talkstore/calculate'),
]
LEAD = ('<p class="lead">계산에 쓴 수수료·세율은 아래 공식 자료로 확인한 값만 씁니다. 확인일은 그 출처를 마지막으로 다시 본 날이고, '
        '계산기 화면 아래 출처 줄에도 같은 날짜를 적습니다. 스마트스토어·토스쇼핑은 공식 수수료 안내의 요율을 골라 채우고, '
        '공식 공개 요율표를 찾지 못한 마켓(쿠팡·11번가·G마켓·오늘의집 등)은 숫자를 자동으로 넣지 않고 판매자 화면의 내 요율을 직접 입력하게 둡니다.</p>')

p = os.path.join(root, 'sources', 'index.html')
h = open(p, encoding='utf-8').read()
if '<!--n25-->' not in h:
    a = h.find('<p class="lead">'); b = h.find('<div class="note">')
    assert a > 0 and b > a, 'sources 구조 다름'
    h = h[:a] + '<!--n25-->' + LEAD + '\n' + '\n'.join(ROWS) + '\n' + h[b:]
    open(p, 'w', encoding='utf-8').write(h); changed += 1

p = os.path.join(root, 'app', 'index.html')
h = open(p, encoding='utf-8').read()
old = 'target="_blank" rel="noopener">토스쇼핑 입점 안내</a> · 확인일 2026-12-10\''
new = 'target="_blank" rel="noopener">토스쇼핑 입점 안내</a> · 확인일 2026-12-23\''
if old in h:
    assert h.count(old) == 1
    h = h.replace(old, new); open(p, 'w', encoding='utf-8').write(h); changed += 1
old2 = '확인일 2026-12-22(2026-08-11 하반기 선정 보도자료, 요율 변동 없음)'
if old2 in h:
    # 카드 수수료: 12/23 관점 ① 재확인(작업기록 행 988)·/sources/ 12-23과 맞춤
    h = h.replace(old2, '확인일 2026-12-23(2026-08-11 하반기 선정 보도자료, 요율 변동 없음)'); open(p, 'w', encoding='utf-8').write(h); changed += 1
p = os.path.join(root, 'calc', 'card-fee', 'index.html')
h = open(p, encoding='utf-8').read()
if old2 in h:
    h = h.replace(old2, '확인일 2026-12-23(2026-08-11 하반기 선정 보도자료, 요율 변동 없음)'); open(p, 'w', encoding='utf-8').write(h); changed += 1
print('바뀐 파일', changed)
