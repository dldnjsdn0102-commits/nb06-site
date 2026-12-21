# patch-z4 — 관점 ⑪(처음 쓰는 사람 시나리오)에서 찾은 문제: 홈 '계산기 찾기'에 '쿠팡 수수료'처럼 두 낱말 이상 넣으면
# 띄어쓰기를 지운 한 덩어리('쿠팡수수료')로 찾아서 결과 0개. → 낱말별로 나눠 모두 맞는 계산기 우선, 없으면 가장 많이 맞는 계산기.
# '계산기·계산·구하기·방법·공식' 같은 말과 낱말 끝 '계산기/계산'은 빼고 찾는다. index.html 과 patch-q2.py(빌드 원본) 둘 다 고침. 여러 번 돌려도 같은 결과.
import sys,os
root=sys.argv[1] if len(sys.argv)>1 else '.'
OLD_RUN="function run(){var q=n(i.value);x.hidden=!i.value;var hit=0;\ncards.forEach(function(a){var ok=!q||a._k.indexOf(q)>=0;a.classList.toggle('q2hide',!ok);if(ok)hit++});"
NEW_RUN=("var STOP={'계산기':1,'계산':1,'계산법':1,'계산하기':1,'구하기':1,'구하는법':1,'방법':1,'공식':1,'얼마':1};\n"
"function toks(v){var out=[];(v||'').toLowerCase().split(/[\\s,·/]+/).forEach(function(w){w=n(w);if(!w||STOP[w])return;var w2=w.replace(/(계산기|계산하기|계산법|계산)$/,'');out.push(w2||w)});return out}\n"
"function run(){var raw=n(i.value),T=toks(i.value),q=raw;x.hidden=!i.value;var hit=0;\n"
"var sc=cards.map(function(a){if(!T.length)return raw?(a._k.indexOf(raw)>=0||/^(계산기|계산)$/.test(raw)?99:0):99;var k=0;T.forEach(function(t){if(a._k.indexOf(t)>=0)k++});if(raw&&a._k.indexOf(raw)>=0)k=Math.max(k,T.length);return k});\n"
"var best=Math.max.apply(null,sc.concat([0]));if(!T.length&&!raw)best=99;\n"
"cards.forEach(function(a,j){var ok=!raw||(best>0&&sc[j]===best);a.classList.toggle('q2hide',!ok);if(ok)hit++});")
AL_OLD="'/calc/loan-payment/':'대출 이자 상환 원리금'};"
AL_NEW="'/calc/loan-payment/':'대출 이자 상환 원리금','/calc/unit-price/':'용량 그램 가성비','/calc/break-even/':'bep 고정비'};"
AL2_OLD="'/calc/four-insurance/':'국민연금 건강보험 고용보험 산재 장기요양 사대보험'"
AL2_NEW="'/calc/four-insurance/':'국민연금 건강보험 고용보험 산재 장기요양 사대보험 실수령 인건비 공제'"
n=0
for f in [os.path.join(root,'index.html'),os.path.join(root,'build-src','patch-q2.py')]:
    s=open(f,encoding='utf-8').read();o=s
    if 'function toks(v)' not in s:
        assert OLD_RUN in s,f+' run 원문 없음';s=s.replace(OLD_RUN,NEW_RUN)
    if AL_NEW not in s and AL_OLD in s:s=s.replace(AL_OLD,AL_NEW)
    if AL2_NEW not in s and AL2_OLD in s:s=s.replace(AL2_OLD,AL2_NEW)
    if s!=o:open(f,'w',encoding='utf-8').write(s);n+=1
print('patch-z4: 고친 파일',n)
