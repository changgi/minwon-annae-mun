# minwon-annae-mun — 증빙 (EVIDENCE.md)

> 이 저장소의 주장 하나하나가 어디서 나왔는지 적는다. 확인일 2026-12-29.

## 1. 데이터 출처 — 가상 통화 100건 (우리가 만든 샘플)

| 항목 | 값 | 확인 방법 |
| --- | --- | --- |
| 통화 수 | **100건** (`C001`~`C100`, 시각 09:00~18:00 순) | `python3 scripts/build_calls.py` 출력 `calls 100` |
| 정답 분류 | 12종 = 반복 7종(75통) + 소수 5종(25통) | 같은 출력 `top7 75` · `counts {...}` |
| 반복 7종 | 전입신고 15 · 인감·본인서명 13 · 등본·초본 12 · 복지·긴급복지 11 · 쓰레기·재활용 9 · 주차·불법주정차 8 · 민방위 7 | `data/calls.json` · `reports/benchmark.json` `analysis.repeated7` |
| 소수 5종 | 가족관계등록 6 · 시설·행사 6 · 확정일자·전월세 5 · 주민등록증 4 · 지방세 4 | `analysis.others` |
| 통화 길이 | 42~191초, 합계 **11,750초**(3시간 15분 50초) | `analysis.totalDurationSec` |
| 새 표현 | 12건 (`data/holdout.json`) — 규칙에 없던 말투 | `build_calls.py` `HOLDOUT` |
| 개인정보 | **없음.** 필드는 `id`·`time`·`question`·`category`·`durationSec` 뿐(단위 시험으로 확인) | `tests/engine.test.mjs` 첫 시험 |
| 성격 | **가상 샘플.** 실제 주민 통화·민원 기록이 아니다 | `data/calls.json` `note` · 화면 `.source-box` |

원본 생성기: `scripts/build_calls.py` (질문 목록·분류 기준·결정적 시각/길이). 같은 스크립트를 다시 돌리면 같은 100건이 나온다.

## 2. 실측 증빙 — `reports/benchmark.json` · `reports/poster_measure.json`

`python3 scripts/benchmark.py` 와 `python3 scripts/measure_poster.py --serve` 의 출력이다.

| 항목 | 값 |
| --- | ---: |
| 단순 규칙(낱말 그대로) 정확도 | **40.0%** (40/100) · 미분류 60통 · 오분류 0 |
| 민원 안내문 정확도 | **100.0%** (100/100) · 미분류 0 · 오분류 0 |
| 반복 7종 비중 | **75통 = 75.0%** · 통화 시간의 **75.3%** |
| 새 표현 12건 | 정확 **9 / 12** (75.0%) · 미분류 3 · 오분류 0 |
| 자동 처리(분석+안내문+스크립트 7종) | 중앙 **0.058 ms** · 평균 0.183 ms · p95 0.244 ms (50회 반복) |
| 작성 시간 | 수작업 **180.0분(3.0시간)** 가정 → 앱 경로 **10분** 목표(검토 8+인쇄 2) = 18.0배 |
| A4 안내문 | 항목 7 · 인쇄 PDF **1쪽** · 793.7×1122.5px(A4) · 내용 넘침 **0px** · PDF 171,557바이트 |
| JS↔Python 분류 불일치 | **0건** (100건 + 12건) |
| 게이트 8검사 | PASS |

수작업 시간 가정: 통화 1건 45초 읽기(75분) + 질문 1종 15분 작성(105분) = 180분. **가정이며 실측이 아니다.** 실측에 가까운 값은 자동 처리 0.058 ms 뿐이다.

## 3. 화면 시험 — `docs/screenshots/e2e-results.json`

`python3 tests/e2e_ui.py --base http://127.0.0.1:8800 --serve --shots docs/screenshots --json docs/screenshots/e2e-results.json` → **29/29 통과**. Chromium(headless) 실브라우저.

