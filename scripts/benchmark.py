#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""benchmark.py — 민원 안내문 before vs after 실측 (가상 통화 100건, 실사용자 수 아님).

  before  낱말 그대로만 찾는 단순 규칙(전입신고·인감증명·등본·초본·복지·쓰레기·주차·민방위) + 손으로 쓰는 3시간(가정)
  after   engine/minwon-engine.js (화면과 같은 파일) → 분류·집계·A4 안내문 1장·전화 스크립트 7종

숫자는 이 스크립트가 실제로 돌린 출력과 reports/poster_measure.json(Playwright A4 인쇄 실측)에서만 만든다.
사람이 손으로 쓰는 시간(1건 45초·1질문 15분)과 검토·인쇄 10분은 **가정**이며 그렇게 표시한다.
실행:
  python3 scripts/benchmark.py            # reports/benchmark.json 갱신 + 표 출력
  python3 scripts/benchmark.py --gate     # 통과 조건만 검사 (파일 안 씀)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import subprocess  # nosec B404 — 자체 scripts/run_engine.mjs 를 argv 목록으로 실행(입력은 파이프, 셸 없음)
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE = os.environ.get("NODE_BIN") or shutil.which("node") or "/workspace/tools/node22/bin/node"

CALLS = json.loads((ROOT / "data" / "calls.json").read_text(encoding="utf-8"))["calls"]
ITEMS = json.loads((ROOT / "data" / "categories.json").read_text(encoding="utf-8"))
HOLDOUT = json.loads((ROOT / "data" / "holdout.json").read_text(encoding="utf-8"))["items"]

REPEATS = 50
# 수작업 기준 — 가정(공무원이 통화 100건을 1건 45초에 읽고, 질문 7종을 1종 15분에 쓴다)
ASSUME_READ_SEC = 45
ASSUME_DRAFT_MIN = 15
ASSUME_AFTER_REVIEW_MIN = 8
ASSUME_AFTER_PRINT_MIN = 2
# 근거 없는 타 단어는 쓰지 않는다: 기준 문구는 7개 분류 이름 그대로다.
BASELINE_LITERAL = [
    ("jeonin", ["전입신고"]),
    ("ingam", ["인감증명"]),
    ("deungbon", ["등본", "초본"]),
    ("bokji", ["복지"]),
    ("sseuregi", ["쓰레기"]),
    ("jucha", ["주차"]),
    ("minbangwi", ["민방위"]),
]


def classify(question: str) -> str | None:
    """engine/minwon-engine.js classify() 를 그대로 옮긴 교차 확인용 사본."""
    q = " ".join(str(question or "").split())
    best = None
    best_score = 0
    for cid, meta in ITEMS.items():
        score = 0
        for k in meta.get("keywords", []):
            if k in q:
                score += len(k)
        if score > 0 and score > best_score:
            best, best_score = cid, score
    return best


def baseline_literal(question: str) -> str | None:
    for cid, words in BASELINE_LITERAL:
        for w in words:
            if w in question:
                return cid
    return None


