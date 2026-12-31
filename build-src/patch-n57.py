#!/usr/bin/env python3
# n57: 카드 1217 — 기한 후 신고 가산세 계산기에 '적게 신고함(수정신고)' 추가.
# 국세기본법 제47조의3①2호 과소신고가산세 10%, 제48조②1호 수정신고 감면(1개월 90%·3개월 75%·6개월 50%·1년 30%·1년6개월 20%·2년 10%).
# 멱등: 표시 /*n57*/ 있으면 건너뜀.  사용: python3 build-src/patch-n57.py <사이트폴더>
import sys,os
root=sys.argv[1] if len(sys.argv)>1 else '.'
p=os.path.join(root,'app/index.html');s=open(p,encoding='utf-8').read()
if '/*n57*/' in s: print('n57: 이미 적용 — 0파일');sys.exit(0)
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    if n!=cnt: raise SystemExit('n57: 찾는 글 %d곳(기대 %d): %s'%(n,cnt,a[:80]))
    s=s.replace(a,b)
# 1) 화면: 신고 방식 선택 + 라벨 id
rep('<div class="seg" id="lp_k"><button aria-pressed="true" data-v="vat">부가세</button><button aria-pressed="false" data-v="inc">종합소득세</button></div>\n',
 '<div class="seg" id="lp_k"><button aria-pressed="true" data-v="vat">부가세</button><button aria-pressed="false" data-v="inc">종합소득세</button></div>\n'
 '<label>어떤 경우인가요<span class="hint" id="lp_mh">기한까지 신고를 아예 안 했으면 \'신고 안 함\', 기한 안에 신고했는데 세금을 적게 신고했으면 \'적게 신고함\'</span></label>\n'
 '<div class="seg" id="lp_m"><!--n57--><button aria-pressed="true" data-v="nf">신고 안 함</button><button aria-pressed="false" data-v="uf">적게 신고함</button></div>\n')
rep('<label for="lp_t">신고하면 낼 세금<span class="hint">늦게 신고한 신고서의 납부할 세액(가산세 빼고)</span></label>',
 '<label for="lp_t"><span id="lp_tl">신고하면 낼 세금</span><span class="hint" id="lp_th">늦게 신고한 신고서의 납부할 세액(가산세 빼고)</span></label>')
rep('<label for="lp_f">실제 신고·납부한 날<span class="hint">신고하고 세금도 같은 날 낸다고 계산합니다</span></label>',
 '<label for="lp_f"><span id="lp_fl">실제 신고·납부한 날</span><span class="hint">신고하고 세금도 같은 날 낸다고 계산합니다</span></label>')
rep('<label for="lp_r">수입금액 · 선택<span class="hint">종합소득세 복식부기의무자만',
 '<label for="lp_r" id="lp_rl">수입금액 · 선택<span class="hint">종합소득세 복식부기의무자만')
rep('· 제48조②: 기한 후 신고 감면 1개월 이내 50%, 3개월 이내 30%, 6개월 이내 20% ·',
 '· 제48조②: 기한 후 신고 감면 1개월 이내 50%, 3개월 이내 30%, 6개월 이내 20% · 제47조의3①: 일반 과소신고가산세 = 더 낼 세액 × 10% · 제48조②1호: 수정신고 감면 1개월 이내 90%, 3개월 75%, 6개월 50%, 1년 30%, 1년 6개월 20%, 2년 10% ·')
# 2) 계산식: 6번째 인자 mode('uf' = 수정신고)
rep("lpt:function(tax,due,filed,rev,kind){var T=Math.max(+tax||0,0),R=kind==='inc'?Math.max(+rev||0,0):0;",
 "lpt:function(tax,due,filed,rev,kind,mode){/*n57*/var U=mode==='uf',T=Math.max(+tax||0,0),R=(!U&&kind==='inc')?Math.max(+rev||0,0):0;")
rep("m1=pe(d,1),m3=pe(d,3),m6=pe(d,6);",
 "m1=pe(d,1),m3=pe(d,3),m6=pe(d,6),m12=pe(d,12),m18=pe(d,18),m24=pe(d,24);")
