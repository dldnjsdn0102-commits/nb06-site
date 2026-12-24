#!/usr/bin/env python3
"""n38: 관점 ⑦ 검색 — sitemap.xml lastmod를 '본문이 실제로 바뀐 날'(한국 시간)에 맞춘다.

규칙(구글 안내: 본문·구조화 데이터·링크 변경은 의미 있는 변경, 바닥글 같은 공통 틀은 아님):
- 쪽마다 git 기록을 거슬러 올라가며 <main> 안 글자(script·style·footer 제외) + <title> + 설명문이
  바뀐 마지막 커밋의 날짜(KST)를 찾는다.
- lastmod = max(지금 값, 그 날짜). 더 최근 값은 절대 낮추지 않는다(patch-a1의 '더 최근 값 유지'와 같은 방향).
- 다시 돌리면 바뀐 줄 0(멱등). git 기록이 없는 쪽(새 파일)은 오늘 날짜(KST).
사용: python3 build-src/patch-n38.py [저장소 경로]   (--check 면 고치지 않고 낡은 줄 수만 출력, 낡으면 종료코드 1)
"""
import re, subprocess, sys, os, html, datetime
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = args[0] if args else '.'
CHECK = '--check' in sys.argv
KST = datetime.timezone(datetime.timedelta(hours=9))

def git(*a):
    return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True).stdout

def key(h):
    m = re.search(r'<main[\s\S]*?</main>', h)
    body = m.group(0) if m else h
    body = re.sub(r'<(script|style|footer)[\s\S]*?</\1>', ' ', body)
    body = html.unescape(re.sub(r'<[^>]+>', ' ', body))
    t = re.search(r'<title>([\s\S]*?)</title>', h)
    d = re.search(r'<meta name="description" content="([^"]*)"', h)
    return re.sub(r'\s+', ' ', body).strip() + '|' + (t.group(1) if t else '') + '|' + (d.group(1) if d else '')

def kst_day(ts):
    return datetime.datetime.fromtimestamp(int(ts), KST).strftime('%Y-%m-%d')

def last_significant(f):
    path = os.path.join(ROOT, f)
    cur = key(open(path, encoding='utf-8').read())
    log = [l.split() for l in git('log', '--format=%H %ct', '--', f).splitlines() if l.strip()]
    today = datetime.datetime.now(KST).strftime('%Y-%m-%d')
    if not log:
        return today
    # 작업 트리가 마지막 커밋과 다르면(아직 커밋 전 변경) 오늘
    head_txt = git('show', f'{log[0][0]}:{f}')
    if key(head_txt) != cur:
        return today
    prev = cur
    for i in range(1, len(log)):
        k = key(git('show', f'{log[i][0]}:{f}'))
        if k != prev:
            return kst_day(log[i - 1][1])
        prev = k
    return kst_day(log[-1][1])

sm_path = os.path.join(ROOT, 'sitemap.xml')
sm = open(sm_path, encoding='utf-8').read()
changed = []
def rep(m):
    loc, lm = m.group(1), m.group(2)
    f = loc.replace('https://delocalc.com/', '') + 'index.html'
    if not os.path.exists(os.path.join(ROOT, f)):
        return m.group(0)
    sig = last_significant(f)
    if sig > lm:
        changed.append((loc, lm, sig))
        return m.group(0).replace(f'<lastmod>{lm}</lastmod>', f'<lastmod>{sig}</lastmod>')
    return m.group(0)
new = re.sub(r'<url><loc>(https://delocalc\.com/[^<]*)</loc><lastmod>(\d{4}-\d{2}-\d{2})</lastmod></url>', rep, sm)
for c in changed:
    print('  ', c[0].replace('https://delocalc.com', ''), c[1], '->', c[2])
print('sitemap lastmod 낡은 줄:', len(changed))
if CHECK:
    sys.exit(1 if changed else 0)
if new != sm:
    open(sm_path, 'w', encoding='utf-8').write(new)
