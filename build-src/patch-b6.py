# patch-b6 — 관점 ⑥ 사이트 안 이동: 다른 해설의 '같이 읽을 해설'에 한 번도 안 걸린 해설(들어오는 링크 = 해설 목록 + 계산기 1곳뿐)을
# 같은 계산기를 쓰는 해설 2곳의 '같이 읽을 해설'에 카드로 더한다(최대 3장). '같이 읽을 해설'이 없는 해설엔 같은 계산기 해설 2장으로 새로 만든다.
# 카드 제목 = 대상 h1, 설명 = 대상 meta description (기존 카드와 같은 규칙). 다시 돌려도 같은 결과(멱등).
import os,re,sys,html
root=sys.argv[1] if len(sys.argv)>1 else '.'
G=os.path.join(root,'guide')
def rd(g): return open(os.path.join(G,g,'index.html'),encoding='utf-8').read()
def wr(g,h): open(os.path.join(G,g,'index.html'),'w',encoding='utf-8').write(h)
gs=sorted(d for d in os.listdir(G) if os.path.isfile(os.path.join(G,d,'index.html')))
H={g:rd(g) for g in gs}
def calc_of(h):
    i=h.find('<h2>바로 계산하기</h2>');
    if i<0: return []
    return re.findall(r'href="(/calc/[^"]+/)"',h[i:h.find('</div>',i)])
def rel(h):
    i=h.find('<h2>같이 읽을 해설</h2>')
    if i<0: return None
    return re.findall(r'href="/guide/([^"/]+)/"',h[i:h.find('</div>',i)])
def card(g):
    h=H[g];t=re.search(r'<h1>(.*?)</h1>',h,re.S).group(1).strip();d=re.search(r'<meta name="description" content="([^"]*)"',h).group(1)
    return f'<a class="card" href="/guide/{g}/"><b>{t}</b><span>{d}</span></a>'
ALL={}
for dp,dn,fn in os.walk(root):
    if '.git' in dp or 'build-src' in dp: continue
    if 'index.html' in fn: ALL[dp]=open(os.path.join(dp,'index.html'),encoding='utf-8').read()
def incoming(g):  # 사이트 전체에서 이 해설로 오는 페이지 수(해설 목록 포함)
    u=f'href="/guide/{g}/"'
    return sum(1 for dp,h in ALL.items() if u in h and os.path.basename(dp)!=g)
TARGET=[g for g in gs if incoming(g)<3]
print('대상(들어오는 페이지 2곳 이하)',TARGET)
FALLBACK={'card-fee-preferential-rates':['vat-payable-and-refund','simplified-vs-general-vat']}
changed=set()
# 1) '같이 읽을 해설' 없는 해설
for g in gs:
    if rel(H[g]) is None:
        cs=calc_of(H[g]);cand=[o for o in gs if o!=g and set(calc_of(H[o]))&set(cs)][:2]
        # 같은 계산기를 쓰는 해설이 없으면 같은 독자(매장 사장님)가 이어 볼 해설로 직접 지정
        if len(cand)<2: cand=(cand+[o for o in FALLBACK.get(g,[]) if o in H and o not in cand])[:2]
        if len(cand)<2: print('후보 부족',g,cand);continue
        blk='<h2>같이 읽을 해설</h2><div class="grid">'+''.join(card(o) for o in cand)+'</div>'
        H[g]=H[g].replace('</main>',blk+'</main>',1);changed.add(g)
# 2) 들어오는 '같이 읽을' 링크 0인 해설 → 같은 계산기 해설 2곳에 카드 추가
for g in TARGET:
    cs=set(calc_of(H[g]))
    have=[o for o in gs if o!=g and g in (rel(H[o]) or [])]
    need=max(0,2-len(have))
    if not need: continue
    ok=lambda o:o!=g and o not in TARGET and rel(H[o]) is not None and g not in rel(H[o]) and len(rel(H[o]))<3
    cand=[o for o in gs if ok(o) and cs&set(calc_of(H[o]))]
    if len(cand)<need: cand+=[o for o in gs if ok(o) and o not in cand and any(c in H[o] for c in cs)]
    cand=cand[:need]
    for o in cand:
        h=H[o];i=h.find('<h2>같이 읽을 해설</h2>');j=h.find('</div>',i)
        H[o]=h[:j]+card(g)+h[j:];changed.add(o)
    if not cand: print('후보 없음',g)
