#!/usr/bin/env python3
"""python3 patch-ap.py <sitemap.xml> : /apps/ 줄이 없으면 넣음(묶음 반영 뒤 한 번 더, 두 번 돌려도 같음)"""
import sys
p=sys.argv[1];t=open(p,encoding='utf-8').read()
if '<loc>https://delocalc.com/apps/</loc>' not in t:
    t=t.replace('</urlset>','<url><loc>https://delocalc.com/apps/</loc><lastmod>2026-12-14</lastmod></url>\n</urlset>');open(p,'w',encoding='utf-8').write(t);print('added')
else: print('already')
