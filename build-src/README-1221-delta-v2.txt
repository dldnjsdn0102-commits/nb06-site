12/21 주 해설 20쪽 — 덮기용 '바뀐 파일만' 묶음 v2 (2026-12-22 10:5x 예약 실행 A)
기준: nb06-site main 3ac2564 (12/22 09:57, x1 20/20·z3·z4 홈 검색·c32939a/13aeccc 대표 이름 빼기·z5 포함). 옛 505a421f(d7bf978 기준)는 쓰지 않음 — 그대로 덮으면 ① 바닥글에 '대표 이원우'가 22쪽에 다시 생기고 ② 홈 index.html이 z4 이전으로 돌아감.
넣을 파일(그대로 복사): guide/<새 20쪽>/index.html, guide/index.html(80개), sitemap.xml(118개), index.html(3ac2564 + claude:search 메타 '해설 60개'→'80개' 한 단어).
새 20쪽: 바닥글 '운영 DELO', 문의 /contact/, /v.js 포함, theme-color 저장소 값.
calc/* 는 넣지 않음. 복사 뒤 저장소에서: python3 build-src/patch-l1.py .  (계산기 26쪽 역링크, 92개 — 최신 main 위에서)
그 사이 main이 guide/index.html·sitemap.xml·index.html을 또 바꿨다면 덮지 말고 새 20쪽 카드·<url> 줄·메타 한 단어만 더할 것.
검사(3ac2564 사본 + 이 파일 + patch-l1): 깨진 내부 링크 0, '이원우' 0, test-l1 543/0, test-x1 892/0, test-q2 141/141, test-z4 630/0, test-z5 87쪽×3폭 0, test-z5c 0, test-p1 366/366, test-h1 60/0, test-h2 0, test-r2 27/27, test-ap 31/31, 설명문 50자 미만 0, v.js 누락 0.