rep("var red=ff<=m1?0.5:ff<=m3?0.3:ff<=m6?0.2:0,b20=T*0.2,br=R*7/10000,",
 "var red=U?(ff<=m1?0.9:ff<=m3?0.75:ff<=m6?0.5:ff<=m12?0.3:ff<=m18?0.2:ff<=m24?0.1:0):(ff<=m1?0.5:ff<=m3?0.3:ff<=m6?0.2:0),b20=T*(U?0.1:0.2),br=R*7/10000,")
rep("m1:fm(m1),m3:fm(m3),m6:fm(m6),long:o.days>1825}}",
 "m1:fm(m1),m3:fm(m3),m6:fm(m6),m12:fm(m12),m18:fm(m18),m24:fm(m24),uf:U,long:o.days>1825}}")
# 3) 상태·선택 버튼
rep("lpk:'vat',","lpk:'vat',lpm:'nf',")
rep("seg('lp_k','lpk');","seg('lp_k','lpk');seg('lp_m','lpm');")
# 4) 화면 갱신
rep("/*n47*/{const lp=Calc.lpt(N($('lp_t').value),$('lp_d').value,$('lp_f').value,N($('lp_r').value),st.lpk);",
 "/*n47*/{const UF=st.lpm==='uf';$('lp_tl').textContent=UF?'더 내야 할 세금':'신고하면 낼 세금';$('lp_th').textContent=UF?'수정신고로 늘어난 납부할 세액 — 처음 신고보다 덜 낸 세금(가산세 빼고)':'늦게 신고한 신고서의 납부할 세액(가산세 빼고)';$('lp_fl').textContent=UF?'수정신고·납부한 날':'실제 신고·납부한 날';$('lp_r').style.display=$('lp_rl').style.display=UF?'none':'';\n  const lp=Calc.lpt(N($('lp_t').value),$('lp_d').value,$('lp_f').value,N($('lp_r').value),st.lpk,st.lpm);")
rep("else if(!lp.late){$('lp_out').textContent=won(0);$('lp_cap').textContent='기한 안에 신고·납부 — 무신고·납부지연 가산세가 없습니다';$('lp_rows').innerHTML=row('낼 세금',won(lp.tax))+row('1개월 안 신고 시 50% 감면',lp.m1+'까지');copies.lp=''}",
 "else if(!lp.late){$('lp_out').textContent=won(0);$('lp_cap').textContent=lp.uf?'기한 안에 고쳐 신고·납부 — 과소신고·납부지연 가산세가 없습니다':'기한 안에 신고·납부 — 무신고·납부지연 가산세가 없습니다';$('lp_rows').innerHTML=row('낼 세금',won(lp.tax))+row(lp.uf?'1개월 안 수정신고 시 90% 감면':'1개월 안 신고 시 50% 감면',lp.m1+'까지');copies.lp=''}")
rep("$('lp_cap').textContent='기한 뒤 '+lp.days+'일 · '+(lp.red?'무신고가산세 '+pc(lp.red)+' 감면 구간':'6개월이 지나 감면 없음')",
 "$('lp_cap').textContent='기한 뒤 '+lp.days+'일 · '+(lp.uf?(lp.red?'과소신고가산세 '+pc(lp.red)+' 감면 구간':'2년이 지나 감면 없음'):(lp.red?'무신고가산세 '+pc(lp.red)+' 감면 구간':'6개월이 지나 감면 없음'))+(lp.uf?' · 세무서 안내(과세자료 해명 통지 등)를 받고 고치면 감면이 없어요':'')")
