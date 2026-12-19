#!/usr/bin/env python3
"""g1-art: 홈 첫 화면 그림 1장 + 분야 제목 옆 아이콘 5장(Gemini/Flow 그림, 행 259).
사용: python3 patch-g1.py <저장소 루트> <그림 폴더(nb06-hero.png, fee/tax/ad/ops/pay.png)>  — 두 번 돌려도 같음.
그림 폴더 없이 이미 assets/img/*.webp가 있으면 그림 변환은 건너뜀."""
import sys,os
root=sys.argv[1]; art=sys.argv[2] if len(sys.argv)>2 else None
out=os.path.join(root,'assets','img'); os.makedirs(out,exist_ok=True)
if art:
    from PIL import Image
    im=Image.open(os.path.join(art,'nb06-hero.png')).convert('RGB')
    for w in (800,1600):
        im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(os.path.join(out,f'hero-{w}.webp'),'WEBP',quality=78,method=6)
    for k in ('fee','tax','ad','ops','pay'):
        ic=Image.open(os.path.join(art,k+'.png')).convert('RGBA')
        ic.resize((96,96),Image.LANCZOS).save(os.path.join(out,f'ic-{k}.webp'),'WEBP',quality=85,method=6)
p=os.path.join(root,'index.html'); h=open(p,encoding='utf-8').read()
if '<!-- g1-art -->' in h: print('already'); sys.exit(0)
LEAD_END='입력값은 저장하지 않습니다.</p><!-- h2-recent -->'
if h.count(LEAD_END)!=1 or h.count('</head>')!=1: print('STOP: pattern'); sys.exit(1)
fig=('<!-- g1-art --><figure class="g1hero"><img src="/assets/img/hero-800.webp" srcset="/assets/img/hero-800.webp 800w, /assets/img/hero-1600.webp 1600w" '
     'sizes="(max-width:1000px) 100vw, 1000px" width="1600" height="900" fetchpriority="high" decoding="async" '
     'alt="택배 상자, 막대그래프가 뜬 휴대폰, 계산기, 영수증과 동전"></figure>')
h=h.replace(LEAD_END,LEAD_END.replace('<!-- h2-recent -->',fig+'<!-- h2-recent -->'),1)
for k in ('fee','tax','ad','ops','pay'):
    a=f'<h2 id="{k}">'
    if h.count(a)!=1: print('STOP: h2',k); sys.exit(1)
    h=h.replace(a,a+f'<img class="g1ic" src="/assets/img/ic-{k}.webp" width="48" height="48" alt="" decoding="async">',1)
css=('<style id="g1-css">.g1hero{margin:14px 0 18px;border-radius:16px;overflow:hidden;background:#0f172a;box-shadow:0 10px 28px rgba(15,23,42,.18)}'
     '.g1hero img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;object-position:68% 55%;max-height:300px}'
     '@media(max-width:600px){.g1hero img{max-height:196px;aspect-ratio:auto;height:196px}}'
     'h2:has(.g1ic){display:flex;align-items:center;gap:10px}.g1ic{width:48px;height:48px;flex:none}</style>')
h=h.replace('</head>',css+'</head>',1)
open(p,'w',encoding='utf-8').write(h); print('ok g1')
