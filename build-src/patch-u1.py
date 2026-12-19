#!/usr/bin/env python3
"""patch-u1: 마진 계산기 '내 기본값'(선택, 기본 꺼짐) — 행 235 ③.
사용: python3 build-src/patch-u1.py <저장소 루트> [시행일 YYYY-MM-DD, 기본 2026-12-26]
- app/index.html: 마진 계산기 과세 유형 아래 스위치. 켜면 배송비·수수료율·과세 유형만 localStorage('delocalc_mydef_v1')에 저장,
  끄면 즉시 삭제. ?v=(s1 결과 링크)로 열면 링크 값 우선. 시행일 0시(KST) 전에는 스위치가 보이지 않음(개인정보처리방침 '시행 7일 전 공지' 약속).
- privacy/index.html: 1항에 '내 기본값(선택)' 항목(시행일부터) + 10항에 변경 공지.
- 모든 .html의 '입력값은 저장하지 않습니다' 뒤에 '(직접 켠 ‘내 기본값’ 제외)'.
두 번 돌려도 같음(표시 u1-mydef). 계산식 변화 0."""
import re, sys, os, glob
root = sys.argv[1] if len(sys.argv) > 1 else '.'
day = sys.argv[2] if len(sys.argv) > 2 else '2026-12-26'
assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', day)
y, m, d = map(int, day.split('-'))
ch = []
# 1) app
ap = os.path.join(root, 'app', 'index.html'); s = open(ap, encoding='utf-8').read()
if 'u1-mydef' not in s:
    anchor = '<label for="m_t">'
    assert s.count(anchor) == 1, 'm_t anchor'
    HTML = ('<!-- u1-mydef --><div class="u1" id="u1" hidden><button type="button" id="u1_on" role="switch" aria-checked="false" aria-describedby="u1_p">'
            '<span class="u1k" aria-hidden="true"></span><span>내 배송비·수수료율 기억</span></button>'
            '<p class="u1p" id="u1_p"></p></div>')
    s = s.replace(anchor, HTML + anchor, 1)
    CSS = ('<style>/* u1-mydef */.u1{margin:16px 0 4px;padding:12px 14px;border-radius:14px;border:1px solid rgba(212,175,55,.45);background:rgba(212,175,55,.08)}.u1[hidden]{display:none}'
           '.u1 button{display:flex;align-items:center;gap:12px;width:100%;min-height:48px;padding:0;border:0;background:none;color:inherit;font:700 17px "Noto Sans KR",sans-serif;text-align:left;word-break:keep-all;cursor:pointer}'
           '.u1k{flex:none;position:relative;width:52px;height:30px;border-radius:15px;background:#94a3b8;transition:background .15s}'
           '.u1k::after{content:"";position:absolute;left:3px;top:3px;width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 2px 4px rgba(0,0,0,.35);transition:transform .15s}'
           '.u1 button[aria-checked=true] .u1k{background:#d4af37}.u1 button[aria-checked=true] .u1k::after{transform:translateX(22px)}'
           '.u1 button:focus-visible{outline:3px solid #d4af37;outline-offset:3px;border-radius:8px}'
           '.u1p{margin:6px 0 0;font-size:16px;line-height:1.5;word-break:keep-all;color:var(--mut,#64748b)}'
           '@media(prefers-reduced-motion:reduce){.u1k,.u1k::after{transition:none}}</style>')
    s = s.replace('</head>', CSS + '</head>', 1)
    JS = ('\n/* u1-mydef */(function(){try{var START=Date.UTC(%d,%d,%d,-9);var box=document.getElementById("u1"),b=document.getElementById("u1_on"),p=document.getElementById("u1_p");if(!box||Date.now()<START)return;box.hidden=false;'
          'var K="delocalc_mydef_v1";function get(){try{return JSON.parse(localStorage.getItem(K)||"null")}catch(e){return null}}'
          'function put(o){try{if(o)localStorage.setItem(K,JSON.stringify(o));else localStorage.removeItem(K);return true}catch(e){return false}}'
          'function cur(){return{s:$("m_s").value,f:$("m_f").value,tax:st.tax}}'
          'function ui(on){b.setAttribute("aria-checked",on?"true":"false");p.textContent=on?("켜짐 — 배송비 "+$("m_s").value+"원 · 수수료율 "+$("m_f").value+"%%를 이 기기에 기억합니다. 끄면 바로 지웁니다."):"꺼짐 — 아무것도 저장하지 않습니다. 켜면 배송비·수수료율·과세 유형만 이 기기 브라우저에 저장합니다(서버로 보내지 않음)."}'
          'var hasV=false;try{hasV=/[?&]v=/.test(location.search)||(window.parent!==window&&/[?&]v=/.test(parent.location.search))}catch(e){}'
          'var o=get();if(o&&typeof o==="object"){if(!hasV){if(typeof o.s==="string"&&/^[0-9,]{1,12}$/.test(o.s))$("m_s").value=o.s;if(typeof o.f==="string"&&/^[0-9.]{1,6}$/.test(o.f))$("m_f").value=o.f;if(o.tax==="gen"||o.tax==="none")setSeg("m_tax","tax",o.tax);run()}ui(true)}else ui(false);'
          'b.addEventListener("click",function(){var on=b.getAttribute("aria-checked")!=="true";if(on){if(!put(cur())){ui(false);p.textContent="이 브라우저에서는 저장할 수 없어요(사생활 보호 모드 등). 계산은 그대로 됩니다.";return}}else put(null);ui(on)});'
          'function save(){if(b.getAttribute("aria-checked")==="true"){put(cur());ui(true)}}'
          '$("m_s").addEventListener("input",save);$("m_f").addEventListener("input",save);$("m_tax").addEventListener("click",save)'
          '}catch(e){}})();\n') % (y, m - 1, d)
    k = s.find('</script>', s.find('const st=')); i = s.rfind('}', 0, k); assert s[i:k].strip() == '}', 'block end'
    s = s[:i] + JS + s[i:]
    open(ap, 'w', encoding='utf-8').write(s); ch.append('app')