def percentile(values: list[float], p: float) -> float:
    xs = sorted(values)
    if not xs:
        return 0.0
    k = (len(xs) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def run_engine() -> dict:
    payload = json.dumps({"calls": CALLS, "items": ITEMS, "holdout": HOLDOUT, "repeats": REPEATS}, ensure_ascii=False)
    proc = subprocess.run([NODE, str(ROOT / "scripts" / "run_engine.mjs")], input=payload.encode("utf-8"), capture_output=True)  # nosec B603 — 같은 저장소 스크립트, argv 목록·셸 없음
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr.decode("utf-8", "replace"))
        raise SystemExit("run_engine.mjs failed")
    return json.loads(proc.stdout.decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()

    engine = run_engine()
    preds = engine["predictions"]
    analysis = engine["analysis"]

    # 1) JS ↔ Python 분류 교차 확인 (100건 + 새 표현 12건)
    mismatch = 0
    for c in CALLS:
        if classify(c["question"]) != preds.get(c["id"]):
            mismatch += 1
    for h in engine["holdoutPredictions"]:
        if classify(h["question"]) != h["predicted"]:
            mismatch += 1

    # 2) after — engine predictions vs 정답(사람이 붙인 분류)
    after_correct = sum(1 for c in CALLS if preds.get(c["id"]) == c["category"])
    after_unknown = sum(1 for c in CALLS if not preds.get(c["id"]))
    after_wrong = len(CALLS) - after_correct - after_unknown

    # 3) before — 낱말 그대로만 찾는 단순 규칙
    base_correct = base_unknown = base_wrong = 0
    base_pred = {}
    for c in CALLS:
        p = baseline_literal(c["question"])
        base_pred[c["id"]] = p
        if p is None:
            base_unknown += 1
        elif p == c["category"]:
            base_correct += 1
        else:
            base_wrong += 1

    # 4) 새 표현 12건 — 규칙에 없던 말투
    ho = engine["holdoutPredictions"]
    ho_correct = sum(1 for h in ho if h["predicted"] == h["category"])
    ho_unknown = sum(1 for h in ho if not h["predicted"])
    ho_wrong = len(ho) - ho_correct - ho_unknown

    timing = {
        "repeats": engine["timing"]["runs"],
        "analyzeMedianMs": round(statistics.median(engine["timing"]["timesMs"]), 3),
        "analyzeMeanMs": round(statistics.mean(engine["timing"]["timesMs"]), 3),
        "analyzeP95Ms": round(percentile(engine["timing"]["timesMs"], 0.95), 3),
    }

    manual_minutes = round(len(CALLS) * ASSUME_READ_SEC / 60 + 7 * ASSUME_DRAFT_MIN, 1)  # 75 + 105 = 180
    after_minutes = ASSUME_AFTER_REVIEW_MIN + ASSUME_AFTER_PRINT_MIN
    hours_before = round(manual_minutes / 60, 2)

    poster_measure_path = ROOT / "reports" / "poster_measure.json"
    poster_measure = json.loads(poster_measure_path.read_text(encoding="utf-8")) if poster_measure_path.exists() else None

    before = {
        "method": "낱말 그대로만 찾기(전입신고·인감증명·등본·초본·복지·쓰레기·주차·민방위)",
        "correct": base_correct,
        "unclassified": base_unknown,
        "wrong": base_wrong,
        "accuracy": round(base_correct / len(CALLS), 3),
        "manualMinutesAssumed": manual_minutes,
        "manualHoursAssumed": hours_before,
        "assumptions": {"readSecPerCall": ASSUME_READ_SEC, "draftMinPerQuestion": ASSUME_DRAFT_MIN},
    }
    after = {
        "correct": after_correct,
        "unclassified": after_unknown,
        "wrong": after_wrong,
        "accuracy": round(after_correct / len(CALLS), 3),
        "top7Count": analysis["top7Count"],
        "top7Share": round(analysis["top7Share"], 3),
        "top7DurationShare": round(analysis["top7DurationShare"], 4),
        "posterEntries": engine["poster"]["entries"],
        "scripts": engine["scripts"],
        "afterMinutesTarget": after_minutes,
        "speedupX": round(manual_minutes / after_minutes, 1),
        "posterPages": poster_measure.get("pages") if poster_measure else None,
        "posterHeightPx": poster_measure.get("heightPx") if poster_measure else None,
        "posterWidthPx": poster_measure.get("widthPx") if poster_measure else None,
        "a4HeightPx": poster_measure.get("a4HeightPx") if poster_measure else None,
        "posterFitsOnePage": bool(poster_measure and poster_measure.get("pages") == 1),
    }
    holdout = {"total": len(ho), "correct": ho_correct, "unclassified": ho_unknown, "wrong": ho_wrong, "accuracy": round(ho_correct / len(ho), 3)}

    gate_checks = {
        "jsPyMismatchZero": mismatch == 0,
        "afterAccuracy100": after_correct == len(CALLS) and after_unknown == 0 and after_wrong == 0,
        "baselineLower": base_correct < after_correct,
        "top7Is75": analysis["top7Count"] == 75,
        "posterHas7": engine["poster"]["entries"] == 7,
        "posterSinglePage": after["posterFitsOnePage"],
        "holdoutNoWrong": ho_wrong == 0,
        "computeFast": timing["analyzeMedianMs"] < 1000,
    }
    gate_pass = all(gate_checks.values())

    report = {
        "project": "minwon-annae-mun",
        "generatedAt": "2026-12-29",
        "note": "가상 통화 100건 · 내부 시나리오 실측, 실사용자 수 아님",
        "corpus": {"calls": len(CALLS), "units": len(ITEMS), "repeatedQuestions": 7, "holdout": len(ho), "repeats": REPEATS},
        "before": before,
        "after": after,
        "holdout": holdout,
        "timing": timing,
        "analysis": analysis,
        "tagMismatch": mismatch,
        "posterMeasure": poster_measure,
        "gate": {"pass": gate_pass, "checks": gate_checks},
    }

    if args.gate:
        print(("PASS" if gate_pass else "FAIL"), json.dumps(gate_checks, ensure_ascii=False))
        return 0 if gate_pass else 1

    if not args.no_write:
        (ROOT / "reports").mkdir(exist_ok=True)
        (ROOT / "reports" / "benchmark.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"가상 통화 {len(CALLS)}건 · 분류 {len(ITEMS)}종 · 반복 7종 · 반복 {REPEATS}회")
    print(f"분류 정확도  before {before['correct']}/{len(CALLS)} ({before['accuracy']*100:.0f}%) · 미분류 {before['unclassified']}  →  after {after['correct']}/{len(CALLS)} ({after['accuracy']*100:.0f}%) · 미분류 {after['unclassified']}")
    print(f"반복 7종 비중  {after['top7Count']}/{len(CALLS)} = {after['top7Share']*100:.1f}% (통화 시간의 {after['top7DurationShare']*100:.1f}%)")
    print(f"새 표현 {holdout['total']}건: 정확 {holdout['correct']} · 미분류 {holdout['unclassified']} · 오분류 {holdout['wrong']}")
    print(f"수작업 {manual_minutes}분({hours_before}시간, 가정) → 앱 {after_minutes}분 목표(검토 {ASSUME_AFTER_REVIEW_MIN}+인쇄 {ASSUME_AFTER_PRINT_MIN}) · 자동 처리 중앙 {timing['analyzeMedianMs']}ms · p95 {timing['analyzeP95Ms']}ms")
    print(f"A4 안내문: 항목 {after['posterEntries']} · 쪽수 {after['posterPages']} · 높이 {after['posterHeightPx']}px / A4 {after['a4HeightPx']}px")
    print(f"JS↔Python 불일치 {mismatch}건 · gate {'PASS' if gate_pass else 'FAIL'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
