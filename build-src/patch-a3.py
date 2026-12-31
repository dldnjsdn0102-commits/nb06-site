#!/usr/bin/env python3
# a3 (12/31, NB06 실행 방): 미래 주 묶음 해설 보강 — 파일이 있을 때만 고침, 멱등.
#  ① 1/11 묶음 guide/minimum-wage-increase-cost: 2027 고용보험 실업급여 1.0%(n56·a2와 같은 기준)로 2027 총비용 재계산
#     (app Calc.ins(월급,'2027',1.0,0,0) 값: 15h 918,810 · 20h 1,225,080 · 30h 1,837,680 · 40h 2,462,020)
#  ② 1/18 묶음 guide/amended-return-reduction: n57(가산세 계산기 '적게 신고함') 연결 + 엑셀 식 ROUND→ROUNDDOWN(원 미만 버림)
#  GLOBAL: ①의 설명 문장(카드·meta)은 모든 html에서 바꿈.
# 사용: python3 build-src/patch-a3.py <사이트폴더>   (묶음 덮기 → a1 → l1 → n35 → a2 → a3 → n38 순서)
import sys,os,re
root=sys.argv[1] if len(sys.argv)>1 else '.'
OLDL='주 40시간 직원 1명의 사업주 총비용은 월 2,366,410원에서 2,459,780원으로, 한 달 93,370원·1년 1,120,440원 늘어납니다.'
NEWL='주 40시간 직원 1명의 사업주 총비용은 월 2,366,410원에서 2,462,020원으로, 한 달 95,610원·1년 1,147,320원 늘어납니다.'
GLOBAL=[(OLDL,NEWL)]
P1='guide/minimum-wage-increase-cost/index.html'
E1=[('<b>월 +93,370원, 1년 +1,120,440원</b>','<b>월 +95,610원, 1년 +1,147,320원</b>'),
 ('월급 인상분에 국민연금·장기요양 요율 인상까지 겹칩니다.','월급 인상분에 국민연금·장기요양·고용보험 요율 인상까지 겹칩니다.'),
 ('(주 40시간 2027년 5,590원, 월 증가는 93,570원)','(주 40시간 2027년 5,590원, 월 증가는 95,810원)'),
 ('<td>834,600</td><td>917,980</td><td>34,860</td><td>418,320</td>','<td>834,600</td><td>918,810</td><td>35,690</td><td>428,280</td>'),
 ('<td>1,112,800</td><td>1,223,970</td><td>46,440</td><td>557,280</td>','<td>1,112,800</td><td>1,225,080</td><td>47,550</td><td>570,600</td>'),
 ('<td>1,669,200</td><td>1,836,010</td><td>69,720</td><td>836,640</td>','<td>1,669,200</td><td>1,837,680</td><td>71,390</td><td>856,680</td>'),
 ('<td>2,236,300</td><td>2,459,780</td><td>93,370</td><td>1,120,440</td>','<td>2,236,300</td><td>2,462,020</td><td>95,610</td><td>1,147,320</td>'),
 ('매달 12개(93,370 ÷ 8,000, 올림)','매달 12개(95,610 ÷ 8,000, 올림)'),
 ('(주 40시간 월급 차이 79,420원 vs 총비용 차이 93,370원). 2027년 국민연금 10%·장기요양 13.90%가 사업주 몫에도 붙습니다.',
  '(주 40시간 월급 차이 79,420원 vs 총비용 차이 95,610원). 2027년 국민연금 10%·장기요양 13.90%·고용보험 실업급여 1.0%가 사업주 몫에도 붙습니다.'),
 ('<li>고용보험 실업급여 요율 인상안은 법령 개정 전이라 넣지 않았습니다(0.9% 유지).</li>',
  '<li>고용보험 실업급여는 2027년 1월 1일부터 근로자·사업주 각 1.0%(2026년 0.9%)로 계산했습니다 — 2026-12-29 국무회의 의결 기준, 관보 공포 본문은 확인 중.</li>'),
 ('고용보험 실업급여 1.8% 노사 절반(고용노동부). 확인 2026-12-11, 기준일 2026-12-11.',
  '고용보험 실업급여 2026년 1.8%·2027년 2.0% 노사 절반(고용노동부, 2027년분은 2026-12-29 국무회의 의결). 확인 2026-12-11(2027 고용보험 반영 2026-12-31), 기준일 2026-12-31.')]
P2='guide/amended-return-reduction/index.html'
E2=[("<p><a href=\"/calc/vat-payable/\">부가세 납부액 계산기</a> — 누락 매출을 넣고 다시 계산한 차액이 '덜 신고한 세금'입니다</p>",
  "<p><a href=\"/calc/vat-payable/\">부가세 납부액 계산기</a> — 누락 매출을 넣고 다시 계산한 차액이 '덜 신고한 세금'입니다</p>\n<p><a href=\"/calc/late-filing-penalty/\">기한 후 신고 가산세 계산기</a>에서 '적게 신고함'을 고르고 그 차액과 수정신고·납부할 날을 넣으면 감면 뒤 과소신고 가산세와 납부지연 가산세를 함께 계산합니다.</p>"),
 ('남는 가산세: =ROUND(과소신고세액*0.1*(1-감면율),0)','남는 가산세: =ROUNDDOWN(과소신고세액*0.1*(1-감면율),0)')]
n=0
def fix(rel,E):
    global n
    p=os.path.join(root,rel)
    if not os.path.exists(p): return
    s=open(p,encoding='utf-8').read();o=s
    for a,b in E:
        if b in s: continue
        if s.count(a)!=1: raise SystemExit('a3: %s 찾는 글 %d곳: %s'%(rel,s.count(a),a[:60]))
        s=s.replace(a,b)
    if s!=o: s=re.sub(r'"dateModified":"\d{4}-\d{2}-\d{2}"','"dateModified":"2026-12-31"',s)
    if s!=o: open(p,'w',encoding='utf-8').write(s);n+=1;print('  고침',rel)
fix(P1,E1);fix(P2,E2)
for dp,dn,fn in os.walk(root):
    if '/.git' in dp or '/build-src' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f);s=open(p,encoding='utf-8').read();o=s
        for a,b in GLOBAL: s=s.replace(a,b)
        if s!=o: open(p,'w',encoding='utf-8').write(s);n+=1;print('  GLOBAL',os.path.relpath(p,root))
print('a3: %d파일'%n)
