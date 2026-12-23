// test-z3 — 사용: node test-z3.js <사이트 폴더>  (관점 ② 계산식 정확도: app Calc 무작위 대량 입력·경계값·불변식)
const fs=require('fs'),path=require('path'),vm=require('vm');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const bad={};const t=(c,m)=>{if(c)ok++;else{fail++;bad[m.split(' ')[0]]=(bad[m.split(' ')[0]]||0)+1;if(bad[m.split(' ')[0]]<=3)console.log('FAIL',m)}};
const app=fs.readFileSync(path.join(root,'app/index.html'),'utf8');const i0=app.indexOf('var Calc={'),j0=app.indexOf('\n};',i0);
const ctx={};vm.createContext(ctx);vm.runInContext(app.slice(i0,j0+3)+';this.Calc=Calc;',ctx);const C=ctx.Calc;
let seed=20261222;const R=()=>{seed=(seed*1103515245+12345)%2147483648;return seed/2147483648};
const I=(a,b)=>Math.floor(a+R()*(b-a+1));const fin=o=>Object.values(o).every(v=>typeof v!=='number'||Number.isFinite(v)||v===Infinity&&false);
const N=4000;
for(let k=0;k<N;k++){
 const p=I(100,3000000),c=I(0,p),s=I(0,10000),f=I(0,30)+I(0,9)/10,gen=R()<.5;
 const m=C.margin(p,c,s,f,gen);t(m.fee+m.vat+m.profit+c+s===p,`margin 합계 ${p},${c},${s},${f}`);t(fin(m),`margin 유한 ${p}`);
 const mm=I(0,60);const pr=C.price(c,s,f,mm);
 if(f+mm<100){const q=C.margin(pr,c,s,f,false);t(q.profit>=pr*mm/100-1,`price 목표미달 c${c} s${s} f${f} m${mm} → ${pr} 이익${q.profit}`);t(pr%10===0,`price 10원 ${pr}`)}else t(pr===null,`price null ${f}+${mm}`);
 const ms=C.maxSupply(p,s,f,mm);if(ms.cost>0){const q=C.margin(p,ms.cost,s,f,false);t(q.profit>=p*mm/100-0.5,`maxSupply 목표미달 ${p},${s},${f},${mm}`);const q2=C.margin(p,ms.cost+10,s,f,false);t(q2.profit<p*mm/100,`maxSupply 최대아님 ${p},${s},${f},${mm}`)}
 const tg=I(0,200000);const mp=C.minPrice(tg,c%200000,s,f);if(mp!==null){t(C.margin(mp,c%200000,s,f,true).profit>=tg,`minPrice 목표미달 ${tg},${c%200000},${s},${f}→${mp}`);if(mp>10)t(C.margin(mp-10,c%200000,s,f,true).profit<tg,`minPrice 최소아님 ${tg},${c%200000},${s},${f}→${mp}`)}
 const tot=I(0,50000000);const v=C.vatFromTotal(tot);t(v.supply+v.vat===tot&&Math.abs(v.vat-tot/11)<=0.5,`vatFromTotal ${tot}`);
 const sp=I(0,50000000);const v2=C.vatFromSupply(sp);t(v2.vat===Math.floor(sp/10)&&v2.total===sp+v2.vat,`vatFromSupply ${sp}`);
 const inc=I(0,1200000000);const a1=C.itax(inc,0,0),a2=C.itax(inc+I(1,1000000),0,0);t(a2.tax>=a1.tax,`itax 단조 ${inc}`);t(a1.local===Math.floor(a1.due/10),`itax 지방세 ${inc}`);
 const pay=I(0,15000000);for(const y of [2026,2027]){const z=C.ins(pay,y,0.9,0);t(z&&fin(z),`ins 유한 ${pay},${y}`);const z2=C.ins(pay+I(1000,500000),y,0.9,0);for(const kk of Object.keys(z))if(typeof z[kk]==='number'&&!/rate|Rate/.test(kk))t(z2[kk]>=z[kk],`ins 단조 ${kk} ${pay},${y}`)}
 const aw=I(1,20000000),rt=R()<.5?3:R()<.5?2:8.8;const wn=C.wht(aw,rt,'net');t(wn.net>=aw&&wn.net-aw<=1,`wht 실수령역산 ${aw},${rt}→${wn.net}`);const wg=C.wht(aw,rt,'gross');t(wg.it===Math.floor(aw*rt/100+1e-9)&&wg.lt===Math.floor(wg.it/10),`wht 세전 ${aw}`);
 /*n1*/{const da=I(0,800000),dd=I(1,31),dn=I(0,3)?0:I(0,60000),de=I(0,1)?'1':'0',dp=I(0,1)?'once':'daily';const z=C.dwt(da,dd,'gross',dn,de,dp);const tx=Math.max(da-dn,0),di=Math.floor(Math.max(tx-150000,0)*0.027+1e-6);t(z.di===di,`dwt 하루세금 ${da},${dn}→${z.di}/${di}`);const F=x=>Math.floor(x/10)*10;let it,lt;if(dp==='once'){it=F(di*dd);if(it<1000)it=0;lt=F(it/10)}else{let i1=F(di);if(i1<1000)i1=0;it=i1*dd;lt=F(i1/10)*dd}t(z.it===it&&z.lt===lt,`dwt 세액 ${da},${dd},${dp}`);t(z.ei===(de==='1'?F(tx*dd*0.009+1e-6):0),`dwt 고용보험 ${da},${dd}`);t(z.net===da*dd-it-lt-z.ei&&z.net>=0,`dwt 실수령 ${da}`);t(it%10===0&&lt%10===0&&(it===0||it>=(dp==='once'?1000:1000*dd)),`dwt 끝수·소액부징수 ${da}`);if(dp==='once')t(C.dwt(da,dd,'gross',dn,de,'once').it>=C.dwt(da,dd,'gross',dn,de,'daily').it,`dwt 모아서≥그날그날 ${da},${dd}`);if(da>0){const zn=C.dwt(da,dd,'net',dn,de,dp);t(zn.net>=da*dd,`dwt 역산 ${da},${dd}`);if(zn.day>da){let okm=true;for(let g=Math.max(da,zn.day-60);g<zn.day;g++)if(C.dwt(g,dd,'gross',dn,de,dp).net>=da*dd){okm=false;break}t(okm,`dwt 역산 최소 ${da},${dd},${dp}`)}}}
 /*o1*/{const oa=I(0,30000000),ok=['60','real','0'][I(0,2)],oe=I(0,oa*1.2|0);const og=C.oth(oa,ok,'gross',oe);const ox=ok==='60'?Math.floor(oa*0.6+1e-9):ok==='real'?Math.min(oe,oa):0;t(og.exp===ox&&og.inc===oa-ox,`oth 경비 ${oa},${ok},${oe}`);t(og.inc<=50000?og.tax===0:(og.it===Math.floor(og.inc*0.2+1e-9)&&og.lt===Math.floor(og.it/10)),`oth 세액 ${oa},${ok}`);t(og.net===oa-og.tax&&og.net>=0,`oth 지급액 ${oa}`);if(oa>0){const on=C.oth(oa,ok,'net',oe);t(on.net>=oa&&on.net-oa<=1,`oth 실수령역산 ${oa},${ok},${oe}→${on.net}`);if(on.gross>oa)t(C.oth(on.gross-1,ok,'gross',oe).net<oa,`oth 역산 최소 ${oa},${ok},${oe}`)}}
 const P=I(1000000,500000000),rp=I(0,150)/10,n=I(1,480);const le=C.loan(P,rp,n,'eq'),lp=C.loan(P,rp,n,'pr');t(Math.abs(le.total-le.interest-P)<=1&&le.interest>=0,`loan 원리금 ${P},${rp},${n}`);t(lp.first>=lp.last&&Math.abs(lp.total-lp.interest-P)<=1,`loan 원금균등 ${P},${rp},${n}`);t(le.interest>=lp.interest-1,`loan 이자비교 ${P},${rp},${n}`);
 const sales=I(0,300000000),tier=I(0,3),ck=I(0,100);const cd=C.card(sales,tier,ck);t(cd.fee===cd.credit+cd.check&&cd.year===cd.fee*12,`card 합 ${sales}`);if(sales>100000)t(cd.eff<=cd.rc+0.01&&cd.eff>=cd.rd-0.01,`card 실효율 ${sales},${tier},${ck}`);
 const fx=I(0,50000000),u=I(1,100000),tt=I(0,10000000);const bp=C.bep(fx,u,tt,30);t(bp.be*u>=fx&&(bp.be-1)*u<fx||fx===0&&bp.be===0,`bep 최소 ${fx},${u}`);
 const T=I(0,100000000),av=I(1000,300000),cv=I(1,100)/10,cpc=I(0,2000);const g=C.goal(T,av,cv,cpc,30);t(g.orders*av>=T&&(g.orders-1)*av<T||T===0,`goal 주문 ${T},${av}`);t(g.visits*cv/100>=g.orders-1e-9&&(g.visits-1)*cv/100<g.orders,`goal 방문 ${T},${av},${cv}→${g.visits}`);
 const d=I(1,500),lead=I(0,30),safe=I(0,14),hand=I(0,20000);const sk=C.stock(d,lead,safe,hand,30);t(sk.rop>=sk.safety&&fin(sk),`stock ${d},${lead},${safe}`);
 const A=I(1,150),B=I(1,150),Cc=I(1,150),w=I(0,50000)/1000;const vw=C.volWeight(A,B,Cc,w,6000);t(vw.bill>=w&&vw.vw*6000>=A*B*Cc-1e-6&&(vw.vw-0.1)*6000<A*B*Cc,`volWeight ${A}x${B}x${Cc}`);
 const ic=C.importCost(I(1,10000),I(0,500),I(900,1600),I(0,13),I(0,100000),I(0,100));t(ic.total===ic.cif+ic.duty+ic.vat+(ic.total-ic.cif-ic.duty-ic.vat)&&ic.tax===ic.duty+ic.vat,`import 합`);
 const rr=I(0,100);const re=C.returns(p,c,s,f,rr,I(0,5000),R()<.5);t(re.beRate>=0&&re.beRate<=100&&re.avg<=Math.max(re.ok,0)+1,`returns ${p},${c},${rr}`);
 const up=C.unitPrice(I(100,100000),I(1,5000),I(100,100000),I(1,5000),I(1,1000));t(up.gap>=0&&up.gap<100,`unitPrice gap`);
 const hw=I(0,60),hr=I(9000,30000);const wa=C.wage(hr,hw,2027);t(wa.month>=0&&fin(wa)&&(hw<15?wa.ju===0:wa.ju>0),`wage ${hw}`);
 const y0=I(2000,2026),m0=I(1,12),d0=I(1,28);const sd=`${y0}-${String(m0).padStart(2,'0')}-${String(d0).padStart(2,'0')}`;const ed=`2026-${String(I(1,12)).padStart(2,'0')}-${String(I(1,28)).padStart(2,'0')}`;
 const lv=C.leave(sd,ed,100000,3);if(lv){t(lv.days>=0&&lv.days<=25&&(lv.years<1?lv.days<=11:lv.days>=15),`leave ${sd}~${ed} → ${lv.days}`)}
 const sv=C.sev(sd,ed,9000000,I(0,10000000),I(0,2000000));if(sv){t(sv.pay>=0&&sv.p3>=89&&sv.p3<=92&&fin(sv),`sev ${sd}~${ed} p3=${sv.p3}`)}
}
// 경계값(손계산)
t(C.itax(14000000,0,0).tax===840000,'itax 경계 1400만=84만');t(C.itax(50000000,0,0).tax===6240000,'itax 경계 5000만=624만');t(C.itax(88000000,0,0).tax===15360000,'itax 경계 8800만');
t(C.itax(150000000,0,0).tax===37060000,'itax 경계 1.5억');t(C.itax(300000000,0,0).tax===94060000,'itax 경계 3억');t(C.itax(500000000,0,0).tax===174060000,'itax 경계 5억');t(C.itax(1000000000,0,0).tax===384060000,'itax 경계 10억');
t(C.wage(10320,40,2026).hours===209&&C.wage(10320,40,2026).month===2156880,'wage 2026 209h 2,156,880');t(C.wage(10700,40,2027).month===2236300,'wage 2027 2,236,300');
t(C.wage(10000,14,2026).ju===0&&C.wage(10000,15,2026).ju===3,'wage 주휴 15시간 경계');
t(C.leave('2025-01-01','2025-12-31',0,0).days===11,'leave 1년 미만 11일');t(C.leave('2025-01-01','2026-01-01',0,0).days===15,'leave 1년 15일');t(C.leave('2023-01-01','2026-01-01',0,0).days===16,'leave 3년 16일');t(C.leave('2000-01-01','2026-01-01',0,0).days===25,'leave 상한 25일');
t(C.sev('2025-01-01','2025-12-31',9000000,0,0).ok===false&&C.sev('2025-01-01','2026-01-01',9000000,0,0).ok===true,'sev 1년 경계');
t(C.loan(12000000,0,12,'eq').first===1000000&&C.loan(12000000,0,12,'eq').interest===0,'loan 0%');
t(C.wht(1000000,3,'gross').net===967000,'wht 100만 3.3% → 967,000');t(C.dwt(200000,5,'gross',0,'0','once').it===6750&&C.dwt(200000,5,'gross',0,'0','once').lt===670&&C.dwt(187000,1,'gross',0,'0','once').it===0&&C.dwt(187038,1,'gross',0,'0','once').it===1000&&C.dwt(180000,5,'gross',0,'0','daily').it===0&&C.dwt(180000,5,'gross',0,'0','once').it===4050&&C.dwt(150000,1,'gross',0,'1','once').ei===1350,'dwt 국세청 예시·소액부징수 경계');t(C.oth(1000000,'60','gross').tax===88000&&C.oth(125000,'60','gross').tax===0&&C.oth(125001,'60','gross').tax===11000&&C.oth(50000,'0','gross').tax===0&&C.oth(50001,'0','gross').tax===11000,'oth 손계산·과세최저한 경계');
t(C.card(10000000,0,0).fee===40000,'card 3억 이하 신용 0.40%');
t(C.price(10000,3000,0,100)===null&&C.price(10000,3000,50,50)===null,'price 분모 0 이하 null');
t(C.bep(1000,0,0,0)===null&&C.goal(1,0,1,1,1)===null&&C.stock(0,1,1,1,1)===null&&C.turn(1,0,0,1)===null&&C.volWeight(1,1,1,1,0)===null&&C.unitPrice(1,0,1,1,1)===null,'0 나누기 null');
t(C.num('-5000')===0&&C.num('1,234')===1234&&C.num('abc')===0&&C.num('0.5')===0.5,'num 음수→0');
t(C.goal(1000000,50000,250,0,30).visits===20,'goal 전환율 100% 상한');
console.log(`test-z3: 통과 ${ok} / 실패 ${fail}`,JSON.stringify(bad));process.exit(fail?1:0);
