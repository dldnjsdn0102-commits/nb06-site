#!/usr/bin/env python3
"""patch-h2: '최근 쓴 계산기' 3개를 이 기기(localStorage)에만 기억 — 홈 lead 아래·계산기 페이지 안내문 아래에 칩으로 표시.
저장하는 것은 계산기 주소·이름뿐(입력값 저장 안 함). 저장소가 막힌 환경(try/catch)에서는 칸이 그냥 안 보임.
개인정보처리방침에 한 줄 추가. 사용: patch-h2.py <site 폴더>"""
import sys, glob, os
root = sys.argv[1]
MARK = '<!-- h2-recent -->'
CSS = ('<style>/* h2-recent */.recent{margin:14px 0 6px;padding:14px 16px;border-radius:16px;background:linear-gradient(180deg,#1e293b,#0f172a);'
       'border:1px solid rgba(212,175,55,.45);box-shadow:0 10px 24px -14px rgba(15,23,42,.6);color:#fff}'
       '.recent[hidden]{display:none}.recent .rh{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}'
       '.recent .rh b{font-size:17px;color:#f5d77a}.recent .rh button{min-height:44px;padding:0 12px;border:0;background:none;color:#cbd5e1;font-size:16px;text-decoration:underline;cursor:pointer}'
       '.recent ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}'
       '.recent a{display:inline-flex;align-items:center;min-height:48px;padding:0 16px;border-radius:12px;background:#fff;color:#0f172a;font-weight:700;font-size:17px;text-decoration:none;'
       'box-shadow:inset 0 -3px 0 #d4af37,0 4px 10px -6px rgba(0,0,0,.5)}.recent a:active{transform:translateY(1px)}'
       '.recent p{margin:10px 0 0;font-size:16px;color:#cbd5e1;line-height:1.45}</style>')
BLOCK = (MARK + '<section class="recent" id="recent" hidden aria-label="최근 쓴 계산기"><div class="rh"><b>최근 쓴 계산기</b>'
         '<button type="button" id="recent_clear">지우기</button></div><ul id="recent_list"></ul>'
         '<p>이 기기에만 기억합니다. 입력값은 저장하지 않습니다.</p></section>')
JS = r"""<script>/* h2-recent */(function(){var K='delocalc_recent',cur=null;
var m=location.pathname.match(/^\/calc\/([a-z0-9-]+)\/?/);if(m){var h=document.querySelector('main h1');cur={s:m[1],t:(h?h.textContent:m[1]).replace(/ 계산기$/,'').trim()}}
var L=[];try{L=JSON.parse(localStorage.getItem(K)||'[]');if(!Array.isArray(L))L=[]}catch(e){L=[]}
L=L.filter(function(x){return x&&/^[a-z0-9-]+$/.test(x.s)&&typeof x.t==='string'});
if(cur){L=[cur].concat(L.filter(function(x){return x.s!==cur.s})).slice(0,4);try{localStorage.setItem(K,JSON.stringify(L))}catch(e){}}
var box=document.getElementById('recent'),ul=document.getElementById('recent_list');if(!box||!ul)return;
var show=L.filter(function(x){return !cur||x.s!==cur.s}).slice(0,3);if(!show.length)return;
show.forEach(function(x){var li=document.createElement('li'),a=document.createElement('a');a.href='/calc/'+x.s+'/';a.textContent=x.t;li.appendChild(a);ul.appendChild(li)});
box.hidden=false;document.getElementById('recent_clear').addEventListener('click',function(){try{localStorage.removeItem(K)}catch(e){}box.hidden=true});})();</script>"""
PRIV_OLD = '<li><b>계산기 입력값</b>: 이용자 기기(브라우저) 안에서만 계산되며 서버로 전송·저장되지 않습니다. 회원가입·로그인·입력 폼이 없습니다.</li>'
PRIV_NEW = PRIV_OLD + '<li><b>최근 쓴 계산기 목록</b>: 최근 연 계산기 이름·주소 최대 4개를 이용자 기기의 브라우저 저장소(localStorage)에만 기억합니다. 서버로 보내지 않으며, 입력값은 포함하지 않습니다. 홈·계산기 화면의 \'지우기\' 또는 브라우저 사이트 데이터 삭제로 지울 수 있습니다.</li>'

def put(p, anchor, after=True):
    h = open(p, encoding='utf-8').read()
    if MARK in h: return 0
    i = h.find(anchor)
    if i < 0: print('NO ANCHOR', p); return 0
    j = i + len(anchor) if after else i
    h = h[:j] + BLOCK + h[j:]
    h = h.replace('</head>', CSS + '</head>', 1).replace('</body>', JS + '</body>', 1)
    open(p, 'w', encoding='utf-8').write(h); return 1

n = 0
for p in sorted(glob.glob(os.path.join(root, 'calc', '*', 'index.html'))):
    h = open(p, encoding='utf-8').read()
    i = h.find('<div class="note">')
    k = h.find('</div>', i) + 6 if i >= 0 else -1
    if k > 5: n += put(p, h[i:k])
    else: print('NO NOTE', p)
# 홈: 첫 lead 문단 뒤
hp = os.path.join(root, 'index.html'); h = open(hp, encoding='utf-8').read()
i = h.find('<p class="lead">'); k = h.find('</p>', i) + 4
n += put(hp, h[i:k])
pp = os.path.join(root, 'privacy', 'index.html'); h = open(pp, encoding='utf-8').read()
if PRIV_OLD in h and '최근 쓴 계산기 목록' not in h:
    open(pp, 'w', encoding='utf-8').write(h.replace(PRIV_OLD, PRIV_NEW, 1)); n += 1
else: print('privacy skip')
print('patched', n)