for g in changed: wr(g,H[g])
print('바뀐 해설',len(changed),sorted(changed))

# --- 2부: 낡은 개수·빠진 연결 (관점 ⑥, 12/23) ---
# ① '어떤 계산기를 써야 하나' 제목의 '계산기 30개'(지금 31개) → 개수 빼기: 계산기를 더할 때마다 이 제목을 링크 글자로 쓰는 35쪽이 낡지 않게
OLD='셀러·사장님 계산기 30개 고르는 법';NEW='셀러·사장님 계산기 고르는 법'
n=0
for dp,dn,fn in os.walk(root):
    if '.git' in dp or 'build-src' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f);h=open(p,encoding='utf-8').read()
        if OLD in h: open(p,'w',encoding='utf-8').write(h.replace(OLD,NEW));n+=1
print('제목 개수 뺀 파일',n)
# ② 소개 페이지 개수(30개·60편 → 지금 31개·80편)
p=os.path.join(root,'about','index.html');h=open(p,encoding='utf-8').read()
h2=h.replace('지금 계산기 30개와 해설 60편이 있습니다.','지금 계산기 31개와 해설 80편이 있습니다.')
if h2!=h: open(p,'w',encoding='utf-8').write(h2);print('소개 개수 고침')
# ③ 종합소득세 계산기 '같이 쓰는 계산기'에 3.3%·기타소득 — 5월 종소세 신고 때 미리 떼인 3.3%·8.8%를 정산하므로 이어서 쓰는 계산기
p=os.path.join(root,'calc','income-tax','index.html');h=open(p,encoding='utf-8').read()
i=h.find('<h2>같이 쓰는 계산기</h2>');j=h.find('</div>',i)
add=''
if 'href="/calc/withholding-3-3/"' not in h[i:j]: add+='<a class="card" href="/calc/withholding-3-3/"><b>프리랜서 3.3% 원천징수</b><span>미리 떼인 3.3%(2027년 지급분부터 2.2%)와 실수령액</span></a>'
if 'href="/calc/other-income/"' not in h[i:j]: add+='<a class="card" href="/calc/other-income/"><b>기타소득 8.8%</b><span>강연료·원고료 등 일시 소득 세금·실수령액</span></a>'
if add: open(p,'w',encoding='utf-8').write(h[:j]+add+h[j:]);print('종소세 같이 쓰는 계산기 2장 추가')
# ④ '같이 읽을 해설'이 1장뿐인 해설에 1장 더(공급사 단가 비교 → 대량 구매 할인)
H={g:rd(g) for g in gs}
MORE={'supplier-unit-cost-compare':'bulk-purchase-discount'}
for g,o in MORE.items():
    r=rel(H[g])
    if r is not None and len(r)<2 and o not in r:
        h=H[g];i=h.find('<h2>같이 읽을 해설</h2>');j=h.find('</div>',i);wr(g,h[:j]+card(o)+h[j:]);print('같이 읽을 해설 1장 추가',g)
# ⑤ sitemap lastmod: 제목·본문 문장이 바뀐 3쪽만(링크 카드만 늘어난 쪽은 그대로)
p=os.path.join(root,'sitemap.xml');s=open(p,encoding='utf-8').read()
for u in ['/about/','/guide/which-calculator/','/guide/card-fee-preferential-rates/','/calc/income-tax/']:
    s=re.sub(r'(<loc>https://delocalc\.com'+re.escape(u)+r'</loc><lastmod>)[0-9-]+',r'\g<1>2026-12-23',s)
open(p,'w',encoding='utf-8').write(s)
