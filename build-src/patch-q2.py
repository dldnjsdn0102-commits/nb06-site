#!/usr/bin/env python3
"""patch-q2: 홈 맨 위 '바로 가기' 칩 4개 + 계산기 이름 검색칸 (행 235 ②).
사용: python3 build-src/patch-q2.py <저장소 루트>   — 두 번 돌려도 같음(표시 <!-- q2-quick -->).
넣는 곳: 홈 index.html의 <p class="lead">…</p> 바로 뒤(g1 그림·h2 최근 쓴 계산기보다 위).
계산식·다른 쪽 변화 0. 저장하는 값 0(검색어도 저장 안 함)."""
import re, sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'index.html')
s = open(p, encoding='utf-8').read()
if '<!-- q2-quick -->' in s:
    print('already q2'); sys.exit(0)
CSS = ('<style>/* q2-quick */'
 '.q2{margin:14px 0 8px;padding:14px 16px 16px;border-radius:16px;background:linear-gradient(180deg,#1e293b,#0f172a);border:1px solid rgba(212,175,55,.45);box-shadow:0 10px 24px -14px rgba(15,23,42,.6);color:#fff}'
 '.q2 label{display:block;font-size:17px;font-weight:700;color:#f5d77a;margin:0 0 8px}'
 '.q2 .sb{position:relative}'
 '.q2 input{box-sizing:border-box;width:100%;min-height:52px;padding:0 48px 0 16px;border-radius:12px;border:2px solid #d4af37;background:#fff;color:#0f172a;font-size:18px;font-weight:500;outline:none;-webkit-appearance:none;appearance:none}'
 '.q2 input:focus{box-shadow:0 0 0 3px rgba(245,215,122,.55)}'
 '.q2 input::placeholder{color:#64748b}'
 '.q2 .x{position:absolute;right:4px;top:4px;width:44px;height:44px;border:0;border-radius:10px;background:none;color:#475569;font-size:24px;line-height:1;cursor:pointer}'
 '.q2 .x[hidden]{display:none}'
 '.q2 .qt{margin:14px 0 8px;font-size:16px;color:#cbd5e1}'
 '.q2 ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:8px}'
 '.q2 ul a{display:flex;align-items:center;justify-content:center;text-align:center;min-height:52px;padding:6px 10px;border-radius:12px;background:#fff;color:#0f172a;font-weight:800;font-size:17px;line-height:1.25;text-decoration:none;box-shadow:inset 0 -3px 0 #d4af37,0 4px 10px -6px rgba(0,0,0,.5)}'
 '.q2 ul a:active{transform:translateY(1px)}'
 '@media(min-width:720px){.q2 ul{grid-template-columns:repeat(4,1fr)}}'
 '.q2 .nr{margin:12px 0 0;font-size:17px;line-height:1.5;color:#fde68a}.q2 .nr[hidden]{display:none}'
 '.q2 .cnt{margin:10px 0 0;font-size:16px;color:#cbd5e1}.q2 .cnt[hidden]{display:none}'
 '.q2 input::-webkit-search-cancel-button,.q2 input::-webkit-search-decoration{-webkit-appearance:none;display:none}main.q2on .g1hero{display:none}'
 '.q2 ul[hidden],.q2 .qt[hidden]{display:none}.q2hide{display:none!important}'
 '</style>')
HTML = ('<!-- q2-quick --><section class="q2" aria-label="계산기 찾기">'
 '<label for="q2_in">계산기 찾기</label>'
 '<div class="sb"><input id="q2_in" type="search" inputmode="search" enterkeyhint="search" autocomplete="off" placeholder="예: 쿠팡, 부가세, 주휴수당">'
 '<button type="button" class="x" id="q2_x" hidden aria-label="검색어 지우기">×</button></div>'
 '<p class="cnt" id="q2_cnt" hidden aria-live="polite"></p>'
 '<p class="nr" id="q2_nr" hidden>찾는 계산기가 아직 없어요. 다른 말로 찾거나 지우기(×)를 눌러 전체 목록을 보세요.</p>'
 '<p class="qt" id="q2_qt">바로 가기</p><ul id="q2_ul">'
 '<li><a href="/calc/margin/">마진 계산</a></li>'
 '<li><a href="/calc/market-fee/">오픈마켓 수수료</a></li>'
 '<li><a href="/calc/vat/">부가세</a></li>'
 '<li><a href="/calc/four-insurance/">4대보험료</a></li>'
 '</ul></section><!-- /q2-quick -->')
