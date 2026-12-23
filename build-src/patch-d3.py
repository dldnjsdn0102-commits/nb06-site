# patch-d3 — 관점 ⑦ 검색(12/23): 계산기 본체 /app/(계산기 페이지 31곳이 iframe ?embed=1&t=탭 으로 여는 같은 파일)에
# <meta name="robots" content="noindex, indexifembedded"> — 따로 검색에 '셀러 계산기 시제품'으로 뜨거나 ?embed=1&t=… 31개 주소가
# '크롤링됨-미색인'으로 쌓이지 않게 하고, 계산기 페이지 안에 끼워진 내용은 그 페이지 내용으로 계속 색인되게(구글 indexifembedded 규칙).
# deploy-prep.js는 원래 app/ 의 noindex를 허용. 사용: python3 build-src/patch-d3.py <사이트 폴더> (다시 돌려도 같음)
import os, sys
p = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '.', 'app', 'index.html')
s = open(p, encoding='utf-8').read()
tag = '<meta name="robots" content="noindex, indexifembedded">'
if tag not in s:
    a = '<meta name="viewport" content="width=device-width,initial-scale=1">'
    assert s.count(a) == 1
    s = s.replace(a, a + '\n' + tag, 1)
    open(p, 'w', encoding='utf-8').write(s)
print('patch-d3 ok')
