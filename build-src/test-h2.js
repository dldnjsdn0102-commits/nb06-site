// test-h2/h3: 최근 쓴 계산기(localStorage) + 글자 로고. 사용: node test-h2.js (site를 localhost:8806에 띄운 상태)
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); let fail = 0; const ok = (c, m) => { if (!c) { fail++; console.log('FAIL', m); } else console.log('ok', m); };
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  const U = 'http://localhost:8806';
  // 1) 처음 방문: 홈에 칸 없음
  await p.goto(U + '/', { waitUntil: 'networkidle' });
  ok(await p.locator('#recent').isHidden(), '첫 방문 홈 최근 칸 숨김');
  ok(await p.locator('header .mark').count() === 0, '홈 모노그램 로고 0');
  ok((await p.locator('header .logo').innerText()).replace(/\s/g, '') === '셀러계산기', '글자 로고 텍스트');
  // 2) 계산기 4개 방문
  for (const s of ['margin', 'four-insurance', 'vat', 'roas']) { await p.goto(U + '/calc/' + s + '/', { waitUntil: 'networkidle' }); }
  const st = await p.evaluate(() => JSON.parse(localStorage.getItem('delocalc_recent')));
  ok(st.length === 4 && st[0].s === 'roas' && st[3].s === 'margin', '저장 순서 최신 위·최대 4 ' + st.map(x => x.s).join(','));
  ok(st.every(x => Object.keys(x).join() === 's,t'), '저장 값은 주소·이름뿐');
  // 계산기 페이지: 현재(roas) 빼고 3개
  const onCalc = await p.locator('#recent_list a').allInnerTexts();
  ok(onCalc.length === 3 && !onCalc.some(t => /ROAS/i.test(t)), '계산기 페이지 칩 3개(현재 제외) ' + onCalc.join('|'));
  await p.screenshot({ path: 'h2-calc-390.png' });
  // 3) 홈: 3개, 크기
  await p.goto(U + '/', { waitUntil: 'networkidle' });
  const chips = p.locator('#recent_list a'); ok(await chips.count() === 3, '홈 칩 3개');
  const m = await p.evaluate(() => { const r = [...document.querySelectorAll('#recent a,#recent button,#recent p,#recent b,header .logo')].map(e => { const b = e.getBoundingClientRect(), cs = getComputedStyle(e); return { h: b.height, fs: parseFloat(cs.fontSize), tag: e.tagName }; }); return { r, sw: document.documentElement.scrollWidth }; });
  ok(m.r.every(x => x.fs >= 16), '최근 칸·로고 글씨 16px 이상');
  ok(m.r.filter(x => x.tag === 'A' || x.tag === 'BUTTON').every(x => x.h >= 44), '칩·버튼 44px 이상');
  ok(m.sw <= 390, '가로 넘침 0');
  await p.screenshot({ path: 'h2-home-390.png' });
  await chips.first().click(); await p.waitForLoadState('networkidle'); ok(/\/calc\/roas\/$/.test(p.url()), '칩 누르면 그 계산기로 ' + p.url());
  // 4) 지우기
  await p.goto(U + '/', { waitUntil: 'networkidle' }); await p.click('#recent_clear');
  ok(await p.locator('#recent').isHidden(), '지우기 뒤 숨김');
  ok(await p.evaluate(() => localStorage.getItem('delocalc_recent')) === null, '지우기 뒤 저장 없음');
  // 5) 깨진 값·저장소 차단
  await p.evaluate(() => localStorage.setItem('delocalc_recent', '{bad'));
  await p.goto(U + '/', { waitUntil: 'networkidle' }); ok(await p.locator('#recent').isHidden(), '깨진 값이면 숨김(오류 없음)');
  const p2 = await ctx.newPage(); p2.on('pageerror', e => errs.push(e.message));
  await p2.addInitScript(() => { Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } }); });
  await p2.goto(U + '/calc/vat/', { waitUntil: 'networkidle' }); ok(await p2.locator('#recent').isHidden(), '저장소 차단이면 숨김');
  // 6) 개인정보 문구
  await p.goto(U + '/privacy/', { waitUntil: 'networkidle' }); ok((await p.locator('main').innerText()).includes('최근 쓴 계산기 목록'), '개인정보처리방침 문구');
  // 7) 1440 홈
  const p3 = await b.newPage({ viewport: { width: 1440, height: 900 } }); p3.on('pageerror', e => errs.push(e.message));
  await p3.goto(U + '/calc/margin/', { waitUntil: 'networkidle' }); await p3.goto(U + '/', { waitUntil: 'networkidle' });
  ok(await p3.evaluate(() => document.documentElement.scrollWidth) <= 1440, '1440 넘침 0'); await p3.screenshot({ path: 'h2-home-1440.png' });
  ok(errs.length === 0, 'pageerror 0 ' + errs.join(';'));
  console.log('fail', fail); await b.close(); process.exit(fail ? 1 : 0);
})();
