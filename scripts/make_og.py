#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_og.py — 공유 카드(1200×630)를 reports/benchmark.json 수치로 그린다 → docs/screenshots/og-cover.png"""
from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    b = json.loads((ROOT / "reports" / "benchmark.json").read_text(encoding="utf-8"))
    html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
    * {{ box-sizing: border-box; margin: 0; }}
    body {{ width: 1200px; height: 630px; background: #14335a; color: #f6f2e8; font-family: "Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif; padding: 56px 64px; display: grid; grid-template-rows: auto 1fr auto; border-top: 14px solid #c8471c; }}
    .eyebrow {{ color: #f0a37c; font-size: 23px; font-weight: 700; }}
    h1 {{ font-family: "Nanum Myeongjo","Noto Serif KR",Georgia,serif; font-size: 52px; line-height: 1.16; margin-top: 12px; letter-spacing: -0.01em; }}
    h1 span {{ color: #ffb38f; }}
    .row {{ display: flex; gap: 18px; margin-top: 30px; }}
    .cell {{ background: #1d4270; border: 1px solid #3d6392; border-radius: 14px; padding: 18px 22px; flex: 1; }}
    .k {{ font-size: 19px; color: #c4d2e3; }}
    .v {{ font-family: "Nanum Myeongjo","Noto Serif KR",Georgia,serif; font-size: 34px; font-weight: 700; margin-top: 4px; white-space: nowrap; }}
    .v small {{ font-size: 20px; color: #c4d2e3; font-weight: 400; }}
    .foot {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; font-size: 18px; color: #c4d2e3; }}
    .badge {{ background: #f6f2e8; color: #14335a; padding: 8px 14px; border-radius: 10px; font-weight: 700; white-space: nowrap; font-size: 17px; }}
    </style></head><body>
    <div><div class="eyebrow">2026 AI 불씨 타산지석 10호 · 주민센터 창구 담당 공무원을 위한</div>
    <h1>주민센터 전화 100통의 <span>절반</span>, 같은 질문이었다</h1></div>
    <div class="row">
      <div class="cell"><div class="k">반복 질문 7종</div><div class="v">{b['after']['top7Share']*100:.1f}% <small>{b['after']['top7Count']}통 / {b['corpus']['calls']}통</small></div></div>
      <div class="cell"><div class="k">분류 정확도</div><div class="v">{b['before']['accuracy']*100:.0f}% → {b['after']['accuracy']*100:.0f}%</div></div>
      <div class="cell"><div class="k">작성 시간</div><div class="v">{b['before']['manualHoursAssumed']}시간 → {b['after']['afterMinutesTarget']}분</div></div>
    </div>
    <div class="foot"><span>민원 안내문 — 가상 통화 100건 → A4 안내문 1장 · 스크립트 7종 · 내부 실측</span><span class="badge">changgi.github.io/minwon-annae-mun</span></div>
    </body></html>"""
    out = ROOT / "docs" / "screenshots" / "og-cover.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        page.set_content(html, wait_until="load")
        page.screenshot(path=str(out))
        browser.close()
    print("wrote", out, out.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
