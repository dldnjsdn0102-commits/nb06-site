#!/usr/bin/env python3
"""patch-r1: 폰(480px 이하)에서 나란히 놓인 두 입력칸 중 설명이 2줄을 넘는 짝은 한 칸씩 세로로.
4대보험 고용보험 두 칸 설명 줄이고 자세한 기준은 '기준과 출처'로. 멱등(/* r1-stack */). 사용: patch-r1.py <app/index.html>"""
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
if '/* r1-stack */' in s:
    print('r1: already'); sys.exit(0)
old_e='<span class="hint">현재 0.9% — 2027년 1.0%로 인상 추진 중(법령 개정 전)</span>'
new_e='<span class="hint">현재 0.9% (2027년 인상은 법령 개정 전)</span>'
old_x='<span class="hint">산재보험(업종별) + 고용안정·직업능력개발(규모별 0.25~0.85%) — 근로복지공단 고지 요율</span>'
new_x='<span class="hint">산재+고용안정 요율, 공단 고지서 값</span>'
old_src='실업급여 1.8%(노사 절반) · 출처 <a href="https://www.mohw.go.kr/menu.es?mid=a10714060000"'
new_src='실업급여 1.8%(노사 절반, 근로자 0.9% — 2027년 1.0%로 인상 추진 중, 법령 개정 전) · 사업주만 내는 추가 요율 = 산재보험(업종별) + 고용안정·직업능력개발(규모별 0.25~0.85%), 근로복지공단 고지 요율 · 출처 <a href="https://www.mohw.go.kr/menu.es?mid=a10714060000"'
for a,b in ((old_e,new_e),(old_x,new_x),(old_src,new_src)):
    n=s.count(a)
    if n!=1: print('r1: anchor count',n,a[:40]); sys.exit(1)
    s=s.replace(a,b)
css='\n/* r1-stack */\n@media(max-width:480px){.inp>.f.h.r1w,#ins .inp>.f.h{grid-column:1/-1}}\n</style>'
assert s.count('</style>')>=1
i=s.find('</style>'); s=s[:i]+css[:-len('</style>')]+s[i:]
js=r'''<script>/* r1-stack js */(function(){if(!window.ResizeObserver)return;
function fix(box){var fs=[].slice.call(box.children);fs.forEach(function(f){f.classList.remove('r1w')});if(window.innerWidth>480)return;
var run=[];function flush(){for(var i=0;i+1<run.length;i+=2){var a=run[i],b=run[i+1];if(lines(a)>2||lines(b)>2){a.classList.add('r1w');b.classList.add('r1w')}}if(run.length%2&&lines(run[run.length-1])>2)run[run.length-1].classList.add('r1w');run=[]}
fs.forEach(function(f){if(f.classList&&f.classList.contains('f')&&f.classList.contains('h'))run.push(f);else flush()});flush()}
function lines(f){var h=f.querySelector('.hint');if(!h)return 0;var lh=parseFloat(getComputedStyle(h).lineHeight)||21;return Math.round(h.getBoundingClientRect().height/lh)}
var last=new WeakMap();var ro=new ResizeObserver(function(es){es.forEach(function(e){var w=Math.round(e.contentRect.width);if(!w||last.get(e.target)===w)return;last.set(e.target,w);fix(e.target)})});
document.querySelectorAll('.inp').forEach(function(b){ro.observe(b)});
function all(){document.querySelectorAll('.inp').forEach(function(b){if(b.getBoundingClientRect().width)fix(b)})}
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(all);window.addEventListener('load',all)})();</script>
</body>'''
j=s.rfind('</body>'); s=s[:j]+js+s[j+len('</body>'):]
open(p,'w',encoding='utf-8').write(s); print('r1: patched',p)
