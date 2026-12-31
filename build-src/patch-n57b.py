#!/usr/bin/env python3
# n57b: 카드 1217 — 계산기 쪽 '적게 신고했다면(수정신고)' 설명·예시, 고친 기록, sitemap lastmod. 멱등(<!--n57--> 표시).
import sys,os,re
root=sys.argv[1] if len(sys.argv)>1 else '.';n=0
p=os.path.join(root,'calc/late-filing-penalty/index.html');s=open(p,encoding='utf-8').read()
if '<!--n57-->' not in s:
    a='<p>→ 40일 늦으면(3월 6일) 148,580원</p></div>'
    assert s.count(a)==1,'n57b: 예시 못 찾음'
    add=('<!--n57--><h2>기한 안에 신고했는데 적게 신고했다면 — 수정신고</h2>'
     '<p>신고는 기한 안에 했지만 매출을 빠뜨려 세금을 덜 냈다면 무신고가 아니라 <b>과소신고</b>입니다. 계산기에서 \'적게 신고함\'을 고르고 더 내야 할 세금(처음 신고보다 늘어난 납부세액)을 넣으세요.</p>'
     '<ol><li>과소신고가산세 = 더 낼 세금 × 10% (국세기본법 제47조의3①, 부정행위가 아닌 일반 과소신고)</li>'
     '<li>수정신고 감면 = 기한 뒤 1개월 이내 90%, 3개월 이내 75%, 6개월 이내 50%, 1년 이내 30%, 1년 6개월 이내 20%, 2년 이내 10% (제48조②1호)</li>'
     '<li>납부지연가산세 = 더 낼 세금 × 0.022% × 날수 — 감면 없음</li></ol>'
     '<div class="ex"><p><b>입력</b> 부가세 더 낼 세금 1,000,000원, 기한 2027-01-25, 2027-02-04에 수정신고·납부</p><p>→ 과소신고가산세 100,000원 × (1 − 90%) = 10,000원 + 납부지연가산세 1,980원 = 11,980원</p><p>→ 40일 늦으면(3월 6일, 75% 감면) 25,000원 + 8,580원 = 33,580원</p></div>'
     '<p>세무서가 고칠 것을 미리 알고 낸 수정신고(과세자료 해명 통지를 받은 뒤 등)는 감면이 없습니다. 부정행위(40%)·초과환급신고는 넣지 않았습니다. 참고용 — 확정 금액은 홈택스 수정신고서로 확인하세요. 기준 국가법령정보센터 국세기본법(시행 2026.10.2.) · 확인일 2026-12-31</p>')
    s=s.replace(a,a+add);open(p,'w',encoding='utf-8').write(s);n+=1
p=os.path.join(root,'updates/index.html');s=open(p,encoding='utf-8').read()
if '<!--n57-->' not in s:
    a='<!--n56--><div class="src">'
    assert s.count(a)==1,'n57b: 고친 기록 자리 못 찾음'
    s=s.replace(a,'<!--n57--><div class="src"><b>2026-12-31 · <a href="/calc/late-filing-penalty/">기한 후 신고 가산세</a> · 기능 추가</b><span>\'적게 신고함(수정신고)\'을 고를 수 있게 했습니다 — 과소신고가산세 10%에 수정신고 감면(1개월 90%~2년 10%)과 납부지연가산세를 계산합니다. 기존 \'신고 안 함\' 계산은 그대로입니다. 근거 국세기본법 제47조의3·제48조②1호.</span></div>\n'+a,1)
    open(p,'w',encoding='utf-8').write(s);n+=1
p=os.path.join(root,'sitemap.xml');s=open(p,encoding='utf-8').read()
for loc in ['https://delocalc.com/calc/late-filing-penalty/','https://delocalc.com/updates/']:
    m=re.search(re.escape('<loc>'+loc+'</loc><lastmod>')+r'(\d{4}-\d\d-\d\d)',s)
    if m and m.group(1)<'2026-12-31':
        s=s[:m.start(1)]+'2026-12-31'+s[m.end(1):];n+=1
open(p,'w',encoding='utf-8').write(s)
print('n57b: %d곳'%n)