rep("$('lp_rows').innerHTML=row('늦은 날수',lp.days+'일')+row(lp.useRev?'무신고 (수입금액 0.07%)':'무신고가산세 (20%)',won(lp.base))+row('신고 감면 ('+pc(lp.red)+')',lp.cut?'−'+won(lp.cut):won(0))+row('감면 후 무신고가산세',won(lp.nf))+row('납부지연 ('+lp.ld+'일)',won(lp.lp))+row('세금+가산세 함께',won(lp.pay))+(lp.red?row(pc(lp.red)+' 감면 마지막 날',lp.red===0.5?lp.m1:lp.red===0.3?lp.m3:lp.m6):'');",
 "const NM=lp.uf?'과소신고':'무신고',LD={0.9:lp.m1,0.75:lp.m3,0.5:lp.uf?lp.m6:lp.m1,0.3:lp.uf?lp.m12:lp.m3,0.2:lp.uf?lp.m18:lp.m6,0.1:lp.m24};\n  $('lp_rows').innerHTML=row('늦은 날수',lp.days+'일')+row(lp.useRev?'무신고 (수입금액 0.07%)':NM+'가산세 ('+(lp.uf?'10%':'20%')+')',won(lp.base))+row((lp.uf?'수정신고':'신고')+' 감면 ('+pc(lp.red)+')',lp.cut?'−'+won(lp.cut):won(0))+row('감면 후 '+NM+'가산세',won(lp.nf))+row('납부지연 ('+lp.ld+'일)',won(lp.lp))+row('세금+가산세 함께',won(lp.pay))+(lp.red?row(pc(lp.red)+' 감면 마지막 날',LD[lp.red]):'');")
rep("copies.lp='감면 1개월 마감: =IF(DAY(EDATE(기한+1,1))<DAY(기한+1),EDATE(기한+1,1),EDATE(기한+1,1)-1)\\n(3개월·6개월 마감은 식의 1을 3·6으로 — 기한 다음 날부터 세는 민법 기간 계산)\\n감면율: =IF(신고일<=마감1,0.5,IF(신고일<=마감3,0.3,IF(신고일<=마감6,0.2,0)))\\n무신고가산세: =ROUNDDOWN('+(lp.useRev?'수입금액*0.0007':'세금*0.2')+'*(1-감면율),0)",
 "copies.lp='감면 1개월 마감: =IF(DAY(EDATE(기한+1,1))<DAY(기한+1),EDATE(기한+1,1),EDATE(기한+1,1)-1)\\n('+(lp.uf?'3·6·12·18·24개월':'3개월·6개월')+' 마감은 식의 1을 '+(lp.uf?'3·6·12·18·24':'3·6')+'으로 — 기한 다음 날부터 세는 민법 기간 계산)\\n'+(lp.uf?'감면율: =IF(신고일<=마감1,0.9,IF(신고일<=마감3,0.75,IF(신고일<=마감6,0.5,IF(신고일<=마감12,0.3,IF(신고일<=마감18,0.2,IF(신고일<=마감24,0.1,0))))))\\n과소신고가산세: =ROUNDDOWN(더낼세금*0.1*(1-감면율),0)':'감면율: =IF(신고일<=마감1,0.5,IF(신고일<=마감3,0.3,IF(신고일<=마감6,0.2,0)))\\n무신고가산세: =ROUNDDOWN('+(lp.useRev?'수입금액*0.0007':'세금*0.2')+'*(1-감면율),0)')+'")
rep("lpt:['기한 후 신고 가산세','부가세·종합소득세를 늦게 신고·납부했을 때 무신고가산세(기한 후 신고 감면 반영)와 납부지연가산세를","lpt:['기한 후 신고 가산세','부가세·종합소득세를 늦게 신고·납부했을 때 무신고가산세(기한 후 신고 감면 반영), 적게 신고해 고칠 때 과소신고가산세(수정신고 감면 반영)와 납부지연가산세를")
rep("가산세 합계: =무신고가산세+납부지연가산세'}}","가산세 합계: ='+(lp.uf?'과소신고':'무신고')+'가산세+납부지연가산세'}}")
# 5) 가정 문구
rep("<span data-t=\"lpt\">기한 후 신고 가산세 탭은 세무서 고지 전에 스스로 기한 후 신고하고 같은 날 세금을 낸 경우의 일반 무신고가산세(20%)와 납부지연가산세(하루 0.022%)만 계산하며 원 미만은 버립니다 — 부정행위(40%)·과소신고·영세율",
 "<span data-t=\"lpt\">기한 후 신고 가산세 탭은 세무서 고지 전에 스스로 기한 후 신고(또는 '적게 신고함'을 고르면 수정신고)하고 같은 날 세금을 낸 경우의 일반 무신고가산세(20%)·일반 과소신고가산세(10%)와 납부지연가산세(하루 0.022%)만 계산하며 원 미만은 버립니다 — 부정행위(40%)·초과환급신고·영세율")
open(p,'w',encoding='utf-8').write(s);print('n57: app/index.html 1파일')
