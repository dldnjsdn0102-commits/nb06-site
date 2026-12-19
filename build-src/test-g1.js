// node test-g1.js — localhost:8806(site) 홈: 그림 1·아이콘 5 로드, 390 그림 높이 ≤200, 넘침 0, 16px 미만 0, 44px 미만 링크/버튼 0, pageerror 0
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();let fail=0,n=0;const ok=(c,m)=>{n++;if(!c){fail++;console.log('FAIL',m)}};
for(const w of [390,360,1280]){const p=await b.newPage({viewport:{width:w,height:844}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route('**/*',r=>r.request().url().startsWith('http://localhost:8806')?r.continue():r.abort());
 await p.goto('http://localhost:8806/',{waitUntil:'load'});await p.waitForTimeout(500);
 const r=await p.evaluate(()=>{const imgs=[...document.querySelectorAll('.g1hero img,.g1ic')];const hero=document.querySelector('.g1hero img').getBoundingClientRect();
  const small=[...document.querySelectorAll('main *')].filter(e=>e.childNodes.length&&[...e.childNodes].some(c=>c.nodeType===3&&c.textContent.trim())&&e.offsetParent&&parseFloat(getComputedStyle(e).fontSize)<16).length;
  const tiny=[...document.querySelectorAll('main a,main button')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<44&&!e.closest('p,li')).length;
  return {cnt:imgs.length,loaded:imgs.filter(i=>i.complete&&i.naturalWidth>0).length,heroH:hero.height,heroTop:hero.top,ov:document.documentElement.scrollWidth-document.documentElement.clientWidth,small,tiny,icon:document.querySelector('.g1ic').getBoundingClientRect().width}});
 ok(r.cnt===6&&r.loaded===6,w+' imgs '+r.loaded+'/'+r.cnt);ok(w>600||r.heroH<=200,w+' hero h '+r.heroH);ok(r.ov<=0,w+' overflow '+r.ov);ok(r.small===0,w+' <16px '+r.small);ok(r.tiny===0,w+' <44px '+r.tiny);ok(r.icon===48,w+' icon '+r.icon);
 ok(errs.length===0,w+' pageerror '+errs);console.log(w,JSON.stringify(r));
 await p.screenshot({path:`g1-home-${w}.png`});await p.close()}
console.log(`test-g1 ${n-fail}/${n}`);await b.close();process.exit(fail?1:0)})();