# 2) privacy
pp = os.path.join(root, 'privacy', 'index.html'); s = open(pp, encoding='utf-8').read()
if 'u1-mydef' not in s:
    a1 = '<li><b>접속 기록</b>'; assert s.count(a1) == 1, 'privacy li'
    s = s.replace(a1, ('<!-- u1-mydef --><li><b>내 기본값(선택, %s부터)</b>: 마진 계산기에서 이용자가 직접 스위치를 켠 경우에만 배송비·수수료율·과세 유형 3가지를 이용자 기기의 브라우저 저장소(localStorage)에 기억합니다. 서버로 보내지 않으며 기본은 꺼져 있습니다. 스위치를 끄면 바로 지워지고, 브라우저 사이트 데이터 삭제로도 지울 수 있습니다.</li>\n' % day) + a1, 1)
    a2 = '<p>이 방침이 바뀌면 시행 7일 전부터 이 페이지에 바뀐 내용과 시행일을 공지합니다.</p>'; assert s.count(a2) == 1, 'privacy 10'
    s = s.replace(a2, a2 + ('<p><b>변경 공지</b>: %s 시행 — 1항에 \'내 기본값(선택)\' 항목을 추가합니다(이용자가 켤 때만 이 기기에 저장). 시행일 전에는 이 기능이 보이지 않습니다.</p>' % day), 1)
    open(pp, 'w', encoding='utf-8').write(s); ch.append('privacy')
# 3) 문구
n = 0
for f in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
    if '/build-src/' in f or '/quiz/' in f or '/apps/' in f: continue
    t = open(f, encoding='utf-8').read()
    t2 = re.sub(r'입력값은 저장하지 않습니다(?!\(직접 켠)', '입력값은 저장하지 않습니다(직접 켠 ‘내 기본값’ 제외)', t)
    if t2 != t: open(f, 'w', encoding='utf-8').write(t2); n += 1
print('u1', ','.join(ch) or 'already', 'text', n)
