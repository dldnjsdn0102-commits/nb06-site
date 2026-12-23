#!/usr/bin/env python3
"""patch-n23: 관점 ⑪ '급한 셀러' — 수수료·마진 탭 아래 가정 문장이 '공식 요율로 자동 채우는 마켓은 토스쇼핑뿐'이라고 해,
 바로 위 '판매 마켓'에서 스마트스토어(공식 요율, 2026-12-19 확인)를 고르면 자동으로 채워지는 화면과 맞지 않았음(n11·스마트스토어 불러오기 이전 문장).
 → 스마트스토어(등급·유입 경로별, 확인일 2026-12-19)와 토스쇼핑(판매 수수료 8%, 확인일 2026-12-10)을 함께 적고 '마진·수수료 탭에서' 범위를 밝힘. 계산식 변경 0.
사용: python3 build-src/patch-n23.py <사이트 루트>  (두 번째 실행 'already')."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else '.'
app = os.path.join(root, 'app', 'index.html')
s = open(app, encoding='utf-8').read()
old = '플랫폼 수수료율은 공식 원문으로 확인한 마켓(현재 토스쇼핑 판매 수수료 8%, 2026-12-10 확인)만 자동으로 채우고, 나머지 마켓은 공개 공식 요율표를 확인하기 전이라 직접 입력 방식입니다.'
new = '플랫폼 수수료율은 공식 원문으로 확인한 마켓(스마트스토어 등급·유입 경로별 요율 2026-12-19 확인, 토스쇼핑 판매 수수료 8% 2026-12-10 확인)만 마진·수수료 탭에서 마켓을 고르면 자동으로 채우고, 나머지 마켓은 공개 공식 요율표를 확인하기 전이라 직접 입력 방식입니다.'
if new in s:
    print('already n23'); sys.exit(0)
assert s.count(old) == 1, 'n23 anchor'
s = s.replace(old, new)
open(app, 'w', encoding='utf-8').write(s)
print('n23 ok')