- 첫 화면: h1 하나 · 안내문 항목 7 · TOP 7 7행 · 분류 100/100 배지 · 반복 7종 75.0% · 콘솔 오류 0
- 기관 이름·QR 주소 입력 → 안내문에 즉시 반영
- 전화 스크립트: 탭 7종 · 전입신고 — 전화 15통 · 4단계(인사·확인·안내·마무리) · 탭 전환(인감·본인서명 — 전화 13통) · 자주 들은 질문 2
- 통화 표: 100행 · 100건 일치 · 필터(전입신고 15통)
- 실측: 표 2행 · 반복 7종 표 7행 · 40.0% → 100.0% · 가상 통화 고지 · 샘플 안내 상자
- 390×844: `scrollWidth - clientWidth = 0` · 터치 대상 ≥44px

라이브 재확인: `docs/screenshots/e2e-results-live.json` 29/29 · `docs/poster_measure_live.json` 1쪽 · `docs/ui-craft-live.json` 100.0 A+ (https://changgi.github.io/minwon-annae-mun/, Pages build 52473580683 built, main / root).

캡처: `docs/screenshots/01-hero-desktop.png` · `02-demo-desktop.png` · `03-script-desktop.png` · `04-bench-desktop.png` · `05-hero-390.png` · `06-demo-390.png` · `og-cover.png`(1200×630).

## 4. 단위 시험 — `tests/engine.test.mjs` (11개)

`node --test tests/*.test.mjs` → **11 pass / 0 fail**. 가상 통화 100건·개인정보 필드 0, 반복 7종 75통, 말투가 달라도 분류, 100건 정확, analyze 75.0%·75.3%·순위, 안내문 7항목, 스크립트 4단계, posterText, callSummary 100건 일치, 새 표현 9/12·미분류 3·오분류 0, 결정성.

## 5. A4 인쇄 실측 — `reports/poster_measure.json`

`python3 scripts/measure_poster.py --serve` (Playwright Chromium):

| 미디어 | 너비 | 높이 | 내용 높이 | 넘침 | 쪽수 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 화면 | 794px | 1122.9px | 1121px | 0px | — |
| 인쇄 | 793.7px (210mm) | 1122.5px (297mm) | 1123px | 0px | **1쪽** (PDF 171,557B) |

## 6. 표준·품질 게이트

| 게이트 | 결과 | 파일 |
| --- | --- | --- |
| `agentic-repo-standard` lint | 100.0 PASS | `docs/lint.md` · `docs/lint.json` |
| `agentic-repo-standard` run | PASS (6/6 확인) | `docs/verify-report.md` |
| ui-craft (`verify_ui_craft.py --strict --gate`) | 100.0 A+ (로컬·라이브) | `docs/ui-craft-local.json` · `docs/ui-craft-live.json` |
| slop_scan (`--gate`) | fail 0 · warn 0 | `docs/slop-scan.json` |
| NextSAST | C0 · H0 · M0 · L0 | `docs/nextsast.json` |
| GitHub Actions CI | gitleaks · 구문 · 단위 11 · 벤치마크 게이트 · 문서 대조 (`ci.yml`, run 52473583092 success) + 로컬 서버 200 (`http-check.yml`, run 52473582734 success) | `.github/workflows/` |
| 라이브 Pages | HTTP 200 · Pages `built` (main / root) | https://changgi.github.io/minwon-annae-mun/ |

## 7. 이 증빙이 말하지 않는 것

- 실사용자 수·실제 민원 감소·상담 시간 절감은 재지 않았다. 통화 100건은 우리가 만든 가상 샘플이다.
- 안내 문구의 사실 정확성(수수료·부서·요일)은 검증하지 않았다. 기관 기준 확인은 담당자 몫이다.
- 3시간 → 10분의 시간 값은 가정이다.
- 새 표현 12건 시험은 규모가 작고, 같은 저자가 만든 질문이다.