JS = r'''<script>/* q2-search */(function(){var i=document.getElementById('q2_in');if(!i)return;var x=document.getElementById('q2_x'),nr=document.getElementById('q2_nr'),cnt=document.getElementById('q2_cnt'),qt=document.getElementById('q2_qt'),ul=document.getElementById('q2_ul');
var AL={'/calc/market-fee/':'쿠팡 스마트스토어 네이버 11번가 지마켓 옥션 정산 판매수수료','/calc/margin/':'이익 순이익 남는돈 역산 판매가','/calc/wage/':'알바 아르바이트 주휴 최저임금 월급 시급','/calc/four-insurance/':'국민연금 건강보험 고용보험 산재 장기요양 사대보험 실수령 인건비 공제','/calc/vat/':'부가가치세 공급가액 세액 vat','/calc/withholding-3-3/':'프리랜서 원천세 3.3 사업소득 외주','/calc/income-tax/':'종소세 종합소득세 5월','/calc/roas/':'광고 수익률 roas','/calc/import-cost/':'관세 해외 직구 수입 소싱 알리 1688','/calc/severance-pay/':'퇴직 퇴직금','/calc/annual-leave/':'연차 휴가','/calc/volume-weight/':'택배 부피 박스 상자','/calc/card-fee/':'카드 수수료 우대','/calc/loan-payment/':'대출 이자 상환 원리금','/calc/unit-price/':'용량 그램 가성비','/calc/break-even/':'bep 고정비'};
function n(t){return(t||'').toLowerCase().replace(/[\s·\-.,()%]/g,'')}
var cards=[].slice.call(document.querySelectorAll('main .grid a.card'));
cards.forEach(function(a){a._k=n(a.textContent+' '+(AL[a.getAttribute('href')]||''))});
var STOP={'계산기':1,'계산':1,'계산법':1,'계산하기':1,'구하기':1,'구하는법':1,'방법':1,'공식':1,'얼마':1};
function toks(v){var out=[];(v||'').toLowerCase().split(/[\s,·/]+/).forEach(function(w){w=n(w);if(!w||STOP[w])return;var w2=w.replace(/(계산기|계산하기|계산법|계산)$/,'');out.push(w2||w)});return out}
function run(){var raw=n(i.value),T=toks(i.value),q=raw;x.hidden=!i.value;var hit=0;
var sc=cards.map(function(a){if(!T.length)return raw?(a._k.indexOf(raw)>=0||/^(계산기|계산)$/.test(raw)?99:0):99;var k=0;T.forEach(function(t){if(a._k.indexOf(t)>=0)k++});if(raw&&a._k.indexOf(raw)>=0)k=Math.max(k,T.length);return k});
var best=Math.max.apply(null,sc.concat([0]));if(!T.length&&!raw)best=99;
cards.forEach(function(a,j){var ok=!raw||(best>0&&sc[j]===best);a.classList.toggle('q2hide',!ok);if(ok)hit++});
[].slice.call(document.querySelectorAll('main .grid')).forEach(function(g){var h=g.previousElementSibling;var any=[].some.call(g.querySelectorAll('a.card'),function(a){return!a.classList.contains('q2hide')});g.classList.toggle('q2hide',!any);if(h&&h.tagName==='H2')h.classList.toggle('q2hide',!any)});
var on=!!q;var mn=i.closest('main');if(mn)mn.classList.toggle('q2on',on);qt.hidden=on;ul.hidden=on;nr.hidden=!(on&&hit===0);cnt.hidden=!(on&&hit>0);if(on&&hit>0)cnt.textContent='찾은 계산기 '+hit+'개 — 아래 목록에 표시';
}
i.addEventListener('input',run);i.addEventListener('search',run);
i.addEventListener('keydown',function(e){if(e.key==='Enter'){var f=cards.filter(function(a){return!a.classList.contains('q2hide')});if(i.value&&f.length===1){location.href=f[0].getAttribute('href')}else if(f.length){i.blur();f[0].scrollIntoView({block:'center'})}}});
x.addEventListener('click',function(){i.value='';run();i.focus()});})();</script>'''
m = re.search(r'<p class="lead">.*?</p>', s, re.S)
if not m or '</main>' not in s:
    print('ERROR: lead/main not found'); sys.exit(1)
s = s[:m.end()] + HTML + s[m.end():]
s = s.replace('</head>', CSS + '</head>', 1)
s = s.replace('</main>', JS + '</main>', 1)
open(p, 'w', encoding='utf-8').write(s)
print('ok q2')
