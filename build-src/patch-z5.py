# patch-z5 — 관점 ④ 모바일 화면: 해설 쪽 엑셀 수식 상자(pre)가 390px에서 오른쪽이 잘려 보임(가로 밀기 안내 없음)
# → 줄바꿈(pre-wrap)으로 전부 보이게. 복사하면 원래 한 줄 그대로. 여러 번 돌려도 같은 결과.
import sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
OLD = 'overflow-x:auto;font-size:15px'
NEW = 'overflow-x:auto;white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px'
for rel in ['assets/site.css', 'build-src/site-build.js']:
    p = root / rel; s = p.read_text(encoding='utf-8')
    if NEW in s: print(rel, 'already'); continue
    assert s.count(OLD) == 1, rel
    p.write_text(s.replace(OLD, NEW), encoding='utf-8'); print(rel, 'patched')
