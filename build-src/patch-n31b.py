# n31b: /calc/overtime-pay/ 자주 묻는 질문에 '출퇴근 시각만 알 때' 안내 1개(새 도우미 n31 사용법). 멱등.
import io,sys
p=sys.argv[1] if len(sys.argv)>1 else 'calc/overtime-pay/index.html'
s=io.open(p,encoding='utf-8').read()
if '<!--n31b-->' in s: print('n31b already');sys.exit()
A='계산기에서는 연장 칸과 야간 칸에 겹친 시간을 각각 넣습니다.</p></div>'
assert s.count(A)==1
Q=('<!--n31b--><div class="qa"><b>연장·야간이 몇 시간인지 모르겠어요. 출퇴근 시각만 알아요</b>'
   '<p>계산기의 \'출퇴근 시각으로 시간 채우기\'를 펼쳐 출근·퇴근 시각, 휴게시간, 한 주에 그렇게 일한 날 수를 넣고 채우기를 누르세요. '
   '하루 8시간을 넘은 시간과 주 40시간을 넘은 시간을 연장으로, 밤 10시~아침 6시에 걸친 시간을 야간으로, 쉬는 날 일한 시간을 휴일로 나눠 아래 칸에 한 주 시간으로 넣어 줍니다. '
   '예를 들어 아침 9시~밤 9시(휴게 1시간)를 주 5일 일하면 하루 실근무 11시간이라 연장 15시간, 밤 9시에 끝나니 야간은 0시간입니다. '
   '휴게시간은 낮 시간에서 먼저 빼므로, 밤에 쉬었다면 야간 칸을 그만큼 줄여 주세요.</p></div>')
s=s.replace(A,A+Q,1);io.open(p,'w',encoding='utf-8').write(s);print('n31b ok')
