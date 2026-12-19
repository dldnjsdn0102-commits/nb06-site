#!/usr/bin/env python3
"""patch-p1: /calc/*/index.html 부모 페이지에 결과 바(폰). 표시 /* p1-dock */. 두 번 돌려도 같음.
사용: python3 build-src/patch-p1.py <사이트 루트>"""
import sys, pathlib
MARK='/* p1-dock */'
JS=MARK+r"""(function(){var f=document.querySelector('iframe.calc');if(!f)return;
var st=document.createElement('style');st.textContent='#p1dock{position:fixed;left:0;right:0;bottom:0;z-index:50;display:none;align-items:center;justify-content:space-between;gap:12px;min-height:60px;padding:10px 18px calc(10px + env(safe-area-inset-bottom));background:linear-gradient(180deg,rgba(30,41,59,.97),rgba(15,23,42,.98));color:#cbd5e1;border:0;border-top:1px solid rgba(212,175,55,.5);width:100%;font:inherit;text-align:left;cursor:pointer;box-shadow:0 -6px 18px rgba(15,23,42,.25)}#p1dock.on{display:flex}#p1dock span{font-size:16px;line-height:1.3}#p1dock b{font:700 26px/1.1 "Inter Tight",system-ui,sans-serif;color:#f5d061;white-space:nowrap}#p1dock b.neg{color:#fca5a5}#p1dock:focus-visible{outline:3px solid #f5d061;outline-offset:-3px}@media(min-width:900px){#p1dock{display:none!important}}';
document.head.appendChild(st);
var bar=document.createElement('button');bar.type='button';bar.id='p1dock';bar.setAttribute('aria-label','결과로 이동');bar.innerHTML='<span></span><b></b>';document.body.appendChild(bar);
var sp=bar.querySelector('span'),bv=bar.querySelector('b'),pad=false;
function out(){try{var d=f.contentDocument;return d&&(d.querySelector('.calc.on .out')||d.querySelector('.out'))}catch(e){return null}}
function upd(){var o=out();if(!o){bar.classList.remove('on');return}
var big=o.querySelector('.big'),cap=o.querySelector('.cap');if(!big||!big.textContent.trim()){bar.classList.remove('on');return}
sp.textContent=cap?cap.textContent.trim():'결과';bv.textContent=big.textContent.trim();bv.classList.toggle('neg',big.classList.contains('neg'));
var fr=f.getBoundingClientRect(),r=big.getBoundingClientRect(),top=fr.top+r.top,bot=fr.top+r.bottom,vh=window.innerHeight;
var hide=(bot>0&&top<vh-70)||fr.bottom<vh*0.5;
bar.classList.toggle('on',!hide);if(!pad){document.body.style.paddingBottom='72px';pad=true}}
bar.addEventListener('click',function(){var o=out();if(!o)return;var r=f.getBoundingClientRect().top+o.getBoundingClientRect().top+window.scrollY-12;window.scrollTo({top:r,behavior:'smooth'})});
function hook(){try{var d=f.contentDocument;['input','change','click'].forEach(function(t){d.addEventListener(t,function(){setTimeout(upd,30)},true)})}catch(e){}upd()}
f.addEventListener('load',hook);if(f.contentDocument&&f.contentDocument.readyState==='complete')hook();
window.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);setTimeout(upd,600);})();"""
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
n=a=0
for p in sorted(root.glob('calc/*/index.html')):
    s=p.read_text(encoding='utf-8')
    if 'iframe class="calc"' not in s: continue
    if MARK in s: a+=1; continue
    i=s.rfind('</body>')
    if i<0: continue
    s=s[:i]+'<script>'+JS+'</script>'+s[i:]
    p.write_text(s,encoding='utf-8'); n+=1
print(f'patched {n}, already {a}')
