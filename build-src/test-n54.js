// test-n54 — 사용: node test-n54.js <사이트 폴더>  (patch-n54: 가산세 계산기 쪽 '기한후신고' 검색어, 멱등, 화면 390·1280)
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path'),cp=require('child_process');
const root=path.resolve(process.argv[2]);let fail=0,ok=0;const t=(c,m)=>{c?ok++:(fail++,console.log('FAIL',m))};
const f=path.join(root,'calc/late-filing-penalty/index.html');const s=fs.readFileSync(f,'utf8');
t((s.match(/기한후신고/g)||[]).length===4,'기한후신고 4회');
t(/<meta name="description" content="부가세·종합소득세 기한후신고 가산세 계산\./.test(s),'meta 설명');
t(/<p class="lead">부가세·종합소득세 신고 기한을 놓쳐 기한후신고할 때/.test(s),'lead');
t(s.includes('<h1>기한 후 신고 가산세 계산기</h1>')&&s.includes('<title>기한 후 신고 가산세 계산기 | 셀러 계산기</title>'),'제목·h1 그대로(조문 표기)');
const d=/<meta name="description" content="([^"]*)"/.exec(s)[1];t(d.length>=50&&d.length<=160,'설명 길이 '+d.length);
for(const m of s.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)){try{JSON.parse(m[1]);ok++}catch(e){t(0,'jsonld '+e)}}
const again=cp.execFileSync('python3',[path.join(__dirname,'patch-n54.py'),root]).toString();t(/바뀐 곳 0/.test(again),'멱등 '+again.trim());
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);let x=path.join(root,p);if(fs.existsSync(x)&&fs.statSync(x).isDirectory())x=path.join(x,'index.html');if(!fs.existsSync(x)){r.writeHead(404);return r.end()}const e=path.extname(x);r.writeHead(200,{'Content-Type':{'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml'}[e]||'application/octet-stream'});fs.createReadStream(x).pipe(r)}).listen(8861);
(async()=>{const b=await chromium.launch();const errs=[];
 for(const w of [390,1280]){const q=await b.newPage({viewport:{width:w,height:844}});q.on('pageerror',e=>errs.push(e.message));await q.goto('http://localhost:8861/calc/late-filing-penalty/');await q.waitForTimeout(600);
  const ov=await q.evaluate(()=>document.documentElement.scrollWidth-innerWidth);t(ov<=0,w+' 넘침 '+ov);
  const lead=await q.evaluate(()=>document.querySelector('.lead').getBoundingClientRect().height);t(lead>0,'lead 보임');
  await q.screenshot({path:'/tmp/claude-0/-home-claude/7a7255dc-f239-5740-ae6c-af66f65e9986/scratchpad/n54-'+w+'.png'});}
 t(errs.length===0,'pageerror '+errs.join('|'));await b.close();srv.close();console.log(`test-n54 ${ok}/${fail}`);process.exit(fail?1:0)})();
