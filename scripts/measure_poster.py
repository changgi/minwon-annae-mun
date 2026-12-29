#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""measure_poster.py — A4 안내문이 정말 한 쪽에 들어가는지 실브라우저로 잰다.

  python3 scripts/measure_poster.py --base http://127.0.0.1:8800 --serve

- 인쇄 미디어(--print)에서 #a4-poster 의 너비·높이·내용 넘침(scrollHeight - clientHeight)을 잰다.
- page.pdf(A4, prefer_css_page_size) 로 PDF를 만들어 쪽수를 센다.
결과: reports/poster_measure.json
"""
from __future__ import annotations

import argparse
import json
import re
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
A4_WIDTH_PX = round(210 / 25.4 * 96, 1)
A4_HEIGHT_PX = round(297 / 25.4 * 96, 1)


def start_server(port: int, root: str):
    import http.server

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=root, **kw)

        def log_message(self, *a):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def count_pdf_pages(pdf: bytes) -> int:
    # PDF 본문의 페이지 객체 수를 센다(압축 안 된 xref 기준 — Playwright Chromium 출력은 /Type /Page 객체가 그대로 보인다).
    return len(re.findall(rb"/Type\s*/Page\b", pdf))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8800")
    ap.add_argument("--serve", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "reports" / "poster_measure.json"))
    args = ap.parse_args()
    base = args.base.rstrip("/")

    srv = None
    if args.serve:
        srv = start_server(int(base.rsplit(":", 1)[-1]), str(ROOT))

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(base + "/", wait_until="domcontentloaded")
        page.wait_for_selector(".poster-item", timeout=15000)
        page.fill("#inp-office", "○○동 주민센터")
        page.fill("#inp-url", "https://example.go.kr/minwon")
        page.wait_for_timeout(200)

        # 화면 미디어
        screen = page.evaluate("""() => {
          const el = document.getElementById('a4-poster');
          const r = el.getBoundingClientRect();
          return { widthPx: Math.round(r.width * 10) / 10, heightPx: Math.round(r.height * 10) / 10,
                   scrollHeight: el.scrollHeight, clientHeight: el.clientHeight, items: document.querySelectorAll('.poster-item').length };
        }""")

        # 인쇄 미디어 — A4 크기와 내용 넘침
        page.emulate_media(media="print")
        page.wait_for_timeout(200)
        printed = page.evaluate("""() => {
          const el = document.getElementById('a4-poster');
          const r = el.getBoundingClientRect();
          return { widthPx: Math.round(r.width * 10) / 10, heightPx: Math.round(r.height * 10) / 10,
                   scrollHeight: el.scrollHeight, clientHeight: el.clientHeight };
        }""")
        pdf = page.pdf(format="A4", print_background=True, prefer_css_page_size=True)
        pages = count_pdf_pages(pdf)
        page.emulate_media(media="screen")
        browser.close()
    if srv:
        srv.shutdown()

    overflow = max(0, printed["scrollHeight"] - printed["clientHeight"])
    result = {
        "generatedAt": "2026-12-29",
        "screen": screen,
        "print": printed,
        "a4WidthPx": A4_WIDTH_PX,
        "a4HeightPx": A4_HEIGHT_PX,
        "widthPx": printed["widthPx"],
        "heightPx": printed["heightPx"],
        "contentOverflowPx": overflow,
        "pages": pages,
        "pdfBytes": len(pdf),
        "fitsOnePage": pages == 1 and overflow == 0 and printed["heightPx"] <= A4_HEIGHT_PX + 1.5,
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["fitsOnePage"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
