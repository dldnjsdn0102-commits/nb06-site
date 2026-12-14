#!/usr/bin/env python3
"""patch-h1: 계산기 페이지 iframe 높이를 내용에 맞게 자동 조절(폰 이중 스크롤 제거). 사용: patch-h1.py <site 폴더>"""
import sys,glob,os
MARK='/* h1-autoheight */'
JS='<script>'+MARK+r"""(function(){var f=document.querySelector('iframe.calc');if(!f)return;
function fit(){try{var d=f.contentDocument;if(!d||!d.body)return;var b=d.querySelector('.band')||d.body;
var h=Math.ceil(b.getBoundingClientRect().bottom+(d.defaultView.scrollY||0))+8;if(h>300&&Math.abs(h-f.offsetHeight)>2){f.style.height=h+'px';f.setAttribute('scrolling','no');}}catch(e){}}
function hook(){fit();try{var w=f.contentWindow,d=f.contentDocument;if(w.ResizeObserver){var ro=new w.ResizeObserver(fit);ro.observe(d.querySelector('.band')||d.body);}
var k=d.querySelector('.dock');if(k)k.style.display='none';d.body.style.paddingBottom='0';fit();}catch(e){}}
f.addEventListener('load',hook);if(f.contentDocument&&f.contentDocument.readyState==='complete')hook();window.addEventListener('resize',fit);})();</script>"""
n=0
for p in glob.glob(os.path.join(sys.argv[1],'calc','*','index.html')):
    h=open(p,encoding='utf-8').read()
    if MARK in h or '</body>' not in h: continue
    h=h.replace('</body>',JS+'</body>',1); open(p,'w',encoding='utf-8').write(h); n+=1
print('patched',n)
