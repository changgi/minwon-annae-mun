# 주민센터 전화 100통의 절반, 같은 질문이었다 — 민원 안내문

> 가상 통화 100건에서 반복 질문 7종을 뽑아, 큰 글씨 **A4 민원 안내문 1장**·**전화 응대 스크립트 7종**·**QR 링크 자리**를 만드는 정적 웹앱. 2026 「AI 불씨」 타산지석 10호.

- 라이브: https://changgi.github.io/minwon-annae-mun/
- 저장소: https://github.com/changgi/minwon-annae-mun
- 실측 전문: [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md) · 증빙: [EVIDENCE.md](EVIDENCE.md)

## 한눈에

- **대상 1인**: 박지훈 주무관(34) — 서울 ○○동 주민센터 민원창구 4년 차. 하루 100통 전화에 같은 답을 반복하고, 안내문을 만들려면 통화 기록을 손으로 읽어 3시간이 넘게 걸린다.
- **한 가지 일만**: 통화 100건 → 반복 질문 7종 → **A4 안내문 1장 + 전화 스크립트 7종**. 결제·발송·외부 API·키·로그인 없음.
- **데이터는 가상 샘플**: 통화 100건(질문·시각·통화 길이·정답 분류)은 우리가 만든 **가상 통화 기록**이다. 실제 주민 통화·민원 기록이 아니고 이름·전화번호·주소·주민등록번호는 없다. 「새 표현 12건」은 규칙에 없던 말투로 일반화를 확인하는 가상 질문이다.
- **규칙표 한 장**: `engine/minwon-engine.js` 가 질문 키워드 길이 점수로 12개 분류에 보내고(모르면 `미분류`), 반복 질문 7종을 집계해 안내문·스크립트를 만든다. 화면과 벤치마크가 같은 파일을 쓴다.

## 30초 데모 (화면 순서 그대로)

1. **안내문 미리 보기** — 화면이 열리면 가상 통화 100건을 분석해 `자주 묻는 질문 TOP 7` A4 안내문(210:297 비율)을 바로 보여 줍니다. 기관 이름과 QR 링크 주소를 넣으면 안내문 머리말·점선 QR 자리에 그대로 들어갑니다. `A4 인쇄`는 안내문만 한 쪽으로 인쇄합니다.
2. **반복 질문 7종** — 전입신고 15통(15.0%) · 인감·본인서명 13통 · 등본·초본 12통 · 복지·긴급복지 11통 · 쓰레기·재활용 9통 · 주차·불법주정차 8통 · 민방위 7통 = **75통(75.0%)**.
3. **전화 응대 스크립트 7종** — 질문마다 `인사 → 확인 → 안내 → 마무리` 4단계와 자주 들은 질문 2개.
4. **가상 통화 100건 기록** — 질문·엔진 분류·정답 분류·일치 여부·통화 시간을 표로. 분류로 걸러 볼 수 있습니다.
5. **실측표** — 아래 표와 반복 7종 순위 표.

## 실측 결과 — before → after (가상 통화 100건 · 50회 반복)

| 방법 | 분류 정확도 | 미분류 | 안내문·스크립트 | 작성 시간 |
| --- | ---: | ---: | --- | ---: |
| 단순 규칙 — 낱말 그대로만 찾기 | 40.0% (40/100) | 60통 | 없음 | 3시간(가정) |
| **민원 안내문 (`engine/minwon-engine.js`)** | **100.0% (100/100)** | **0통** | **A4 1쪽 · 스크립트 7종** | **10분(검토+인쇄)** |

- **반복 7종 비중**: 100통 중 **75통 = 75.0%**, 통화 시간(11,750초)의 **75.3%**.
- **100통 → 안내문 1장**: Playwright 인쇄 PDF **1쪽**, A4 높이 **1122.5px** 에 내용 높이 1122.5px·넘침 0px, 너비 793.7px(210mm).
- **새 표현 12건** (규칙에 없던 말투): 정확 **9 / 12** · 미분류 3 · **오분류 0**. 모르면 `미분류`로 남긴다.
- **자동 처리 시간**: 분석 + 안내문 + 스크립트 7종 한 번에 중앙 **0.058 ms** · p95 0.244 ms (50회 반복).
- **작성 3시간 → 10분**: 3시간은 통화 1건 45초 읽기(75분) + 질문 1종 15분 작성(105분) = **180분 가정**, 10분은 검토 8분·인쇄 2분 목표. 18.0배.
- **JS↔Python 교차 확인**: 100건+12건 분류 불일치 **0건**.
- **가상 통화 기반 내부 실측이며 실사용자 수가 아니다.** 자세한 정의·표는 [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md).

## 민원 안내문이 만드는 방법

