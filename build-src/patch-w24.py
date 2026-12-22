# patch-w24 — 관점 ⑨ 해설 최신성 + ① 요율 재확인(2026-12-22 21:5x, 계산기 고도화방)
# 1) 해설 '4대보험 계산법'에 2027년 요율 표·수식 추가(1/1부터 2026 값만 있던 쪽)
# 2) app 4대보험 탭 '엑셀 수식 복사'가 고른 연도(2026/2027)의 요율로 나오게
# 3) 4대보험 계산기 본문 '14,990원로' → '14,990원으로'
# 두 번 돌려도 같다(표시 w24 확인). 사용: python3 patch-w24.py <사이트 폴더>
import sys,os
root=sys.argv[1] if len(sys.argv)>1 else '.'
def rw(p,fn):
    fp=os.path.join(root,p);s=open(fp,encoding='utf8').read();n=fn(s)
    if n!=s: open(fp,'w',encoding='utf8').write(n);print('고침',p)
    else: print('그대로',p)
def g(s):
    if 'w24-2027' in s: return s
    a='<h2>근거</h2>'
    assert s.count(a)==1
    add=('<h2 id="w24-2027">2027년부터 바뀌는 공제액</h2>'
    '<p>2027년 1월분부터 국민연금 요율이 9.5%→<b>10%</b>, 장기요양보험료가 건강보험료의 13.14%→<b>13.90%</b>(소득 대비 0.9994%)로 오릅니다. 건강보험 7.19%·고용보험 0.9%는 그대로입니다. 월 보수 300만 원이면 근로자 몫이 <b>299,840원</b>으로 한 달 8,320원 더 빠집니다.</p>'
    '<p class="tblh">표가 넓어요 — 옆으로 밀면 나머지 칸이 보여요 →</p>'
    '<div class="tbl"><table><thead><tr><th>월 보수(2027)</th><th>국민연금</th><th>건강보험</th><th>장기요양</th><th>고용보험</th><th>근로자 합계</th><th>사업주 부담</th></tr></thead><tbody>'
    '<tr><td>2,236,300원(2027 최저임금 월급)</td><td>111,800</td><td>80,390</td><td>11,170</td><td>20,120</td><td>223,480</td><td>223,480</td></tr>'
    '<tr><td>2,500,000원</td><td>125,000</td><td>89,870</td><td>12,490</td><td>22,500</td><td>249,860</td><td>249,860</td></tr>'
    '<tr><td>3,000,000원</td><td>150,000</td><td>107,850</td><td>14,990</td><td>27,000</td><td>299,840</td><td>299,840</td></tr>'
    '<tr><td>4,000,000원</td><td>200,000</td><td>143,800</td><td>19,980</td><td>36,000</td><td>399,780</td><td>399,780</td></tr>'
    '</tbody></table></div>'
    '<pre><code>국민연금(2027): =ROUNDDOWN(MIN(MAX(ROUNDDOWN(월보수,-3),410000),6590000)*10%/2,-1)\n'
    '장기요양(2027): =ROUNDDOWN(건강보험료*13.9%,-1)</code></pre>'
    '<p>기준소득월액 41만~659만 원은 2026년 7월~2027년 6월 값이라 2027년 7월에 다시 바뀝니다. 최저임금 월급은 시급 10,700원 × 209시간입니다. <a href="/calc/four-insurance/">4대보험 계산기</a>에서 2027년을 고르면 바로 계산됩니다.</p>\n')
    s=s.replace(a,add+a,1)
    old='장기요양 건강보험료의 13.14%, 실업급여 1.8%(노사 절반) — 보건복지부·국민연금공단·정책브리핑·고용노동부(확인 2026-12-10).'
    if old in s:
        s=s.replace(old,'장기요양 건강보험료의 13.14%, 실업급여 1.8%(노사 절반) — 보건복지부·국민연금공단·정책브리핑·고용노동부(확인 2026-12-10). 2027년 국민연금 10%(연금개혁 단계 인상)·건강보험 7.19% 동결(2026-09 건강보험정책심의위원회)·장기요양 13.90%(2026-10 장기요양위원회) — 보도 다시 확인 2026-12-22.')
    return s
rw('guide/four-insurance-calculation/index.html',g)
def a(s):
    old="장기요양: =ROUNDDOWN(건강보험료*13.14%,-1)   ← 2027년은 13.90%"
    if old not in s: return s
    s=s.replace("ROUNDDOWN(월보수,-3),410000),6590000)*연금요율/2,-1)\\n건강보험(근로자)","ROUNDDOWN(월보수,-3),410000),6590000)*'+Calc.INS[st.jy].np+'%/2,-1)\\n건강보험(근로자)",1)
    s=s.replace(old,"장기요양: =ROUNDDOWN(건강보험료*'+Calc.INS[st.jy].ltr+'%,-1)   ← '+st.jy+'년 요율",1)
    s=s.replace("고용보험(근로자): =ROUNDDOWN(월보수*0.9%,-1)';\n  const kr2","고용보험(근로자): =ROUNDDOWN(월보수*0.9%,-1)';/*w24*/\n  const kr2",1)
    return s
rw('app/index.html',a)
rw('calc/four-insurance/index.html',lambda s:s.replace('14,990원로','14,990원으로'))
rw('guide/four-insurance-calculation/index.html',lambda s:s.replace('<span class="badge">작성·확인 2026-12-10</span>','<span class="badge">작성 2026-12-10 · 2027 요율 반영 2026-12-22</span>'))
import re
rw('sitemap.xml',lambda s:re.sub(r'(four-insurance-calculation/</loc>\s*<lastmod>)[^<]*',r'\g<1>2026-12-22',s))
