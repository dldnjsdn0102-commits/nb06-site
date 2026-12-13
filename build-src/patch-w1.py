#!/usr/bin/env python3
# NB06 patch-w1 (12/12): 프리랜서 원천징수 문구 — 2% 인하 '추진 중' → '국회 통과(12/2), 2027.1.1 이후 지급분' (기본값 3% 유지, 계산식 무관)
# 사용: python3 patch-w1.py <site_root>  (app/index.html, calc/withholding-3-3/index.html 수정. 두 번 실행해도 한 번만)
import sys, pathlib
root = pathlib.Path(sys.argv[1]); MARK = '<!-- w1 -->'
SRC_O = '2027년 2% 인하안: <a href="https://khan.co.kr/article/202610011555001" target="_blank" rel="noopener">경향신문(2026-10-01, 정부 세제개편안)</a> · 확인일 2026-12-10'
SRC_N = '2027년 2% 인하: <a href="https://www.hidomin.com/news/articleView.html?idxno=732201" target="_blank" rel="noopener">국회 본회의 통과 보도(2026-12-03)</a> · 확인일 2026-12-12'
JOBS = {
 'app/index.html': [
  ('<span class="hint">2027년 1월 지급분부터 2%로 낮추는 개정이 추진 중(확정 전) — 확정되면 기본값을 바꿉니다</span>',
   '<span class="hint">'+MARK+'2026-12-02 국회 본회의 통과: 2027년 1월 1일 이후 <b>지급</b>하는 분부터 2%(일부 업종 제외). 법률 공포 원문 확인 전이라 기본값은 3%</span>'),
  ('<button aria-pressed="false" data-v="2">2% (인하안, 합계 2.2%)</button>',
   '<button aria-pressed="false" data-v="2">2% (2027.1.1~ 지급분, 합계 2.2%)</button>'),
  (SRC_O, SRC_N)],
 'calc/withholding-3-3/index.html': [
  ('<p>정부가 인적용역 사업소득 원천징수세율을 3%에서 2%(지방소득세 포함 2.2%)로 낮추는 개정을 추진해 왔고, 2027년 1월 1일 이후 지급분부터 적용하는 안입니다. 공포된 법령으로 확정이 확인되면 기본값을 바꿉니다.',
   '<p>'+MARK+'인적용역 사업소득 원천징수세율을 3%에서 2%(지방소득세 포함 2.2%)로 낮추는 소득세법 개정안이 2026년 12월 2일 국회 본회의를 통과했습니다. 2027년 1월 1일 이후 지급하는 분부터 적용되며(일한 날이 아니라 돈을 주는 날 기준), 의료보건 용역 등 일부는 3%가 유지됩니다. 공포된 법률 원문을 확인하면 기본값을 바꿉니다.'),
  (SRC_O, SRC_N)],
}
for rel, reps in JOBS.items():
    f = root/rel
    if not f.exists(): print(rel, 'missing (skip)'); continue
    t = f.read_text(encoding='utf-8')
    if MARK in t: print(rel, 'already'); continue
    for o, n in reps:
        assert t.count(o) == 1, (rel, o[:40])
        t = t.replace(o, n)
    f.write_text(t, encoding='utf-8'); print(rel, 'patched')
