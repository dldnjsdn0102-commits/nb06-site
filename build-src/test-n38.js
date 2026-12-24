// node test-n38.js <baseURL> — n38 관점 ⑦: sitemap lastmod가 '본문이 바뀐 날'보다 낡지 않음(patch-n38 --check),
// 목록의 모든 주소 200·noindex 아님·canonical 일치, lastmod 형식·오늘(KST) 이후 아님, Article dateModified보다 이르지 않음, 중복 0
const {execFileSync}=require('child_process');const path=require('path');
const B=process.argv[2]||'http://localhost:8806';const ROOT=path.join(__dirname,'..');
(async()=>{let pass=0,fail=0;const ok=(c,m)=>{if(c)pass++;else{fail++;console.log('FAIL',m)}};
let chk=0;try{execFileSync('python3',[path.join(__dirname,'patch-n38.py'),ROOT,'--check'],{stdio:'pipe'})}catch(e){chk=e.status;console.log(String(e.stdout).slice(-600))}
ok(chk===0,'patch-n38 --check 낡은 lastmod 있음');
const sm=await (await fetch(B+'/sitemap.xml')).text();
const ent=[...sm.matchAll(/<url><loc>([^<]+)<\/loc><lastmod>([^<]+)<\/lastmod><\/url>/g)].map(m=>[m[1],m[2]]);
ok(ent.length>=120,'sitemap 개수 '+ent.length);ok(ent.length===(sm.match(/<url>/g)||[]).length,'lastmod 없는 url');
const today=new Date(Date.now()+9*3600e3).toISOString().slice(0,10);const seen=new Set();
for(const [loc,lm] of ent){ok(!seen.has(loc),'중복 '+loc);seen.add(loc);
 ok(/^\d{4}-\d{2}-\d{2}$/.test(lm)&&lm<=today&&lm>='2026-12-01','lastmod 형식/미래 '+loc+' '+lm);
 const r=await fetch(B+loc.replace('https://delocalc.com',''));ok(r.status===200,'200 '+loc+' '+r.status);const h=await r.text();
 ok(!/<meta name="robots"[^>]*noindex/.test(h),'noindex인데 sitemap '+loc);
 const c=(h.match(/<link rel="canonical" href="([^"]+)"/)||[])[1];ok(c===loc,'canonical '+loc+' '+c);
 const dm=(h.match(/"dateModified":"(\d{4}-\d{2}-\d{2})/)||[])[1];if(dm)ok(lm>=dm,'lastmod<dateModified '+loc+' '+lm+'<'+dm);}
console.log('n38 '+pass+'/'+(pass+fail));process.exit(fail?1:0)})();
