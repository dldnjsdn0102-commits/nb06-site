#!/usr/bin/env python3
"""python3 make-apps.py <site> : apps/index.html + apps/img/*.webp(이미 있어야 함) + sitemap /apps/ (patch-ap)"""
import sys,os,re
S=sys.argv[1]
about=open(os.path.join(S,'about/index.html'),encoding='utf-8').read()
header=re.search(r'<header>.*?</header>',about,re.S).group(0)
footer=re.search(r'<footer>.*?</footer>',about,re.S).group(0)
MAIL='help@deloshop.co.kr'
css='''<style>/* ap1-apps */
.ap{padding-bottom:8px}.ap h1{font-size:30px;line-height:1.3;margin:28px 0 6px}.ap .en{display:block;font:700 18px/1.4 "Inter Tight",sans-serif;color:#b7791f;letter-spacing:.02em;margin-top:4px}
.ap .lead{font-size:17px;color:var(--sub);margin:10px 0 22px}
.gm{position:relative;color:#fff;margin:0 0 22px;border-radius:22px;overflow:hidden;background:linear-gradient(180deg,#2c1a2a,#1a0f1e);border:1px solid rgba(245,215,122,.35);box-shadow:0 1px 0 rgba(255,255,255,.08) inset,0 18px 40px -16px rgba(0,0,0,.8),0 3px 8px rgba(0,0,0,.4)}
.gm .cv{display:block;width:100%;aspect-ratio:16/9;height:auto;object-fit:cover;background:#120a14}
.gm .bd{padding:18px 18px 20px}.gm .hd{display:flex;align-items:center;gap:14px;margin-bottom:10px}
.gm .ic{flex:none;width:72px;height:72px;border-radius:18px;object-fit:cover;box-shadow:0 6px 16px -6px rgba(0,0,0,.8),0 0 0 2px rgba(255,255,255,.12)}
.gm .ic.tx{display:grid;place-items:center;background:linear-gradient(160deg,#ffb36b,#e2553a);color:#2a0f0a;font:800 22px/1.1 "Noto Sans KR",sans-serif;text-align:center}
.gm .ic.dish{object-fit:contain;background:radial-gradient(circle at 50% 40%,#3a2638,#1a0f1e);padding:6px}
.gm h2{font-size:23px;line-height:1.3;margin:0;color:#fff}.gm h2 small{display:block;font:600 16px/1.4 "Inter Tight",sans-serif;color:#d8cbe0;margin-top:2px}
.gm .st{display:inline-flex;align-items:center;min-height:30px;padding:0 12px;border-radius:999px;font-size:16px;font-weight:700;margin:4px 0 10px}
.st.on{background:rgba(110,231,160,.16);color:#8ff0b6;border:1px solid rgba(110,231,160,.4)}.st.soon{background:rgba(245,215,122,.14);color:#f5d77a;border:1px solid rgba(245,215,122,.4)}
.gm p{margin:0 0 12px;font-size:17px}.gm p.e{color:#d8cbe0;font-size:16px}
.bt{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 6px}
.bt a{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 18px;border-radius:14px;font-weight:800;font-size:17px;text-decoration:none;color:#2a0f1c;background:linear-gradient(180deg,#ffd27a,#f0a840);box-shadow:inset 0 -4px 0 rgba(0,0,0,.18),0 8px 18px -8px rgba(240,168,64,.7)}
.bt a:active{transform:translateY(2px);box-shadow:inset 0 -2px 0 rgba(0,0,0,.18)}
.lk{display:flex;flex-wrap:wrap;gap:0 18px}.lk a{display:inline-flex;align-items:center;min-height:44px;font-size:16px;color:#f0e2f6}
.ap .op{margin:26px 0 8px;padding:16px 18px;border-radius:16px;background:var(--card2);border:1px solid var(--line);font-size:16px;color:var(--sub)}.ap .op a{display:inline-flex;min-height:44px;align-items:center}
</style>'''
def links(pp,extra=''):
    return f'<div class="lk"><a href="{pp}">개인정보처리방침 · Privacy</a><a href="mailto:{MAIL}">문의 · Contact</a>{extra}</div>'
