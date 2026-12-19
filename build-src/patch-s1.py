#!/usr/bin/env python3
"""s1-share: 계산기 '결과 링크 복사' — 입력값을 링크(?v=)에 담아 공유, 링크로 열면 같은 값으로 계산.
사용: python3 patch-s1.py <저장소 루트>  (두 번 돌려도 같음)"""
import sys,os
p=os.path.join(sys.argv[1],'app','index.html'); h=open(p,encoding='utf-8').read()
if '/* s1-share */' in h: print('already'); sys.exit(0)
A="function seg(id,key){"
B="show(DESC[h]?h:'margin',true);\nrun();"
C="  b.parentNode.insertBefore(m,b)}"
for x in (A,B,C):
    if h.count(x)!=1: print('STOP: pattern count',x[:30],h.count(x)); sys.exit(1)
h=h.replace(A,"const SEGS={};/* s1-share */function seg(id,key){SEGS[key]=id;",1)
h=h.replace(B,"show(DESC[h]?h:'margin',true);\ntry{s1apply()}catch(e){}\nrun();",1)
JS=r"""  b.parentNode.insertBefore(m,b);
  const k=document.createElement('button');k.className='copy';k.type='button';k.textContent='결과 링크 복사';
  k.addEventListener('click',async()=>{const u=s1link();try{await navigator.clipboard.writeText(u);k.textContent='링크를 복사했습니다'}catch(e){k.textContent=u}setTimeout(()=>k.textContent='결과 링크 복사',3000)});
  b.parentNode.insertBefore(k,b)}
function s1enc(o){return btoa(unescape(encodeURIComponent(JSON.stringify(o)))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
function s1dec(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';return JSON.parse(decodeURIComponent(escape(atob(s))))}
function s1link(){const sec=$(cur),i={};for(const el of sec.querySelectorAll('input[id],select[id]'))i[el.id]=el.value;
  const s={};for(const key in SEGS)if(sec.contains($(SEGS[key])))s[key]=st[key];
  const v=s1enc({t:cur,i:i,s:s});let base='https://delocalc.com/app/index.html?t='+cur+'&';
  try{if(window.parent!==window&&/^\/calc\/[a-z0-9-]+\/$/.test(parent.location.pathname))base='https://delocalc.com'+parent.location.pathname+'?'}catch(e){}
  return base+'v='+v}
function s1apply(){let q=location.search;try{if(window.parent!==window&&!/[?&]v=/.test(q))q=parent.location.search}catch(e){}
  const m=q.match(/[?&]v=([A-Za-z0-9_-]{1,3000})/);if(!m)return;const o=s1dec(m[1]);if(!o||typeof o!=='object')return;
  if(typeof o.t==='string'&&DESC[o.t]&&o.t!==cur)show(o.t,true);
  const sec=$(cur);if(o.i&&typeof o.i==='object')for(const id in o.i){const el=$(id);if(el&&sec.contains(el)&&/^(INPUT|SELECT)$/.test(el.tagName)&&typeof o.i[id]==='string'&&o.i[id].length<40)el.value=o.i[id]}
  if(o.s&&typeof o.s==='object')for(const key in o.s)if(SEGS[key]&&typeof o.s[key]==='string'&&[...$(SEGS[key]).children].some(x=>x.dataset.v===o.s[key]))setSeg(SEGS[key],key,o.s[key])}"""
h=h.replace(C,JS,1)
open(p,'w',encoding='utf-8').write(h); print('ok s1')
