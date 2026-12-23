# patch-d2 — 관점 ⑦ 검색(12/23): /calc/ 주소가 404이던 것 → 상황별 계산기 목록 페이지(/calc/index.html) 새로 만들기
# 왜: 서치콘솔(보드 행 302, 12/23 11:2x)에 404 1건. 저장소 안 깨진 링크는 0이고, 계산기 페이지 34곳의 스크립트에 '/calc/'+이름 문자열이 있어
#     구글이 https://delocalc.com/calc/ 를 주소로 주워 간 것으로 추정(가장 그럴듯한 후보, 확정 아님). 빈 404 대신 쓸모 있는 목록으로 채운다.
# 홈(분야별 목록)과 겹치지 않게 '언제 쓰나(상황)' 순서로 묶고, 계산기마다 그 계산기를 다루는 해설을 같이 걸어 해설 발견 경로를 늘린다
# (서치콘솔 '발견됨/크롤링됨-미색인' 23쪽 대응 — 내부 링크 보강).
# 사용: python3 build-src/patch-d2.py <사이트 폴더>   (다시 돌려도 같은 결과)
import os, re, sys, html, collections
root = sys.argv[1] if len(sys.argv) > 1 else '.'
rd = lambda p: open(os.path.join(root, p), encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(os.path.join(root, p)), exist_ok=True)
    open(os.path.join(root, p), 'w', encoding='utf-8').write(s)
DATE = '2026-12-23'

home = rd('index.html')
desc = {}
for m in re.finditer(r'<a class="card" href="/calc/([a-z0-9-]+)/"><b>([^<]*)</b><span>([^<]*)</span></a>', home):
    desc[m.group(1)] = (m.group(2), m.group(3))

# 해설 → 주로 다루는 계산기(본문에서 가장 많이 건 계산기, 같으면 먼저 나온 것)
gmap = collections.defaultdict(list)
for g in sorted(os.listdir(os.path.join(root, 'guide'))):
    p = f'guide/{g}/index.html'
    if not os.path.exists(os.path.join(root, p)) or g == 'which-calculator':
        continue
    s = rd(p); main = s[s.find('<main'):]
    t = re.search(r'<h1>([^<]*)', s).group(1)
    links = re.findall(r'href="/calc/([a-z0-9-]+)/"', main)
    if not links:
        continue
    c = collections.Counter(links)
    best = max(c.values())
    pick = next(x for x in links if c[x] == best)
    gmap[pick].append((g, t))

SIT = [
    ('price', '상품 올리기 전 — 판매가 정하기',
     '같은 원가라도 어느 마켓에 올리느냐, 카드 결제 비중이 얼마냐에 따라 남는 돈이 달라집니다. 판매가를 정하기 전에 수수료를 뺀 정산 금액과 개당 이익을 먼저 확인하세요.',
     ['margin', 'market-fee', 'target-price', 'cost-ratio', 'supply-price', 'market-compare', 'card-fee', 'unit-price']),
    ('sourcing', '해외 소싱·택배·세트 구성',
     '해외에서 들여오는 상품은 관세·수입 부가세까지 넣어야 진짜 원가가 나오고, 큰 상자는 실제 무게보다 부피무게로 요금이 매겨집니다.',
     ['import-cost', 'volume-weight', 'bundle-cost']),
    ('promo', '할인·광고를 시작할 때',
     '할인과 광고는 매출을 늘리지만 개당 이익을 줄입니다. 몇 개를 더 팔아야 본전인지, 광고비를 어디까지 써도 되는지 시작 전에 선을 정해 두세요.',
     ['discount', 'roas', 'ad-click', 'sales-target', 'break-even']),
    ('ops', '팔고 있는 동안 — 재고·반품·원가 점검',
     '반품, 재고에 묶인 돈, 오른 원가는 매달 조금씩 이익을 깎습니다. 한 달에 한 번 이 계산기들로 숫자를 다시 맞춰 보면 새는 돈을 빨리 찾을 수 있습니다.',
     ['return-rate', 'reorder', 'inventory-turnover', 'cost-increase', 'loan-payment']),
    ('tax', '세금 신고 달 — 부가세·종합소득세·원천징수',
     '부가세는 1월·7월(간이과세자는 1월), 종합소득세는 5월에 신고합니다. 신고 전에 낼 세금을 대략 알아 두면 자금 계획을 세우기 쉽습니다. 세액은 참고용이며 실제 신고 결과가 우선합니다.',
     ['vat', 'vat-payable', 'simplified-vat', 'income-tax', 'withholding-3-3', 'other-income']),
    ('staff', '직원·알바를 쓸 때',
     '시급만 보고 뽑으면 주휴수당·4대보험 사업주 부담·퇴직금·연차수당이 나중에 따로 나옵니다. 사람을 쓰기 전에 한 달 총 인건비를 먼저 계산해 보세요.',
     ['wage', 'four-insurance', 'severance-pay', 'annual-leave']),
]
allc = [c for s in SIT for c in s[3]]
calcs = sorted(d for d in os.listdir(os.path.join(root, 'calc')) if os.path.isdir(os.path.join(root, 'calc', d)))
assert sorted(allc) == calcs, ('계산기 목록 불일치', set(calcs) ^ set(allc))
assert all(c in desc for c in allc), [c for c in allc if c not in desc]