body=f'''<main class="wrap ap"><!-- ap1-apps -->
<h1>DELO 앱·게임<span class="en">DELO Apps &amp; Games</span></h1>
<p class="lead">DELO(대표 이원우)가 만드는 모바일·웹 게임입니다. 회원가입 없이 바로 즐길 수 있어요.<br><span lang="en">Casual mobile and web games made by DELO, Korea. No sign-up needed.</span></p>

<section class="gm" id="pizza"><div class="bd">
<div class="hd"><div class="ic tx" aria-hidden="true">피자<br>가게</div><h2>피자가게 키우기<small>Pizza Shop Tycoon</small></h2></div>
<span class="st on">출시 · Available</span>
<p>농장 재료로 피자를 굽고, 직원을 고용하고, 가게를 5호점까지 키우는 경영 게임.</p>
<p class="e" lang="en">Bake pizzas from farm ingredients, hire staff and grow your shop to five branches.</p>
<div class="bt"><a href="https://play.google.com/store/apps/details?id=com.yogwajang.pizza" rel="noopener">Google Play</a><a href="https://apps.apple.com/kr/app/id6843327802" rel="noopener">App Store</a></div>
{links('https://claude.ai/artifact/RzKpxGM27AVKEfooRyYg9X')}
</div></section>

<section class="gm" id="pocha"><img class="cv" src="/apps/img/pocha-cover.webp" width="960" height="536" alt="밤 포장마차에서 떡볶이를 만드는 사장님 그림" loading="lazy"><div class="bd">
<div class="hd"><img class="ic" src="/apps/img/pocha-icon.webp" width="72" height="72" alt="" loading="lazy"><h2>요과장 포차<small>Pocha Rush</small></h2></div>
<span class="st soon">곧 만나요 · Coming soon</span>
<p>손님 주문을 받아 떡볶이·어묵·튀김을 제때 꺼내 서빙하는 포장마차 요리 게임.</p>
<p class="e" lang="en">A Korean street-food cooking game: take orders, time the grill, serve before guests leave.</p>
{links('/apps/pocha/privacy/')}
</div></section>

<section class="gm" id="banchan"><div class="bd">
<div class="hd"><img class="ic dish" src="/apps/img/banchan-bibimbap.webp" width="72" height="72" alt="" loading="lazy"><h2>반찬 정렬<small>Banchan Sort</small></h2></div>
<span class="st soon">웹 게임 · Web game</span>
<p>병 속 반찬 재료를 같은 것끼리 모아 한 상을 차리는 정렬 퍼즐. Playgama에서 공개 준비 중입니다.</p>
<p class="e" lang="en">A relaxing sorting puzzle: sort Korean side dishes into jars and set the table. Rolling out on Playgama.</p>
<!-- ap1-pg -->
<div class="lk"><a href="mailto:{MAIL}">문의 · Contact</a></div>
</div></section>

<div class="op">운영 DELO(대표 이원우) · 문의 <a href="mailto:{MAIL}">{MAIL}</a><br><span lang="en">Operated by DELO, Republic of Korea.</span></div>
</main>'''
title='DELO 앱·게임 | DELO Apps & Games'
desc='DELO가 만든 게임 — 피자가게 키우기, 요과장 포차, 반찬 정렬. 스토어 링크·개인정보처리방침·문의.'
html=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#170d1c">
<link rel="canonical" href="https://delocalc.com/apps/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="DELO"><meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://delocalc.com/apps/"><meta property="og:image" content="https://delocalc.com/apps/img/pocha-cover.webp">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700;800&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
{css}
</head><body>
{header}
{body}
{footer}<script src="/v.js" defer></script></body></html>
'''
os.makedirs(os.path.join(S,'apps'),exist_ok=True)
open(os.path.join(S,'apps/index.html'),'w',encoding='utf-8').write(html)
# sitemap
sm=os.path.join(S,'sitemap.xml'); t=open(sm,encoding='utf-8').read()
if '<loc>https://delocalc.com/apps/</loc>' not in t:
    t=t.replace('</urlset>','<url><loc>https://delocalc.com/apps/</loc><lastmod>2026-12-14</lastmod></url>\n</urlset>')
    open(sm,'w',encoding='utf-8').write(t); print('sitemap +apps')
print('ok')
