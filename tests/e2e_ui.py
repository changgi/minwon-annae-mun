#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""e2e_ui.py — 민원 안내문 화면을 실제 Chromium 으로 몰고 안내문·스크립트·통화 표·390px 를 확인한다.

    python3 tests/e2e_ui.py --base http://127.0.0.1:8800 --serve --shots docs/screenshots --json docs/screenshots/e2e-results.json
실패가 하나라도 있으면 종료코드 1.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.environ.get("BASE", "http://127.0.0.1:8800"))
    ap.add_argument("--shots", default="")
    ap.add_argument("--json", default="")
    ap.add_argument("--serve", action="store_true")
    args = ap.parse_args()
    base = args.base.rstrip("/")
    shots = Path(args.shots) if args.shots else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)

    server = None
    if args.serve:
        import http.server
        import socketserver
        import threading
        root = str(Path(__file__).resolve().parents[1])

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=root, **kw)

            def log_message(self, *a):
                pass

        socketserver.TCPServer.allow_reuse_address = True
        server = socketserver.TCPServer(("127.0.0.1", int(args.base.rsplit(":", 1)[-1])), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()

    results = []

    def note(ok: bool, name: str, detail: str = ""):
        results.append({"ok": bool(ok), "name": name, "detail": detail})
        print(("PASS  " if ok else "FAIL  ") + name + (f" — {detail}" if detail else ""))

    console_errors: list[str] = []
    shots_taken = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: console_errors.append(str(e)))

        page.goto(base + "/", wait_until="domcontentloaded")
        page.wait_for_selector(".poster-item", timeout=15000)

        note(page.locator("h1").count() == 1, "h1 하나", str(page.locator("h1").count()))
        note("주민센터 전화 100통의 절반" in page.locator("h1").inner_text(), "h1 제목", page.locator("h1").inner_text())
        note("가상 통화 100통을 분석했어요" in page.locator("#load-note").inner_text(), "불러오기 안내", page.locator("#load-note").inner_text()[:48])
        note(page.locator(".poster-item").count() == 7, "안내문 항목 7종", str(page.locator(".poster-item").count()))
        note("자주 묻는 질문 TOP 7" in page.locator("#poster-title").inner_text(), "안내문 제목", page.locator("#poster-title").inner_text())
        note(page.locator("#poster-office").inner_text() == "○○동 주민센터", "기본 기관 이름", page.locator("#poster-office").inner_text())
        note(page.locator(".top7-row").count() == 7, "TOP 7 표시", str(page.locator(".top7-row").count()))
        note("분류 100/100" in page.locator("#result-badges").inner_text(), "분류 100/100 배지", page.locator("#result-badges").inner_text())
        note(page.locator("#stat-share").inner_text() == "75.0%", "반복 7종 비중 75.0%", page.locator("#stat-share").inner_text())

        if shots:
            for name, sel in [("01-hero-desktop.png", "#top"), ("02-demo-desktop.png", "#demo"), ("03-script-desktop.png", "#script"), ("04-bench-desktop.png", "#bench")]:
                page.locator(sel).scroll_into_view_if_needed()
                page.wait_for_timeout(250)
                page.screenshot(path=str(shots / name))
                shots_taken.append(name)
            page.evaluate("window.scrollTo(0, 0)")

        # 기관 이름·주소를 바꾸면 안내문이 바뀐다
        page.fill("#inp-office", "성남시 수정구 ○○동 주민센터")
        page.fill("#inp-url", "https://example.go.kr/minwon")
        page.wait_for_timeout(150)
        note(page.locator("#poster-office").inner_text() == "성남시 수정구 ○○동 주민센터", "기관 이름 반영", page.locator("#poster-office").inner_text())
        note(page.locator("#poster-url-text").inner_text() == "https://example.go.kr/minwon", "QR 링크 주소 반영", page.locator("#poster-url-text").inner_text())
        note(page.locator(".poster-item").count() == 7 and page.locator("#poster-title").is_visible(), "다시 만들기 후 안내문 유지")

        # 전화 스크립트 탭
        note(page.locator("#script-tabs button").count() == 7, "스크립트 탭 7종", str(page.locator("#script-tabs button").count()))
        note("전입신고 — 전화 15통" in page.locator("#script-title").inner_text(), "첫 스크립트 제목", page.locator("#script-title").inner_text())
        steps = page.locator("#script-steps .step-name").all_inner_texts()
        note(steps == ["인사", "확인", "안내", "마무리"], "스크립트 4단계", " / ".join(steps))
        page.locator("#script-tabs button").nth(1).click()
        page.wait_for_timeout(150)
        note("인감·본인서명 — 전화 13통" in page.locator("#script-title").inner_text(), "탭 전환", page.locator("#script-title").inner_text())
        note(page.locator("#script-faq li").count() >= 1, "자주 들은 질문 표시", str(page.locator("#script-faq li").count()))

        # 통화 100건 표
        note(page.locator("#call-body tr").count() == 100, "통화 표 100행", str(page.locator("#call-body tr").count()))
        note(page.locator("#call-body .pill.ok").count() == 100, "100건 모두 일치", str(page.locator("#call-body .pill.ok").count()))
        page.select_option("#sel-filter", "jeonin")
        page.wait_for_timeout(150)
        note(page.locator("#call-body tr").count() == 15, "분류 필터(전입신고 15통)", str(page.locator("#call-body tr").count()))
        page.select_option("#sel-filter", "all")
        page.wait_for_timeout(150)

        # 실측
        note(page.locator("#bench-body tr").count() == 2, "실측표 2행", str(page.locator("#bench-body tr").count()))
        note(page.locator("#rank-body tr").count() == 7, "반복 7종 표 7행", str(page.locator("#rank-body tr").count()))
        note("100.0%" in page.locator("#bench-body").inner_text() and "40.0%" in page.locator("#bench-body").inner_text(), "실측표 40.0% → 100.0%")
        note("가상 통화 기반 내부 실측" in page.locator("#bench").inner_text(), "실측 고지")
        note("가상 통화 100건입니다" in page.locator("#limits").inner_text(), "가상 통화 고지")
        note(page.locator(".source-box").count() == 1, "데이터 샘플 안내 상자")

        # 390px
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(400)
        over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        note(over <= 0, "390px 가로 넘침 0", f"scrollWidth-clientWidth={over}")
        touched = page.evaluate("""() => {
          const bad = [];
          for (const el of document.querySelectorAll('button, a, select, summary, input')) {
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) continue;
            if (r.height < 43.5 || r.width < 43.5) bad.push((el.textContent || el.id || el.tagName).trim().slice(0, 20) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
          }
          return bad.slice(0, 12);
        }""")
        note(len(touched) == 0, "터치 대상 ≥44px", "; ".join(touched[:6]))
        if shots:
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(200)
            page.screenshot(path=str(shots / "05-hero-390.png"))
            page.evaluate("window.scrollTo(0, document.getElementById('demo').offsetTop - 8)")
            page.wait_for_timeout(200)
            page.screenshot(path=str(shots / "06-demo-390.png"))
            shots_taken += ["05-hero-390.png", "06-demo-390.png"]
        page.set_viewport_size({"width": 1440, "height": 900})
        page.wait_for_timeout(200)

        note(len(console_errors) == 0, "콘솔 오류 0", "; ".join(console_errors[:3]))
        browser.close()
    if server:
        server.shutdown()

    failed = [r for r in results if not r["ok"]]
    print(f"\n{len(results) - len(failed)}/{len(results)} 통과")
    if args.json:
        Path(args.json).write_text(json.dumps({"base": base, "passed": len(results) - len(failed), "total": len(results), "results": results, "console_errors": console_errors, "shots": shots_taken}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
