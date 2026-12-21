#!/usr/bin/env python3
"""patch-x1 — 계산기 쪽 '자세히 풀어 보기' 고유 본문 삽입 (NB06 보드 행 515 애드센스 '가치가 별로 없는 콘텐츠', 12/20~)
사용: python3 build-src/patch-x1.py <사이트 폴더>
본문은 x1_content.py(페이지마다 따로 쓴 글, 숫자는 Calc와 같은 식으로 계산). '<h2>기준과 출처</h2>' 바로 앞에 넣는다.
여러 번 돌려도 같은 결과(기존 x1 블록을 지우고 다시 만든다)."""
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x1_content as X
root=sys.argv[1]
BLK=re.compile(r'<!--x1-->.*?<!--/x1-->',re.S)
CSS=('<style id="x1-css">.x1 h3{font-size:17px;margin:18px 0 6px;line-height:1.45}.x1 p,.x1 li{font-size:16px;line-height:1.7}'
 '.x1 ul{padding-left:20px;margin:8px 0}.x1 li{margin:6px 0}.x1 table{border-collapse:collapse;margin:10px 0;font-size:16px}'
 '.x1 th,.x1 td{border:1px solid var(--line,#d9dee8);padding:8px 10px;text-align:left;word-break:keep-all}.x1 td{white-space:nowrap}@media(max-width:480px){.x1 table{width:100%;font-size:15px}.x1 th,.x1 td{padding:6px 4px;white-space:normal}}.x1-note{font-size:14px!important;opacity:.8}</style>')
OLD_VAT_SRC='<p class="srcline">이 계산기는 법정 요율이 없는 계산이라 입력한 값으로만 계산합니다. 마켓 수수료처럼 판매자마다 다른 값은 내 판매자 화면의 요율을 직접 넣으세요.'
NEW_VAT_SRC=('<p class="srcline">일반과세자 부가가치세율 10% — 부가가치세법 제30조 · 출처 <a href="https://www.law.go.kr/법령/부가가치세법" target="_blank" rel="noopener">국가법령정보센터</a> · 확인일 2026-12-20. '
 '면세·영세율 거래와 간이과세자 납부세액은 계산 방식이 다릅니다.')
n=0
for slug in X.PAGES:
    f=os.path.join(root,'calc',slug,'index.html')
    h0=open(f,encoding='utf-8').read()
    h=re.sub(r'<style id="x1-css">.*?</style>','',BLK.sub('',h0),flags=re.S)
    i=h.find('<h2>기준과 출처</h2>')
    if i<0: print('건너뜀(기준과 출처 없음):',slug); continue
    h=h[:i]+'<!--x1--><div class="x1">'+X.render(slug)+'</div><!--/x1-->'+h[i:]
    h=h.replace('</head>',CSS+'</head>',1)
    if slug=='vat': h=h.replace(OLD_VAT_SRC,NEW_VAT_SRC)
    if h!=h0: open(f,'w',encoding='utf-8').write(h); n+=1
print('patch-x1: 바뀐 쪽',n,'/',len(X.PAGES))
