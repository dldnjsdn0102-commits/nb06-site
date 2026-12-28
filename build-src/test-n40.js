// node test-n40.js <baseURL> — n40 관점 ④: 작은 폰(320·360·390)에서 계산기 칸 숫자가 잘리지 않음
// ① 계산기 33개 기본값 + 금액 칸 12,345,678·% 칸 12.5를 넣었을 때 금액 칸 글자가 칸 안에 다 들어감(개수·cm 칸 제외)
// ② 칸 글자 16px 이상(아이폰 확대 방지) ③ 1280에서 기본값이면 칸 글자·배치 그대로 ④ pageerror 0
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const B=process.argv[2]||'http://localhost:8806';
const calcs=fs.readdirSync(path.join(__dirname,'..','calc')).filter(x=>!x.includes('.'));
(async()=>{const br=await chromium.launch();let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};let errs=0;
for(const w of [320,360,390,1280]){for(const c of calcs){const pg=await br.newPage({viewport:{width:w,height:800}});pg.on('pageerror',e=>{errs++;console.log('pageerror',c,String(e).slice(0,80))});
 await pg.goto(B+'/calc/'+c+'/');await pg.waitForTimeout(600);const fr=pg.frames().find(f=>/app\//.test(f.url()));if(!fr){ok(false,c+' frame');await pg.close();continue}
 const chk=()=>fr.evaluate(()=>{const cv=document.createElement('canvas').getContext('2d');const bad=[];let small=0,styled=0;
  for(const i of document.querySelectorAll('.calc.on input')){const r=i.getBoundingClientRect();if(!r.width||/date|time|checkbox|radio/.test(i.type))continue;const cs=getComputedStyle(i);
   if(parseFloat(cs.fontSize)<16)small++;if(i.style.fontSize||i.style.paddingLeft)styled++;
   if(i.closest('.pair,.tri')&&!i.closest('.f.h'))continue;
   cv.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;const tw=cv.measureText(i.value).width,av=i.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);if(tw>av+1)bad.push(i.id+' "'+i.value+'" '+Math.round(tw)+'>'+Math.round(av))}
  return {bad,small,styled,n40:document.querySelectorAll('.n40w').length}});
 let r=await chk();ok(r.bad.length===0,w+' '+c+' 기본값 잘림 '+r.bad.join(','));ok(r.small===0,w+' '+c+' 16px 미만 '+r.small);
 if(w===1280)ok(r.styled===0&&r.n40===0,w+' '+c+' PC 기본값 그대로');
 if(w<1000){await fr.evaluate(async()=>{for(const i of document.querySelectorAll('.calc.on input')){const r=i.getBoundingClientRect();if(!r.width||/date|time|checkbox|radio/.test(i.type)||i.closest('.pair,.tri')&&!i.closest('.f.h'))continue;
   const lab=((i.closest('.f')||i.parentElement).textContent||'');i.focus();i.value=/%|율|개월|일$|시간|개수|수 \(|명/.test(lab)?'12.5':'12,345,678';i.dispatchEvent(new Event('input',{bubbles:true}));i.blur()}
   await new Promise(r=>setTimeout(r,250))});
  r=await chk();ok(r.bad.length===0,w+' '+c+' 큰 금액 잘림 '+r.bad.join(','));ok(r.small===0,w+' '+c+' 큰 금액 16px 미만');}
 await pg.close()}}
ok(errs===0,'pageerror '+errs);console.log('n40 '+pass+'/'+(pass+fail));await br.close();process.exit(fail?1:0)})();