```
가상 통화 100건 ─▶ 질문 키워드 길이 점수 분류 (12종, 모르면 '미분류')
               ─▶ 반복 질문 7종 집계 (통화 수 · 비중 · 통화 시간 · 자주 들은 질문 2개)
               ─▶ A4 안내문 1장: 7항목 × (제목 · 한 줄 안내 · 준비물 · 어디서) + QR 자리 + 기준일
               ─▶ 전화 스크립트 7종: 인사 → 확인 → 안내 → 마무리
               ─▶ 통화 100건 표: 엔진 분류 ↔ 정답 분류 일치 여부
```

## 구조

```
index.html                  화면 (GitHub Pages main / root)
app/app.js · app/styles.css 화면 애플리케이션 · 관공서 게시판 팔레트 · 인쇄 CSS
engine/minwon-engine.js     분류·집계·A4 안내문·스크립트·문구 (화면·Node 공용)
data/calls.json             가상 통화 100건 (질문·시각·통화 길이·정답 분류)
data/holdout.json           새 표현 12건 (일반화 확인용 가상 질문)
data/categories.json        분류 12종 — 키워드·안내문 문구·스크립트 4단계
reports/benchmark.json      실측 결과 (스크립트가 생성)
reports/poster_measure.json A4 인쇄 실측 (Playwright PDF)
scripts/build_calls.py      가상 통화 100건·새 표현·분류 기준 생성
scripts/benchmark.py        before vs after 실측 · --gate
scripts/run_engine.mjs      Node 에서 engine 을 50회 실행
scripts/measure_poster.py   A4 인쇄 PDF 쪽수·높이 실측
scripts/make_og.py          공유 카드 1200×630 생성
scripts/verify_doc_sync.py  문서 수치 ↔ reports/benchmark.json 대조
tests/engine.test.mjs       단위 시험 (node:test)
tests/e2e_ui.py             Chromium 화면 시험 29개 (Playwright)
docs/PRODUCT.md · DESIGN.md · SECURITY.md · WEEKLY_MAINTENANCE.md · screenshots/
.claude/skills/verify/      verify 스킬 + verify.recipe.json (agentic-repo-standard)
```

## 빠른 명령

```bash
node --test tests/*.test.mjs                    # 단위 시험
python3 scripts/build_calls.py                  # 가상 통화 100건·새 표현·분류 기준 재생성
python3 scripts/benchmark.py                    # 실측 → reports/benchmark.json
python3 scripts/benchmark.py --gate             # 게이트 8검사 (파일 안 씀)
python3 scripts/measure_poster.py --serve       # A4 인쇄 PDF 쪽수·높이 실측 → reports/poster_measure.json
python3 scripts/verify_doc_sync.py --gate       # 문서 수치 ↔ 실측 대조
python3 tests/e2e_ui.py --base http://127.0.0.1:8800 --serve --shots docs/screenshots   # 화면 시험 29개
python3 scripts/make_og.py                      # 공유 카드 → docs/screenshots/og-cover.png
python3 -m http.server 8800                     # 로컬에서 화면 열기
```

## 만든 과정 (AI와 대화해 만든)

낱말 그대로만 찾는 초안은 100통 중 40통만 맞히고 60통을 미분류로 남겼다 — “도장 하나 떼러 왔는데요”, “새 집으로 주소 옮기려고요”를 잡지 못했다. 질문 100건의 말투를 보고 동의어(도장·이사·뽑다·딱지…)를 키워드 길이 점수로 묶어 100/100으로 올렸고, 규칙에 없던 새 말투 12건으로 다시 시험하니 9건 정확·3건 미분류·오분류 0건이었다(모르면 미분류로 남긴다). 안내문은 A4 비율(210:297)에 7항목을 큰 글씨로 넣고, Playwright 인쇄 PDF의 쪽수(1쪽)와 높이(1122.5px, 넘침 0px)를 재 확인했다. 전체 기록은 [BENCHMARK_REPORT.md](BENCHMARK_REPORT.md) · [EVIDENCE.md](EVIDENCE.md).

## 한계·면책

가상 통화 100건과 우리가 만든 정답 분류로 잰 내부 실측이며 실제 주민 상담 기록·민원 감소 효과가 아니다. 안내 문구(준비물·처리 기관·수수료·운영 시간)는 일반 초안이라 지자체 조례와 당일 운영에 따라 달라지고, 게시 전 담당자가 기관 기준으로 확인해야 하며 법률·행정 자문이 아니다. 분류는 키워드 규칙이라 새 말투는 미분류로 남을 수 있고(새 표현 12건 중 3건 미분류), 3시간→10분은 1건 45초·1질문 15분 읽기·작성과 검토 8분·인쇄 2분이라는 가정에 기댄 추정이다. QR 그림은 만들지 않고 자리와 주소만 제공하며, 개인정보를 다루지 않는다.

## 경계

- 서버·외부 API·키·유료 크레딧 0. 브라우저에서 결정적으로 실행된다.
- 실제 통화 기록을 넣는 기능·발송·결제·계약 대행을 하지 않는다.
- 데이터에 이름·전화번호·주소·주민등록번호 같은 개인정보는 없다.

MIT License · 2026 송창기
