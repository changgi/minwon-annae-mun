#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_doc_sync.py — 문서에 적은 수치가 reports/benchmark.json 과 같은지 대조한다.

    python3 scripts/verify_doc_sync.py          # 표로 보여 준다
    python3 scripts/verify_doc_sync.py --gate   # 어긋나면 종료코드 1 · 통과 시 "어긋남 0"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    args = ap.parse_args()

    b = json.loads((ROOT / "reports" / "benchmark.json").read_text(encoding="utf-8"))
    before_acc = f"{b['before']['accuracy'] * 100:.1f}%"
    after_acc = f"{b['after']['accuracy'] * 100:.1f}%"
    top7 = f"{b['after']['top7Share'] * 100:.1f}%"
    dur_share = f"{b['after']['top7DurationShare'] * 100:.1f}%"
    hold = f"{b['holdout']['correct']} / {b['holdout']['total']}"
    median = f"{b['timing']['analyzeMedianMs']} ms"
    p95 = f"{b['timing']['analyzeP95Ms']} ms"
    hours = f"{b['before']['manualHoursAssumed']:g}시간"
    after_min = f"{b['after']['afterMinutesTarget']}분"
    pages = f"{b['after']['posterPages']}쪽"
    height = f"{b['after']['posterHeightPx']}"
    top7count = f"{b['after']['top7Count']}통"

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    bench = (ROOT / "BENCHMARK_REPORT.md").read_text(encoding="utf-8")
    product = (ROOT / "docs" / "PRODUCT.md").read_text(encoding="utf-8")
    index = (ROOT / "index.html").read_text(encoding="utf-8")

    checks = [
        ("README.md", "제목", readme.splitlines()[0] == "# 주민센터 전화 100통의 절반, 같은 질문이었다 — 민원 안내문"),
        ("README.md", "before 정확도", before_acc in readme),
        ("README.md", "after 정확도", after_acc in readme),
        ("README.md", "반복 7종 비중", top7 in readme),
        ("README.md", "통화 시간 비중", dur_share in readme),
        ("README.md", "새 표현", hold in readme),
        ("README.md", "중앙값", median in readme),
        ("README.md", "p95", p95 in readme),
        ("README.md", "3시간", hours in readme),
        ("README.md", "10분", after_min in readme),
        ("README.md", "A4 쪽수", pages in readme),
        ("README.md", "미분류 60", "60통" in readme),
        ("README.md", "75통", top7count in readme),
        ("BENCHMARK_REPORT.md", "before 정확도", before_acc in bench),
        ("BENCHMARK_REPORT.md", "after 정확도", after_acc in bench),
        ("BENCHMARK_REPORT.md", "반복 7종 비중", top7 in bench),
        ("BENCHMARK_REPORT.md", "통화 시간 비중", dur_share in bench),
        ("BENCHMARK_REPORT.md", "새 표현", hold in bench),
        ("BENCHMARK_REPORT.md", "중앙값", median in bench),
        ("BENCHMARK_REPORT.md", "p95", p95 in bench),
        ("BENCHMARK_REPORT.md", "3시간", f"{b['before']['manualMinutesAssumed']}분" in bench),
        ("BENCHMARK_REPORT.md", "10분", after_min in bench),
        ("BENCHMARK_REPORT.md", "쪽수", pages in bench),
        ("BENCHMARK_REPORT.md", "높이", height in bench),
        ("docs/PRODUCT.md", "after 정확도", after_acc in product),
        ("docs/PRODUCT.md", "반복 7종 비중", top7 in product),
        ("docs/PRODUCT.md", "중앙값", median in product),
        ("index.html", "before 정확도", before_acc in index),
        ("index.html", "반복 7종 비중", top7 in index),
        ("index.html", "통화 시간 비중", dur_share in index),
        ("index.html", "새 표현", "9 / 12" in index),
        ("index.html", "중앙값", f"{b['timing']['analyzeMedianMs']} ms" in index),
        ("index.html", "p95", f"{b['timing']['analyzeP95Ms']}ms" in index),
        ("index.html", "미분류 60", "60통" in index),
        ("index.html", "OG 이미지", "https://changgi.github.io/minwon-annae-mun/docs/screenshots/og-cover.png" in index),
        ("app/app.js", "벤치 데이터 경로", "reports/benchmark.json" in (ROOT / "app" / "app.js").read_text(encoding="utf-8")),
    ]

    bad = 0
    for file, name, ok in checks:
        if not ok:
            bad += 1
            print(f"어긋남  {file} · {name}")
    if bad:
        print(f"\n어긋남 {bad}건")
        return 1
    print(f"문서 대조 {len(checks)}항목 · 어긋남 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