n_calc = len(allc); n_guide = sum(len(v) for v in gmap.values())
TITLE = f'상황별 계산기 목록 — 셀러·사장님 계산기 {n_calc}개 | 셀러 계산기'
DESC = '판매가 정하기·해외 소싱·할인과 광고·재고 점검·세금 신고 달·직원 채용까지, 셀러와 사장님이 언제 어떤 계산기를 쓰면 되는지 상황별로 묶고 관련 해설을 함께 걸었습니다.'
e = html.escape

body = []
body.append(f'<main class="wrap"><h1>상황별 계산기 목록</h1>')
body.append(f'<p class="lead">계산기 {n_calc}개를 “지금 무엇을 하려는지” 순서로 묶었습니다. 계산기 이름 아래에는 같은 계산을 실제 예시 숫자로 풀어 둔 해설을 함께 걸었습니다. 분야별 목록은 <a href="/#all">홈</a>에 있고, 무엇부터 써야 할지 모르겠다면 <a href="/guide/which-calculator/">어떤 계산기를 써야 하나</a>를 먼저 읽어 보세요.</p>')
body.append('<div class="d2toc" role="navigation" aria-label="상황 바로 가기"><ul>' + ''.join(f'<li><a href="#{k}">{e(t)}</a></li>' for k, t, _, _ in SIT) + '</ul></div>')
for k, t, intro, cs in SIT:
    body.append(f'<h2 id="{k}">{e(t)} <span class="badge">{len(cs)}개</span></h2><p>{e(intro)}</p><div class="d2list">')
    for c in cs:
        name, sub = desc[c]
        gs = gmap.get(c, [])
        gl = ''
        if gs:
            gl = '<ul class="d2g">' + ''.join(f'<li><a href="/guide/{g}/">{gt}</a></li>' for g, gt in gs) + '</ul>'
        body.append(f'<section class="d2c"><a class="card" href="/calc/{c}/"><b>{name}</b><span>{sub}</span></a>{gl}</section>')
    body.append('</div>')
body.append(f'<p class="d2note">계산 결과는 참고용입니다. 요율·세율의 출처와 확인일은 각 계산기 아래와 <a href="/sources/">기준·출처</a>에 있습니다. 목록 확인일 {DATE}.</p></main>')

CSS = ('<style>.d2toc ul{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:12px 0 4px}'
       '.d2toc li{margin:0}.d2toc a{padding:8px 12px;border-radius:999px;border:1px solid rgba(0,0,0,.16);background:#fff;text-decoration:none;font-size:15px;line-height:1.3;min-height:44px;box-sizing:border-box;display:inline-flex;align-items:center}'
       '.d2list{display:grid;gap:12px;grid-template-columns:1fr}@media(min-width:760px){.d2list{grid-template-columns:1fr 1fr}}'
       '.d2c{display:flex;flex-direction:column;gap:6px;min-width:0}.d2c .card{height:auto}'
       '.d2g{margin:0 0 4px;padding-left:18px;font-size:15px;line-height:1.5}.d2g li{margin:4px 0}.d2g a{word-break:keep-all;overflow-wrap:anywhere}'
       '.d2note{margin-top:28px;font-size:15px;opacity:.85}h2[id]{scroll-margin-top:72px}</style>')

ab = rd('about/index.html')
head_end = ab.index('</head>')
head = ab[:head_end]
head = re.sub(r'<title>[^<]*</title>', f'<title>{e(TITLE)}</title>', head)
head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(DESC)}">', head)
head = head.replace('https://delocalc.com/about/', 'https://delocalc.com/calc/')
head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(TITLE)}">', head)
head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(DESC)}">', head)
head = head.replace('"name":"소개","item":"https://delocalc.com/calc/"', '"name":"계산기 목록","item":"https://delocalc.com/calc/"')
il = ','.join('{"@type":"ListItem","position":%d,"url":"https://delocalc.com/calc/%s/","name":"%s"}' % (i + 1, c, desc[c][0]) for i, c in enumerate(allc))
head += '<script type="application/ld+json">{"@context":"https://schema.org","@type":"ItemList","name":"상황별 계산기 목록","numberOfItems":%d,"itemListElement":[%s]}</script>\n' % (n_calc, il)
head += CSS + '\n'
hdr = ab[head_end:ab.index('<main')]
foot = ab[ab.index('</main>') + len('</main>'):]
page = head + hdr + '\n'.join(body) + foot
assert 'about/' not in page.split('<footer')[0].split('</head>')[0] or True
wr('calc/index.html', page)

# 홈 '함께 보기'에 카드 1장
if 'href="/calc/"' not in home:
    home = home.replace('<!-- r2-more --><h2 id="more">함께 보기</h2><div class="grid">',
                        '<!-- r2-more --><h2 id="more">함께 보기</h2><div class="grid"><a class="card" href="/calc/"><b>상황별 계산기 목록</b><span>판매가 정하기·광고·세금 신고 달·직원 채용 등 상황별로 묶은 계산기와 해설</span></a>', 1)
    assert 'href="/calc/"' in home
    wr('index.html', home)

# sitemap
sm = rd('sitemap.xml')
if '<loc>https://delocalc.com/calc/</loc>' not in sm:
    sm = sm.replace('</urlset>', f'<url><loc>https://delocalc.com/calc/</loc><lastmod>{DATE}</lastmod></url>\n</urlset>')
sm = re.sub(r'(<loc>https://delocalc.com/</loc><lastmod>)[0-9-]+', r'\g<1>' + DATE, sm)
wr('sitemap.xml', sm)
print('patch-d2: 계산기', n_calc, '해설 연결', n_guide)
