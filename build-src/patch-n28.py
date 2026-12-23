#!/usr/bin/env python3
"""patch-n28 — 관점 ⑪ 처음 쓰는 사람 3명 시나리오에서 나온 것 2가지 (계산기 고도화방 2026-12-24 04시 차례)
 ① 폰으로 이동 중: 숫자 자판의 '엔터(다음/완료)'를 눌러도 아무 일이 없었음(입력칸이 form 밖, keydown 처리 없음, enterkeyhint 없음).
    → 엔터 = 다음 칸으로(전체 선택), 마지막 칸이면 자판을 닫고 결과로 스크롤. 자판 글자도 '다음'/'완료'로 보이게 enterkeyhint를 붙임.
 ② 급한 셀러: '결과 복사'로 붙여 넣은 글에 결과 숫자만 있고 무엇을 넣었는지·다시 여는 링크가 없어 받는 사람이 확인할 수 없었음.
    → 복사 글 끝에 '입력: 판매가 15,900 · 매입 원가 7,000 …'(보이는 칸·고른 버튼만)과 '다시 보기: <결과 링크>' 두 줄을 더함.
 계산식·결과 값 변경 0. 표시 /* n28 */. 여러 번 돌려도 같음.
사용: python3 build-src/patch-n28.py <사이트 루트>"""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
p = os.path.join(root, 'app', 'index.html')
s = open(p, encoding='utf-8').read()
if '/* n28 */' in s:
    print('바뀐 파일 0'); sys.exit(0)

old = "  L.push('(참고용 계산 · 셀러 계산기)');return L.join('\\n')}"
assert s.count(old) == 1, 'resultText 끝 줄을 못 찾음'
new = ("  /* n28 */try{const ii=n28inputs(out.closest('.calc'));if(ii)L.push('입력: '+ii)}catch(e){}"
       "try{L.push('다시 보기: '+s1link())}catch(e){}\n" + old)
s = s.replace(old, new)

# 기존 '칸을 누르면 전체 선택'(focus 처리)이 0초 뒤 다시 select()를 불러, 그 사이 다른 칸으로 옮기거나 자판을 닫으면 앞 칸으로 포커스가 되돌아감 → 아직 그 칸에 있을 때만 다시 선택.
old2 = "setTimeout(()=>{if(el.value===v0){try{el.select()}catch(e){}}},0)"
assert s.count(old2) == 1, '전체 선택 처리를 못 찾음'
s = s.replace(old2, "setTimeout(()=>{if(el.value===v0&&document.activeElement===el){try{el.select()}catch(e){}}},0)")

js = r"""<script>/* n28 */
function n28lab(el){let t='';const lb=el.labels&&el.labels[0];
  if(lb){const c=lb.cloneNode(true);c.querySelectorAll('.hint').forEach(h=>h.remove());t=c.textContent}
  if(!t.trim())t=el.getAttribute('aria-label')||'';return t.replace(/\s+/g,' ').replace(/\s*·\s*선택$/,'').trim()}
function n28inputs(sec){if(!sec)return '';const P=[];
  for(const el of sec.querySelectorAll('input[id],select[id],.seg')){if(!el.offsetParent)continue;
    if(el.classList.contains('seg')){const b=el.querySelector('button[aria-pressed=true]');if(b)P.push(b.textContent.replace(/\s+/g,' ').trim());continue}
    if(el.type==='checkbox'||el.type==='radio'||el.type==='hidden')continue;
    let v=el.value;if(el.tagName==='SELECT'){if(!v)continue;const o=el.options[el.selectedIndex];v=o?o.textContent:v}
    v=(v||'').trim();if(!v)continue;const l=n28lab(el);P.push(l?l+' '+v:v)}
  let s=P.join(' · ');if(s.length>400)s=s.slice(0,399)+'…';return s}
(function(){function fields(sec){return [...sec.querySelectorAll('input,select')].filter(e=>e.offsetParent&&!e.disabled&&e.type!=='hidden'&&e.type!=='checkbox'&&e.type!=='radio')}
  function hints(){for(const sec of document.querySelectorAll('.calc.on')){const L=fields(sec).filter(x=>x.tagName==='INPUT');
    L.forEach((el,i)=>{const w=i===L.length-1?'done':'next';if(el.getAttribute('enterkeyhint')!==w)el.setAttribute('enterkeyhint',w)})}}
  hints();window.addEventListener('load',hints);document.addEventListener('click',()=>setTimeout(hints,0),true);document.addEventListener('change',()=>setTimeout(hints,0),true);
  document.addEventListener('pointerdown',hints,true);
  document.addEventListener('keydown',e=>{if(e.key!=='Enter'||e.isComposing)return;const el=e.target;if(!el||el.tagName!=='INPUT')return;
    const sec=el.closest('.calc');if(!sec)return;const L=fields(sec).filter(x=>x.tagName==='INPUT');const i=L.indexOf(el);if(i<0)return;
    e.preventDefault();if(i<L.length-1){const n=L[i+1];n.focus();try{n.select()}catch(_){}}
    else{el.blur();const o=sec.querySelector('.out');if(o)try{o.scrollIntoView({block:'start',behavior:'smooth'})}catch(_){}}})})();
</script>"""
assert s.count('</body>') == 1
s = s.replace('</body>', js + '</body>')
open(p, 'w', encoding='utf-8').write(s)
print('바뀐 파일 1: app/index.html')
