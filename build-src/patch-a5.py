# patch-a5 (관점 ⑤ 결과 설명·⑪ 처음 쓰는 사람): app 아래 '참고용 계산입니다' 상자가 31개 탭의 가정 4,400자를 한꺼번에 보여 주던 것을
# 지금 연 탭의 가정만 보이게 바꾸고(나머지는 '모든 계산기의 계산 가정 보기' 접기 안, 계산기 페이지 끼워 넣기에서는 접기 숨김),
# 기타소득 탭 가정 문장 추가, '근로소득·기타소득·일용직은 계산 방식이 다릅니다'(기타소득 탭 생기기 전 문장) 고침. 두 번 돌려도 같음.
import re, sys, pathlib
p = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.') / 'app/index.html'
h = p.read_text(encoding='utf-8')
if 'id="a5note"' in h:
    print('patch-a5: 이미 적용'); sys.exit(0)
m = re.search(r'<div class="note"><b>참고용 계산입니다\.</b> (.*?)</div>', h)
assert m, 'note 못 찾음'
body = m.group(1)
assert '<' not in body
sents = [s if s.endswith('.') else s + '.' for s in body.split('. ')]
VATSET = 'margin fee supply vat disc bep tp raise cmp vdue set roas adc goal ret'
RULES = [  # (문장 첫머리, 탭들)
 ('실제 정산·세액은', None),
 ('부가세 10%는', VATSET), ('일반과세자 계산은', 'margin supply vat bep tp raise cmp vdue set'),
 ('플랫폼 수수료율은', 'margin fee cmp tp ret'), ('수수료 탭의', 'fee'), ('원가율 탭은', 'mk'), ('반품률 탭은', 'ret'),
 ('간이과세 탭은', 'simple'), ('카드수수료 탭은', 'card'), ('시급·월급 탭은', 'wage'), ('연장·야간·휴일 수당', 'wage'),
 ('광고 클릭 탭은', 'adc'), ('원가 인상 탭은', 'raise'), ('재고회전 탭의', 'turn'), ('마켓 비교 탭의', 'cmp'),
 ('부가세 납부액 탭은', 'vdue'), ('수입 원가 탭은', 'imp'), ('개별소비세·FTA', 'imp'), ('관세율 기본값', 'imp'),
 ('부피무게 탭의', 'vol'), ('단가 비교 탭은', 'unit'), ('4대보험 탭은', 'ins'), ('건강보험 보수월액', 'ins'), ('정확한 금액은 4대사회보험', 'ins'),
 ('종합소득세 탭은', 'itax'), ('실제 신고는 홈택스', 'itax'), ('3.3% 원천징수 탭은', 'wht'), ('근로소득·기타소득·일용직은', 'wht'),
 ('퇴직금 탭은', 'sev'), ('연차 탭은', 'leave'), ('대출 상환 탭은', 'loan'),
]
FIX = {'근로소득·기타소득·일용직은 계산 방식이 다릅니다.': '근로소득·일용직은 계산 방식이 다르고, 강연료·원고료 같은 기타소득은 기타소득 8.8% 탭에서 계산합니다.'}
OTH = ('기타소득 8.8% 탭은 강연료·원고료·심사비처럼 고용 관계 없이 일시적으로 받는 돈의 원천징수(소득세 20% + 지방소득세 10%)만 계산하며 세액의 원 미만은 버립니다 — '
       '연 기타소득금액 300만 원을 넘을 때의 종합과세, 5월 종합소득세 신고 때의 정산(환급·추가 납부)은 넣지 않았습니다.')
first, spans = None, []
for s in sents:
    hit = [r for r in RULES if s.startswith(r[0])]
    assert len(hit) == 1, ('문장 배정 실패', s[:40])
    tabs = hit[0][1]
    if tabs is None:
        first = s; continue
    spans.append('<span data-t="%s">%s</span>' % (tabs, FIX.get(s, s)))
    if s.startswith('근로소득·기타소득·일용직은'):
        spans.append('<span data-t="oth">%s</span>' % OTH)
assert first and len(spans) == len(sents)
new = ('<div class="note" id="a5note"><b>참고용 계산입니다.</b> %s<span id="a5cur"></span>'
       '<details class="a5all"><summary>모든 계산기의 계산 가정 보기</summary><p>%s</p></details></div>') % (first, ' '.join(spans))
h = h.replace(m.group(0), new, 1)
css = ('/* a5-note */.note #a5cur{color:var(--ink)}.a5all{margin-top:10px}.a5all summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:600;color:var(--ink)}'
       '.a5all p{margin:6px 0 0}body.embed .a5all{display:none}\n')
h = h.replace('</style>', css + '</style>', 1)
old = "function show(t,fromHash){if(!DESC[t])t='margin';cur=t;"
assert old in h
h = h.replace(old, old + "a5note(t);", 1)
js = ("function a5note(t){try{var c=document.getElementById('a5cur');if(!c)return;var s=[].slice.call(document.querySelectorAll('#a5note [data-t]'))"
      ".filter(function(x){return (' '+x.getAttribute('data-t')+' ').indexOf(' '+t+' ')>=0}).map(function(x){return x.textContent});c.textContent=s.length?' '+s.join(' '):''}catch(e){}}\n")
h = h.replace(old, js + old, 1)
p.write_text(h, encoding='utf-8')
print('patch-a5: 적용 — 문장 %d개 탭별 배정 + 기타소득 1개' % (len(spans) - 1))
