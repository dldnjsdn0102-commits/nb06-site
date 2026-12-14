const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();let fail=0,cnt=0;
const fs=require('fs');const pages=fs.readdirSync('site/calc').filter(x=>fs.existsSync('site/calc/'+x+'/index.html'));
for(const vw of [390,1440]){const p=await b.newPage({viewport:{width:vw,height:844}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
for(const pg of pages){await p.goto('http://localhost:8806/calc/'+pg+'/',{waitUntil:'networkidle'});await p.waitForTimeout(400);
const r=await p.evaluate(()=>{const f=document.querySelector('iframe.calc');const d=f.contentDocument;const inner=d.documentElement.scrollHeight;const vis=d.defaultView.innerHeight;
return {ifh:f.offsetHeight,inner,vis,innerScroll:inner-vis,sw:document.documentElement.scrollWidth,dock:getComputedStyle(d.querySelector('.dock')).display};});
cnt++;const bad=r.innerScroll>4||r.sw>vw||r.ifh<400;if(bad){fail++;console.log('FAIL',vw,pg,JSON.stringify(r));}}
console.log(vw,'pageerror',errs.length);if(errs.length)fail++;await p.close();}
// 4대보험 값 + 입력 변경 시 높이 반응
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});await p.goto('http://localhost:8806/calc/four-insurance/',{waitUntil:'networkidle'});await p.waitForTimeout(500);
const f=p.frameLocator('iframe.calc');const txt=await f.locator('body').innerText();console.log('291,520 present',txt.includes('291,520'));if(!txt.includes('291,520'))fail++;
await p.screenshot({path:'h1-4ins-390.png',fullPage:true});
await p.mouse.wheel(0,600);await p.waitForTimeout(600);await p.screenshot({path:'h1-4ins-scroll.png'});
console.log('checked',cnt,'fail',fail);await b.close();process.exit(fail?1:0);})();
