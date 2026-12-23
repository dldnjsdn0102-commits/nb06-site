# n31 (관점 ⑩ 경쟁 비교 → 연장·야간·휴일수당): '출퇴근 시각으로 시간 채우기'(기본 접힘).
# 출근·퇴근 시각·휴게(분)·평일 일수·쉬는 날 일수 → 하루 실근무·야간(22~06) 시간을 나눠 한 주 연장·야간·휴일·휴일 8시간 초과 칸에 채움.
# 기존 계산식 변경 0(칸만 채움). 도우미 칸은 id 없이 → 결과 링크·'입력:' 줄·계산 근거에 섞이지 않음. 멱등.
import sys,io
p=sys.argv[1] if len(sys.argv)>1 else 'app/index.html'
s=io.open(p,encoding='utf-8').read()
ALREADY=('/* n31 */' in s)
if ALREADY: print('n31 already')
if not ALREADY:
  A='<label for="ov_e">연장근로 시간'
  assert s.count(A)==1
  H=('<details class="n17 n31" id="ov_tm"><!-- n31 --><summary>출퇴근 시각으로 시간 채우기</summary>'
   '<p class="n31i">한 주에 같은 시간대로 일한다고 보고, 아래 칸의 연장·야간·휴일 시간을 대신 계산해 채웁니다.</p>'
   '<div class="n31g"><label>출근 시각<input type="time" data-n31="t1" value="09:00"></label>'
   '<label>퇴근 시각<input type="time" data-n31="t2" value="20:00"></label></div>'
   '<label>휴게시간 (분)<span class="hint">하루 쉬는 시간. 낮 시간에서 먼저 뺍니다</span><input data-n31="b" inputmode="numeric" value="60"></label>'
   '<label>평일에 이렇게 일한 날 (한 주)<span class="hint">소정 근로일 — 보통 월~금 5일</span><input data-n31="wd" inputmode="numeric" value="5"></label>'
   '<label>쉬는 날에 이렇게 일한 날 (한 주)<span class="hint">주휴일·공휴일에 나와 일한 날(없으면 0)</span><input data-n31="hd" inputmode="numeric" value="0"></label>'
   '<button type="button" class="n31b" id="ov_tf">아래 칸에 한 주 시간으로 채우기</button>'
   '<p class="n31n" id="ov_tn" aria-live="polite"></p></details>\n')
  s=s.replace(A,H+A,1)
  CSS=('<style>/* n31 */.n31i{margin:0 0 6px;font-size:15px;line-height:1.55;word-break:keep-all}'
   '.n31 label{display:block;margin-top:10px}.n31 label input{display:block;width:100%;box-sizing:border-box;margin-top:6px}'
   '.n31g{display:grid;grid-template-columns:1fr 1fr;gap:10px}.n31g label{margin-top:4px}@media(max-width:440px){.n31g{grid-template-columns:1fr;gap:0}}'
   '.n31 input[type=time]{min-height:48px;font:500 16px "Inter Tight","Noto Sans KR",sans-serif;padding:8px 4px 8px 8px;min-width:0;border-radius:12px;border:1px solid var(--line);background:inherit;color:var(--ink)}'
   '.n31b{display:block;width:100%;margin:14px 0 0;min-height:48px;padding:10px 14px;border-radius:12px;border:1px solid rgba(212,175,55,.6);background:rgba(212,175,55,.12);color:inherit;font:700 16px "Noto Sans KR",sans-serif;cursor:pointer;word-break:keep-all}'
   '.n31n{margin:10px 0 0;font-size:15px;line-height:1.6;word-break:keep-all}.n31n:empty{display:none}.n31n.bad{color:#dc2626}</style>\n')
  JS=r'''<script>/* n31 */
  function n31split(t1,t2,brk){const m=x=>{const a=/^(\d{1,2}):(\d{2})/.exec(String(x||''));if(!a)return NaN;const h=+a[1],mi=+a[2];return h<24&&mi<60?h*60+mi:NaN};
    let s=m(t1),e=m(t2);if(!isFinite(s)||!isFinite(e))return null;if(e<=s)e+=1440;const span=e-s;
    const ov=(a,b)=>Math.max(0,Math.min(e,b)-Math.max(s,a));const night=ov(-120,360)+ov(1320,1800)+ov(2760,3240);
    const b=Math.min(Math.max(+brk||0,0),span);const fromDay=Math.min(b,span-night);const nWork=night-(b-fromDay);const work=span-b;
    return {span:span,work:work,night:nWork}}
  function n31week(d,wd,hd){const w=d.work/60,n=d.night/60;const reg=Math.min(w,8),xd=Math.max(w-8,0);
    const r2=x=>Math.round(x*100)/100;
    return {ext:r2(xd*wd+Math.max(reg*wd-40,0)),night:r2(n*(wd+hd)),hol:r2(reg*hd),holx:r2(xd*hd),w:r2(w),n:r2(n),xd:r2(xd),wk40:r2(Math.max(reg*wd-40,0))}}
  (function(){try{const box=document.getElementById('ov_tm');if(!box)return;const q=k=>box.querySelector('[data-n31='+k+']');const note=document.getElementById('ov_tn');
    const num=v=>{const n=(window.Calc&&Calc.num)?Calc.num(v):Number(String(v).replace(/[^0-9.]/g,''));return isFinite(n)?n:0};
    const f=x=>(Math.round(x*100)/100).toLocaleString('ko-KR');
    document.getElementById('ov_tf').addEventListener('click',()=>{note.classList.remove('bad');
      const d=n31split(q('t1').value,q('t2').value,num(q('b').value));
      let wd=Math.floor(num(q('wd').value)),hd=Math.floor(num(q('hd').value));
      if(!d){note.classList.add('bad');note.textContent='출근·퇴근 시각을 넣어 주세요';return}
      if(d.work<=0){note.classList.add('bad');note.textContent='휴게시간이 일한 시간보다 깁니다 — 휴게시간을 확인해 주세요';return}
      if(wd<0||hd<0||wd+hd>7||wd+hd===0){note.classList.add('bad');note.textContent='평일·쉬는 날 일한 날을 합쳐 1~7일로 넣어 주세요';return}
      const r=n31week(d,wd,hd);
      try{setSeg('ov_p','ovp','w')}catch(e){}
      const put=(id,v)=>{const el=document.getElementById(id);el.value=String(v);el.dispatchEvent(new Event('input',{bubbles:true}))};
      put('ov_e',r.ext);put('ov_n',r.night);put('ov_d',r.hol);put('ov_x',r.holx);try{run()}catch(e){}
      const P=['하루 실근무 '+f(r.w)+'시간'+(r.n>0?' (그중 밤 10시~아침 6시 '+f(r.n)+'시간)':'')];
      if(wd)P.push('평일 '+wd+'일 → 연장 '+f(r.ext)+'시간'+(r.ext>0?' ('+(r.xd>0?'하루 8시간 넘은 '+f(r.xd)+'시간 × '+wd+'일':'')+(r.xd>0&&r.wk40>0?' + ':'')+(r.wk40>0?'주 40시간 넘은 '+f(r.wk40)+'시간':'')+')':''));
      if(hd)P.push('쉬는 날 '+hd+'일 → 휴일 8시간까지 '+f(r.hol)+'시간 · 8시간 넘은 '+f(r.holx)+'시간');
      P.push('야간 '+f(r.night)+'시간');
      note.textContent=P.join(' · ')+' — 아래 칸에 한 주 시간으로 넣었습니다. 쉬는 시간은 낮 시간에서 먼저 뺐으니, 밤에 쉬었다면 야간 칸을 직접 줄여 주세요.';
      try{document.getElementById('ov_out').closest('.out').scrollIntoView({block:'nearest',behavior:'smooth'})}catch(e){}
    })}catch(e){}})();
  </script>
  '''
  B='<script>/* n28 */'
  assert s.count(B)==1
  s=s.replace(B,CSS+JS+B,1)
  io.open(p,'w',encoding='utf-8').write(s);print('n31 ok')
# n31 덧: 엔터=다음 칸(n28)이 접힌 상자 속 칸(크롬은 접힌 details 안도 offsetParent가 있음)으로 가지 않게
s=io.open(p,encoding='utf-8').read()
F="function fields(sec){return [...sec.querySelectorAll('input,select')].filter(e=>e.offsetParent&&!e.disabled"
G="function fields(sec){return [...sec.querySelectorAll('input,select')].filter(e=>e.offsetParent&&!e.closest('details:not([open])')&&!e.disabled"
if G not in s:
  assert s.count(F)==1; s=s.replace(F,G,1); io.open(p,'w',encoding='utf-8').write(s); print('n31 fields ok')
