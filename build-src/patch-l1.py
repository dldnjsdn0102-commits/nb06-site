#!/usr/bin/env python3
"""patch-l1 — 계산기 쪽 '관련 해설 더 보기' 역링크 (NB06 행 285 ③ 12/18 내부 링크 보강)
사용: python3 build-src/patch-l1.py <사이트 폴더>
해설 쪽이 링크하는 계산기마다, 그 계산기 쪽 '관련 해설' 카드에 없는 해설을 글자 목록으로 붙인다.
여러 번 돌려도 같은 결과(기존 l1 블록을 지우고 다시 만든다)."""
import os,re,sys,html
root=sys.argv[1]
G=os.path.join(root,'guide'); C=os.path.join(root,'calc')
def title(h):
    m=re.search(r'<h1[^>]*>(.*?)</h1>',h,re.S) or re.search(r'<title>(.*?)</title>',h,re.S)
    t=re.sub(r'<[^>]+>','',m.group(1)).strip() if m else ''
    return re.sub(r'\s*[|·–-]\s*델로 ?계산기.*$','',t).strip()
guides={}
for d in sorted(os.listdir(G)):
    f=os.path.join(G,d,'index.html')
    if not os.path.isfile(f): continue
    h=open(f,encoding='utf-8').read()
    if re.search(r'<meta[^>]+name="robots"[^>]+noindex',h): continue
    calcs=set(re.findall(r'href="(?:https://delocalc\.com)?/calc/([a-z0-9-]+)/"',h))
    guides[d]=(title(h),calcs)
BLK=re.compile(r'\n?<!--l1-->.*?<!--/l1-->',re.S)
STYLE=('<style id="l1-css">.l1-more{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:8px}'
 '.l1-more a{display:flex;align-items:center;min-height:48px;padding:10px 14px;border:1px solid var(--line,#d9dee8);'
 'border-radius:12px;background:var(--card,#fff);color:var(--link,#1f3a8a);font-size:16px;line-height:1.4;'
 'text-decoration:none;font-weight:500;box-sizing:border-box;overflow-wrap:anywhere}'
 '.l1-more a:active,.l1-more a:hover{border-color:var(--navy,#1b2a4a)}'
 '.l1-h{font-size:17px;margin:18px 0 0}</style>')
changed=0;total=0
for d in sorted(os.listdir(C)):
    f=os.path.join(C,d,'index.html')
    if not os.path.isfile(f): continue
    h0=open(f,encoding='utf-8').read()
    h=BLK.sub('',h0).replace(STYLE,'')
    i=h.find('<h2>관련 해설</h2>')
    rel=[g for g,(t,cs) in guides.items() if d in cs]
    if i<0 or not rel:
        if h!=h0: open(f,'w',encoding='utf-8').write(h); changed+=1
        continue
    j=h.find('<h2>',i+5)
    if j<0: continue
    sect=h[i:j]
    have=set(re.findall(r'href="(?:https://delocalc\.com)?/guide/([a-z0-9-]+)/"',sect))
    miss=[g for g in rel if g not in have and guides[g][0]]
    if not miss:
        if h!=h0: open(f,'w',encoding='utf-8').write(h); changed+=1
        continue
    items=''.join(f'<li><a href="/guide/{g}/">{html.escape(guides[g][0],quote=False)}</a></li>' for g in miss)
    blk=f'\n<!--l1--><h3 class="l1-h">이 계산기 관련 해설 더 보기 ({len(miss)})</h3><ul class="l1-more">{items}</ul><!--/l1-->'
    h=h[:j].rstrip('\n')+blk+'\n'+h[j:]
    if 'id="l1-css"' not in h: h=h.replace('</head>',STYLE+'</head>',1)
    total+=len(miss)
    if h!=h0: open(f,'w',encoding='utf-8').write(h); changed+=1
print(f'patch-l1: 계산기 쪽 {changed}개 변경, 역링크 {total}개')
