// NB06 공개 배포 묶음 준비 v0.3 (12/11 애드센스 메타·ads.txt 필수 검사) / v0.2 (12/10 23:40) — 사용: node deploy-prep.js <dist> <시제품 index.html> <도메인(예 delocalc.com)>
// site-build.js 결과(dist)에 ① 계산기 본체 /app/index.html 복사 ② GitHub Pages용 CNAME·.nojekyll
// ③ 내부 링크·iframe 대상 존재 검사 ④ 남은 자리표시({사이트명} 등) 검사 ⑤ (v0.2) noindex 금지·빈 광고 상자 노출 금지,
//    환경변수 SITE_NAVER가 있으면 홈에 네이버 소유확인 메타태그 필수 — 하나라도 실패하면 exit 1(배포 금지)
const fs = require('fs'), path = require('path');
const [dist, app, domain] = process.argv.slice(2);
if (!dist || !app) { console.error('usage: node deploy-prep.js <dist> <app index.html> [domain]'); process.exit(2); }
const errs = [];
fs.mkdirSync(path.join(dist, 'app'), { recursive: true });
fs.copyFileSync(app, path.join(dist, 'app', 'index.html'));
fs.writeFileSync(path.join(dist, '.nojekyll'), '');
if (domain) fs.writeFileSync(path.join(dist, 'CNAME'), domain.replace(/^https?:\/\//, '').replace(/\/$/, '') + '\n');
else errs.push('도메인 없음 — CNAME 못 만듦');
const files = [];
(function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); fs.statSync(p).isDirectory() ? walk(p) : files.push(p); } })(dist);
const exists = u => {
  const clean = u.split('#')[0].split('?')[0];
  if (!clean.startsWith('/')) return true;
  const p = path.join(dist, clean);
  return fs.existsSync(clean.endsWith('/') ? path.join(p, 'index.html') : p);
};
let pages = 0, links = 0;
for (const f of files.filter(f => f.endsWith('.html'))) {
  pages++;
  const rel = path.relative(dist, f);
  const h = fs.readFileSync(f, 'utf8');
  for (const m of h.matchAll(/(?:href|src)="([^"]+)"/g)) {
    const u = m[1].replace(/&amp;/g, '&');
    if (/^(https?:|mailto:)/.test(u)) continue;
    links++;
    if (!exists(u)) errs.push(`${rel} → 없는 주소 ${u}`);
  }
  for (const ph of ['{사이트명}', '{연락 메일}', '{공개일}', '{호스팅 업체}', 'example.invalid'])
    if (h.includes(ph)) errs.push(`${rel} → 자리표시 남음 ${ph}`);
  if (/privacy|404/.test(f) && /pagead2|adsbygoogle/.test(h)) errs.push(`${rel} → 광고 금지 페이지에 광고 태그`);
  if (/<meta[^>]+name="robots"[^>]+noindex/i.test(h) && !rel.startsWith('app')) errs.push(`${rel} → noindex 남음`);
  if (/class="ad"/.test(h)) errs.push(`${rel} → 빈 광고 자리 상자가 공개판에 보임(SITE_ADSLOT_PREVIEW 끄기)`);
}
const home = path.join(dist, 'index.html');
if (process.env.SITE_NAVER && !(fs.existsSync(home) && fs.readFileSync(home, 'utf8').includes(`naver-site-verification" content="${process.env.SITE_NAVER}"`)))
  errs.push('index.html → 네이버 소유확인 메타태그 없음');
// v0.3: 애드센스 소유확인(pub-7532739559523852, 12/11 확정) — SITE_ADSENSE가 비어도 기본값으로 검사. 빠지면 소유 확인이 깨지므로 배포 금지
const ADS = process.env.SITE_ADSENSE || 'pub-7532739559523852';
if (!(fs.existsSync(home) && fs.readFileSync(home, 'utf8').includes(`<meta name="google-adsense-account" content="ca-${ADS}">`)))
  errs.push('index.html → 애드센스 소유확인 메타태그 없음(SITE_ADSENSE)');
const adsTxt = path.join(dist, 'ads.txt');
if (!(fs.existsSync(adsTxt) && fs.readFileSync(adsTxt, 'utf8').trim() === `google.com, ${ADS}, DIRECT, f08c47fec0942fa0`))
  errs.push('ads.txt → 없거나 내용 다름');
for (const t of ['sitemap.xml', 'robots.txt'])
  if (fs.existsSync(path.join(dist, t)) && fs.readFileSync(path.join(dist, t), 'utf8').includes('example.invalid')) errs.push(`${t} → 도메인 자리표시`);
console.log(JSON.stringify({ pages, links, files: files.length, errors: errs.length }));
errs.slice(0, 30).forEach(e => console.log(' ✗ ' + e));
process.exit(errs.length ? 1 : 0);
