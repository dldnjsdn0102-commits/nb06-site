# n35: 관점 ⑥ 다음 계산기 연결·사이트 안 이동.
# 찾은 것: ① 12/24 새로 만든 연장·야간·휴일수당 계산기(/calc/overtime-pay/)와 해설(/guide/overtime-pay-calculation/)로
#   들어오는 해설 링크가 짝 해설·which-calculator 2곳뿐. 주휴수당·최저임금 월급·직원 1명 비용·알바 추가 매출 해설 4편은
#   본문에 '연장·야간·휴일 가산은 따로(넣지 않음)'라고 써 놓고도 계산할 곳으로 이어 주지 않음 → 문장에 링크 + '바로 계산하기' 카드.
#   (연장수당 해설은 이미 주휴수당·직원 비용 해설로 링크하는데 반대 방향이 없었음)
# ② '상황별 계산기 목록'(/calc/, 33개 묶음 허브)으로 들어오는 링크가 홈 1곳뿐 → 모든 페이지 바닥글에 '계산기 목록' 링크.
# 계산식 변경 0. 멱등(두 번째 실행 바뀐 파일 0).
import io,sys,os,glob
root=sys.argv[1] if len(sys.argv)>1 else '.'
M='<!--n35-->'
OT_CARD='<a class="card" href="/calc/overtime-pay/"><b>연장·야간·휴일수당</b><span>시급과 시간으로 가산수당·한 달 합계, 5인 미만 차이</span></a>'
OT_GCARD='<a class="card" href="/guide/overtime-pay-calculation/"><b>연장근로수당 계산법 2026·2027 — 1.5배·야간 50%·휴일 8시간 넘으면 2배</b><span>가산 비율과 5인 미만 사업장 차이, 한 달 합계 예시.</span></a>'
CALC_H='<h2>바로 계산하기</h2><div class="grid">'
READ_H='<h2>같이 읽을 해설</h2><div class="grid">'
changed=0
def ed(p,pairs):
    global changed
    fp=os.path.join(root,p);s=io.open(fp,encoding='utf-8').read()
    if M in s: print(p,'already');return
    for a,b in pairs:
        assert s.count(a)==1,(p,a[:50]);s=s.replace(a,b,1)
    io.open(fp,'w',encoding='utf-8').write(s);changed+=1;print(p,'ok')

L='<a href="/calc/overtime-pay/">연장·야간·휴일수당 계산기</a>'
ed('guide/weekly-holiday-pay/index.html',[
 ('<li>연장·야간·휴일 가산수당은 따로입니다. 세금·4대보험 공제 전 금액입니다.</li>',
  '<li>연장·야간·휴일 가산수당은 따로입니다('+L+'에서 한 달 합계를 볼 수 있어요). 세금·4대보험 공제 전 금액입니다.</li>'+M),
 (CALC_H,CALC_H+OT_CARD),(READ_H,READ_H+OT_GCARD)])
ed('guide/minimum-wage-2027-monthly/index.html',[
 ('<p>주의: 연장·야간·휴일 가산과 4대보험·세금 공제는 넣지 않은 세전 금액입니다. 공제 후 금액은 4대보험료 계산기로 보세요.</p>',
  '<p>주의: 연장·야간·휴일 가산과 4대보험·세금 공제는 넣지 않은 세전 금액입니다. 가산수당은 '+L+'로, 공제 후 금액은 4대보험료 계산기로 보세요.</p>'+M),
 (CALC_H,CALC_H+OT_CARD),(READ_H,READ_H+OT_GCARD)])
ed('guide/employee-total-cost/index.html',[
 ('<!--f1--> 연차수당·식대·연장근로는 뺐습니다.</p>',
  '<!--f1--> 연차수당·식대·연장근로는 뺐습니다. 연장·야간 근무가 잦다면 '+L+'로 나온 한 달 가산수당을 월급에 더해 보세요.</p>'+M),
 (CALC_H,CALC_H+OT_CARD)])
ed('guide/part-timer-extra-sales/index.html',[
 ('연장·야간·휴일 수당은 넣지 않아 실제 인건비는 더 큽니다.',
  '연장·야간·휴일 수당('+L+')은 넣지 않아 실제 인건비는 더 큽니다.'+M),
 (CALC_H,CALC_H+OT_CARD)])

# 역링크(l1 규칙: 해설이 계산기를 걸면 계산기 '관련 해설'에도 그 해설)
RA='<a class="card" href="/guide/employee-total-cost/"><b>직원 한 명 총 인건비</b><span>월급에 수당·4대보험 사업주 몫·퇴직금 적립까지 더한 실제 비용을 확인하세요.</span></a></div>'
RB=('<a class="card" href="/guide/employee-total-cost/"><b>직원 한 명 총 인건비</b><span>월급에 수당·4대보험 사업주 몫·퇴직금 적립까지 더한 실제 비용을 확인하세요.</span></a>'
    '<a class="card" href="/guide/minimum-wage-2027-monthly/"><b>2027 최저임금 월급 환산 — 주휴수당 포함 2,236,300원</b><span>2027년 시급 10,700원 기준 근무시간별 월급(주휴 포함). 가산수당은 여기에 더해집니다.</span></a>'
    '<a class="card" href="/guide/part-timer-extra-sales/"><b>알바 1명 쓰면 몇 개 더 팔아야 할까</b><span>인건비를 메우는 추가 매출. 야간·휴일 근무가 많으면 가산수당만큼 더 필요합니다.</span></a></div>'+M)
ed('calc/overtime-pay/index.html',[(RA,RB)])

# ② 바닥글 '계산기 목록'
FA='<a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a>'
FB='<a href="/calc/">계산기 목록</a><a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a>'
nf=0;skip=[]
for fp in sorted(glob.glob(os.path.join(root,'**','index.html'),recursive=True)):
    if 'build-src' in fp or '.git' in fp: continue
    s=io.open(fp,encoding='utf-8').read()
    i=s.find('<footer')
    if i<0: continue
    foot=s[i:]
    if FB in foot: continue
    if foot.count(FA)!=1: skip.append(os.path.relpath(fp,root));continue
    s=s[:i]+foot.replace(FA,FB,1)
    io.open(fp,'w',encoding='utf-8').write(s);nf+=1;changed+=1
print('footer ok',nf,'skip',skip)

def sub(p,a,b):
    global changed
    fp=os.path.join(root,p);s=io.open(fp,encoding='utf-8').read()
    if b in s: return
    if s.count(a)!=1: print('date skip',p,a[-40:]);return
    io.open(fp,'w',encoding='utf-8').write(s.replace(a,b,1));changed+=1
import re
for g in ['weekly-holiday-pay','minimum-wage-2027-monthly','employee-total-cost','part-timer-extra-sales']:
    fp=os.path.join(root,'sitemap.xml');s=io.open(fp,encoding='utf-8').read()
    m=re.search(r'<loc>https://delocalc.com/guide/'+g+r'/</loc><lastmod>([0-9-]+)</lastmod>',s)
    if m and m.group(1)<'2026-12-24': sub('sitemap.xml',m.group(0),m.group(0).replace(m.group(1),'2026-12-24'))
print('changed',changed)
