# n40: 관점 ④ 모바일 화면(작은 폰 320·360px, 큰 금액).
# 찾은 것: 폰(600px 이하)에서 계산기 칸이 두 칸씩 나란히 놓이면(.f.h) 칸 안 글자 폭이 좁아
#   360px(갤럭시 흔한 폭)에서 '1,000,000'(9자)부터, 320px에서 '123,456'부터 숫자 뒤가 잘려 보임
#   (예: 광고비 1,000,000 → '1,000,00', 부가세 금액 123,456,789 → '123,456,'). 계산은 맞지만 넣은 값을 확인할 수 없음.
#   결과 큰 숫자(.big)도 320px에서 13자 넘으면 오른쪽이 잘림.
# 고침: 나란히 3칸·2:1칸(.tri·.pair, 개수·cm)은 먼저 칸 안쪽 여백을 6px로 줄이고, 칸에 넣은 숫자가 칸 폭보다 길 때만 그 칸 글자를 줄임(최소 16px — 아이폰은 16px 밑이면 칸을 누를 때 화면이 확대됨). 16px 밑으로 줄여야 하면 그 칸을 한 줄 전체 폭으로(r1w).
#   결과 큰 숫자도 넘칠 때만 줄임(최소 24px). 넘치지 않으면 아무것도 바꾸지 않음. 계산식·결과 값 변경 0. 멱등.
import io,sys,os
root=sys.argv[1] if len(sys.argv)>1 else '.'
M='/* n40 */'
JS=('<script>'+M+'(function(){try{var cv=document.createElement("canvas").getContext("2d");'
 'function tw(el,fs,t){var cs=getComputedStyle(el);cv.font=cs.fontWeight+" "+fs+"px "+cs.fontFamily;return cv.measureText(t).width}'
 'function fitIn(i){if(!i||i.tagName!=="INPUT"||/date|time|checkbox|radio|hidden/.test(i.type))return;var w=i.clientWidth;if(!w)return;'
 'i.style.fontSize="";i.style.paddingLeft="";i.style.paddingRight="";var f=i.closest(".f.h");if(f&&f.classList.contains("n40w")){f.classList.remove("n40w","r1w");w=i.clientWidth}'
 'var cs=getComputedStyle(i),av=w-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight)-2,fs=parseFloat(cs.fontSize),t=i.value||i.placeholder||"",x=tw(i,fs,t);'
 'if(x<=av)return;if(!f&&parseFloat(cs.paddingLeft)>6){av+=parseFloat(cs.paddingLeft)+parseFloat(cs.paddingRight)-12;i.style.paddingLeft=i.style.paddingRight="6px";if(x<=av)return}'
 'var n=Math.floor(fs*av/x*10)/10;if(n>=16||!f){i.style.fontSize=Math.max(16,n)+"px";return}'
 'if(f&&!f.classList.contains("r1w")){f.classList.add("n40w","r1w");av=i.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight)-2;x=tw(i,fs,t);if(x<=av)return;n=Math.floor(fs*av/x*10)/10}'
 'i.style.fontSize=Math.max(16,n)+"px"}'
 'function fitBig(b){if(!b.clientWidth)return;b.style.fontSize="";var p=b.parentElement,pc=getComputedStyle(p),av=Math.min(b.clientWidth,p.clientWidth-parseFloat(pc.paddingLeft)-parseFloat(pc.paddingRight)),r=document.createRange();r.selectNodeContents(b);var x=r.getBoundingClientRect().width,fs=parseFloat(getComputedStyle(b).fontSize);'
 'if(x>av+1)b.style.fontSize=Math.max(24,Math.floor(fs*av/x*10)/10)+"px"}'
 'function all(){var s=document.querySelector(".calc.on")||document;s.querySelectorAll("input").forEach(fitIn);s.querySelectorAll(".big").forEach(fitBig)}'
 'var q=0;function later(){if(q)return;q=requestAnimationFrame(function(){q=0;all()})}'
 'document.addEventListener("input",function(e){fitIn(e.target);later()});'
 '["change","focusout","click"].forEach(function(ev){document.addEventListener(ev,function(){setTimeout(later,30)})});'
 'window.addEventListener("resize",later);window.addEventListener("hashchange",function(){setTimeout(later,30)});window.addEventListener("load",later);'
 'if(document.fonts&&document.fonts.ready)document.fonts.ready.then(later);setTimeout(later,300);window.n40fit=all'
 '}catch(e){}})();</script>\n')
fp=os.path.join(root,'app','index.html');s=io.open(fp,encoding='utf-8').read()
if M in s: print('바뀐 파일 0')
else:
    assert s.count('</body>')==1
    s=s.replace('</body>',JS+'</body>',1);io.open(fp,'w',encoding='utf-8').write(s);print('바뀐 파일 1')
