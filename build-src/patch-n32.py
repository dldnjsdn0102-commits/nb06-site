# n32 (관점 ⑩ 경쟁 비교 — ezloan 연장수당 계산기는 시급/월급 선택): 연장·야간·휴일수당에 '시급 / 월급(통상임금)' 선택.
# 월급이면 통상시급 = 월 통상임금 ÷ 209시간(주 40시간·주휴 포함 기준)으로 바꿔 기존 식 그대로 계산. 시급 모드 결과 변경 0. 멱등.
import io,sys
p=sys.argv[1] if len(sys.argv)>1 else 'app/index.html'
s=io.open(p,encoding='utf-8').read()
if '/*n32*/' in s: print('n32 already'); sys.exit()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b,1)
rep('<label for="ov_h">시급 (통상시급)<span class="hint">기본 시급. 월급제면 월 통상임금 ÷ 209시간(주 40시간 기준)</span></label>',
    '<label>무엇으로 넣을까요</label><div class="seg" id="ov_u"><button aria-pressed="true" data-v="h">시급</button><button aria-pressed="false" data-v="m">월급(통상임금)</button></div><!--n32-->'
    '<label for="ov_h" id="ov_hl">시급 (통상시급)<span class="hint" id="ov_hh">기본 시급. 월급제면 위에서 \'월급\'을 고르세요</span></label>')
rep("ovs:'5',ovp:'w'","ovs:'5',ovp:'w',ovu:'h'")
rep("seg('ov_s','ovs');seg('ov_p','ovp');","seg('ov_s','ovs');seg('ov_p','ovp');seg('ov_u','ovu');")
rep("/*n27*/{const ov=Calc.ovt(N($('ov_h').value),",
    "/*n27*/{/*n32*/const ovm=st.ovu==='m',ovw=N($('ov_h').value);try{$('ov_hl').firstChild.nodeValue=ovm?'월 통상임금':'시급 (통상시급)';$('ov_hh').textContent=ovm?'기본급 + 매달 정해서 주는 고정 수당(연장·야간수당처럼 일한 만큼 달라지는 돈은 빼고). 209시간(주 40시간·주휴 포함)으로 나눕니다 — 어떤 수당이 들어가는지는 회사마다 달라 참고용':'기본 시급. 월급제면 위에서 \\'월급\\'을 고르세요'}catch(e){}\n  const ov=Calc.ovt(ovm?ovw/209:ovw,")
rep("$('ov_rows').innerHTML=row('시급',won(ov.h))",
    "$('ov_rows').innerHTML=(ovm?row('월 통상임금',won(ovw))+row('통상시급 (÷209시간)',won(ov.h)):row('시급',won(ov.h)))")
rep("copies.ov='연장수당: =시급*연장시간*'","copies.ov=(ovm?'시급: =월통상임금/209\\n':'')+'연장수당: =시급*연장시간*'")
io.open(p,'w',encoding='utf-8').write(s);print('n32 ok')
