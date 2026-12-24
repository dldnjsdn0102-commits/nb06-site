# n36: 관점 ⑪ 처음 쓰는 사람 3명(폰 390, 엔터로 칸 이어 쓰기).
# 찾은 것: 폰에서 계산기 칸을 차례로 채울 때(엔터=다음 칸, n28) 화면 아래 '결과 바'(p1-dock, 60px 고정)가
#   다음 칸을 덮는 경우 — 계산기 33개 칸 133개 중 8개(연차 입사일·묶음 원가·수입 원가·수수료·연장수당·퇴직금 등).
#   브라우저는 칸이 화면 안에 있다고 보고 스크롤하지 않아, 덮인 칸에 무엇을 치는지 안 보임.
# 고침: 계산기 안 칸에 포커스가 가면, 결과 바가 켜져 있고 칸 아래쪽이 바에 닿을 때만 그만큼(+16px) 페이지를 올림.
#   /app/ 직접 열기(폰 600px 이하)의 내부 결과 바(.dock)도 같은 처리. 계산식·결과 값 변경 0. 멱등.
import io,sys,os,glob
root=sys.argv[1] if len(sys.argv)>1 else '.'
M='/* n36 */'
A="function hook(){try{var d=f.contentDocument;['input','change','click']"
B=("function keep(el){try{if(!el||!/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName))return;upd();if(!bar.classList.contains('on'))return;"
   "var bot=f.getBoundingClientRect().top+el.getBoundingClientRect().bottom,dt=bar.getBoundingClientRect().top;"
   "if(bot>dt-8)window.scrollBy(0,bot-dt+16)}catch(e){}}"+M+
   "function hook(){try{var d=f.contentDocument;d.addEventListener('focusin',function(e){setTimeout(function(){keep(e.target)},80)},true);['input','change','click']")
changed=0
for fp in sorted(glob.glob(os.path.join(root,'calc','*','index.html'))):
    s=io.open(fp,encoding='utf-8').read()
    if 'p1-dock' not in s or M in s: continue
    assert s.count(A)==1,fp
    s=s.replace(A,B,1);io.open(fp,'w',encoding='utf-8').write(s);changed+=1
# /app/ 단독(폰) 내부 결과 바
fp=os.path.join(root,'app','index.html');s=io.open(fp,encoding='utf-8').read()
AA="window.addEventListener('scroll',dock,{passive:true});window.addEventListener('resize',dock);"
BB=AA+M+("document.addEventListener('focusin',e=>{const el=e.target;if(!/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName))return;"
 "setTimeout(()=>{try{dock();const d=$('dock');if(!d||!d.classList.contains('on'))return;const bot=el.getBoundingClientRect().bottom,dt=d.getBoundingClientRect().top;"
 "if(bot>dt-8)window.scrollBy(0,bot-dt+16)}catch(x){}},80)},true);")
if M not in s:
    assert s.count(AA)==1
    s=s.replace(AA,BB,1);io.open(fp,'w',encoding='utf-8').write(s);changed+=1
print('바뀐 파일',changed)
