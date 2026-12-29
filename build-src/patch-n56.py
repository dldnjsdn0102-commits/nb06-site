#!/usr/bin/env python3
# NB06 patch-n56 (12/29, 카드 1236): 고용보험 실업급여 2027년 1.8%→2.0%(근로자·사업주 각 0.9%→1.0%) 반영.
# 근거: 2026-12-29 국무회의 고용노동부 소관 시행령 개정안 6건 의결(경향신문·뉴스1·헤럴드경제 12/29, 고용노동부 발표 인용, 2027-01-01 시행).
#       관보 공포·국가법령정보센터 본문은 12/29 18시대 확인 전 → 화면에 '국무회의 의결(공포 확인 전)'으로 표기.
# app: 4대보험 기준 연도에 따라 근로자 요율 기본값 0.9↔1.0 자동(손으로 바꾼 값은 유지), 2027-01-01 자동 전환 때 1.0,
#      일용직 고용보험 2027-01-01부터 1.0%(Calc.dwt 7번째 인자 er, 천분율 기본 9 — 기존 시험 그대로).
# 사용: python3 patch-n56.py <site_root> (멱등)
import sys, pathlib
root = pathlib.Path(sys.argv[1]); a = root/'app/index.html'; t = a.read_text(encoding='utf-8')
if '/*n56*/' in t: print('app already'); sys.exit()
def R(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80]); t = t.replace(old, new)
R('<span class="hint">현재 0.9% (2027년 인상은 법령 개정 전)</span>',
  '<span class="hint">2026년 0.9% · 2027년 1.0%(2026-12-29 국무회의 의결) — 기준 연도를 바꾸면 함께 바뀝니다</span>')
R('실업급여 1.8%(노사 절반, 근로자 0.9% — 2027년 1.0%로 인상 추진 중, 법령 개정 전)',
  '실업급여 2026년 1.8%·2027년 2.0%(노사 절반, 근로자 0.9%→1.0% — 2026-12-29 국무회의 시행령 개정안 의결, 2027-01-01 시행, 관보 공포 확인 전 · <a href="https://www.khan.co.kr/article/202612291246001/" target="_blank" rel="noopener">경향신문 12/29</a> · 확인일 2026-12-29)')
R('<span class="hint">일용직도 고용보험 근로자 몫 0.9%를 뗍니다</span>',
  '<span class="hint">일용직도 고용보험 근로자 몫을 뗍니다 — 2026년 0.9%, 2027-01-01부터 1.0%</span>')
R('<button aria-pressed="true" data-v="1">0.9% 뗌</button>','<button aria-pressed="true" data-v="1" id="dw_e1">0.9% 뗌</button>')
R(' · 고용보험 근로자 실업급여 0.9% · 출처 ',' · 고용보험 근로자 실업급여 2026년 0.9%·2027-01-01부터 1.0%(2026-12-29 국무회의 의결, 이 화면은 오늘 날짜 기준으로 적용) · 출처 ')
# 계산
R('dwt:function(a,days,mode,nt,emp,pay){var d=','dwt:function(a,days,mode,nt,emp,pay,er){er=er>0?er:9;var d=')
R('var ei=eo?F(tx*d*9/1000):0;','var ei=eo?F(tx*d*er/1000):0;')
R('Calc.dwt(N($(\'dw_a\').value),N($(\'dw_d\').value),st.dwm,N($(\'dw_n\').value),st.dwe,st.dwp);',
  'Calc.dwt(N($(\'dw_a\').value),N($(\'dw_d\').value),st.dwm,N($(\'dw_n\').value),st.dwe,st.dwp,DWER());')
R("row('고용보험 (근로자 0.9%)',won(dw.ei))","row('고용보험 (근로자 '+(DWER()/10).toFixed(1)+'%)',won(dw.ei))")
R("'고용보험: =ROUNDDOWN((일당-비과세)*일수*0.9%,-1)\\n'","'고용보험: =ROUNDDOWN((일당-비과세)*일수*'+(DWER()/10).toFixed(1)+'%,-1)\\n'")
# 엑셀 식이 근로자 요율 칸과 상관없이 0.9%로 고정돼 있던 것(관점 ⑤)
R("고용보험(근로자): =ROUNDDOWN(월보수*0.9%,-1)","고용보험(근로자): =ROUNDDOWN(월보수*'+N($('j_e').value)+'%,-1)")
# 기본값 자동
R("var oh=$('ov_h');if(oh&&oh.value==='10,320')oh.value='10,700';}",
  "var oh=$('ov_h');if(oh&&oh.value==='10,320')oh.value='10,700';var je=$('j_e');if(je&&je.value==='0.9')je.value='1.0';}"
  "/*n56*/function DWER(){return Date.now()>=Date.UTC(2026,11,31,15)?10:9}{var b1=$('dw_e1');if(b1)b1.textContent=(DWER()/10).toFixed(1)+'% 뗌';"
  "$('j_y').addEventListener('click',function(e){if(!e.target.closest('button'))return;var je=$('j_e'),v=je.value.trim();if(v==='0.9'||v==='1.0'||v==='1'){je.value=st.jy==='2027'?'1.0':'0.9';run()}})}")
a.write_text(t, encoding='utf-8'); print('app patched')
