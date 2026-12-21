#!/usr/bin/env python3
"""patch-z2 — seo-audit(보드 행 515·533, 12/21) 빠른 수정: 짧은 설명문(50자 미만) 보강 + 404 noindex.
사용: python3 build-src/patch-z2.py <사이트 폴더>  (여러 번 돌려도 같은 결과)"""
import os,re,sys
root=sys.argv[1]
D={
 'about/index.html':'셀러 계산기는 DELO가 만듭니다. 수수료·세율을 공식 출처에서 확인하는 방법, 확인일 표시 원칙, 틀린 곳을 고치는 절차와 문의 방법을 정리했습니다.',
 'contact/index.html':'셀러 계산기의 계산 오류·바뀐 요율 제보와 문의 방법입니다. 보내는 곳, 함께 적어 주시면 좋은 내용, 확인하고 고치기까지의 답변 절차를 안내합니다.',
 'guide/index.html':'셀러·사장님 계산 해설 모음 — 마진·마켓 수수료·부가세·종합소득세·4대보험·인건비를 실제 예시 숫자로 풀고, 바로 쓸 계산기로 이어 줍니다.',
 'privacy/index.html':'셀러 계산기 개인정보처리방침 — 입력한 숫자는 서버로 보내지 않고 내 기기에서만 계산합니다. 광고 쿠키와 거부 방법, 쿠키 없이 세는 방문 집계를 안내합니다.',
 'sources/index.html':'셀러 계산기에 쓴 마켓 수수료·부가세율·소득세율·4대보험 요율·최저임금의 공식 출처와 확인일 목록입니다. 바뀐 값이 있으면 문의로 알려 주세요.',
 '404.html':'찾는 페이지가 없거나 주소가 바뀌었습니다. 셀러 계산기 홈에서 마진·수수료·세금 계산기를 다시 찾아보세요.',
}
n=0
for f,d in D.items():
    p=os.path.join(root,f);h0=open(p,encoding='utf-8').read()
    h=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m.group(1)+d+m.group(2),h0,count=1)
    h=re.sub(r'(<meta property="og:description" content=")[^"]*(")',lambda m:m.group(1)+d+m.group(2),h,count=1)
    if f=='404.html' and 'name="robots"' not in h: h=h.replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)
    if h!=h0: open(p,'w',encoding='utf-8').write(h);n+=1
print('patch-z2: 바뀐 쪽',n,'/',len(D))
