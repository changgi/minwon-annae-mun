# AGENTS.md — minwon-annae-mun

민원 안내문(주민센터 전화 100통의 절반, 같은 질문이었다 — 민원 안내문). 가상 통화 100건에서 반복 질문 7종을 뽑아 큰 글씨 A4 민원 안내문 1장·전화 응대 스크립트 7종·QR 링크 자리를 만드는 정적 웹앱.

## 빠른 명령

```bash
node --test tests/*.test.mjs                   # 단위 시험 (node:test)
python3 scripts/benchmark.py                   # 실측 → reports/benchmark.json
python3 scripts/benchmark.py --gate            # 게이트 8검사 (파일 안 씀)
python3 scripts/measure_poster.py --serve      # A4 인쇄 PDF 쪽수·높이 실측 → reports/poster_measure.json
python3 scripts/verify_doc_sync.py --gate      # 문서 수치 ↔ 실측 대조
python3 tests/e2e_ui.py --base http://127.0.0.1:8800 --serve --shots docs/screenshots   # 화면 시험 29개
python3 scripts/build_calls.py                 # 가상 통화 100건·새 표현·분류 기준 재생성
python3 scripts/make_og.py                     # 공유 카드 1200×630
python3 -m http.server 8800                    # 로컬 서버 (http://127.0.0.1:8800/)
```

## 작업 규칙

- 분류·집계·안내문·스크립트 로직은 `engine/minwon-engine.js` 한 곳에서만 바꾼다. 화면(`app/app.js`)과 벤치마크(`scripts/run_engine.mjs`)가 같은 파일을 부른다 — 한쪽에만 로직을 두지 않는다.
- 키워드나 분류 문구를 바꾸면 `scripts/benchmark.py` 의 `classify()`(같은 규칙의 파이썬 사본)도 함께 고치고 `python3 scripts/benchmark.py` 로 교차 불일치 0건을 확인한다. `BENCHMARK_REPORT.md` · `README.md` · `docs/PRODUCT.md` · `index.html` 수치를 함께 고친 뒤 `verify_doc_sync.py --gate` 로 확인한다.
- 안내문 문구를 늘리면 A4 한 쪽을 넘을 수 있다. `python3 scripts/measure_poster.py --serve` 로 쪽수 1 · 넘침 0px 을 다시 확인한다.
- 의존성 0 을 지킨다(Node 20+ 표준 라이브러리, 브라우저 표준 API). 외부 API·키·LLM 호출·결제를 추가하지 않는다.
- 데이터와 입력에서 온 문자열은 `textContent` / `setAttribute` 로만 화면에 넣는다(`innerHTML` 금지).
- 통화 기록은 **가상 샘플**이다. 실제 통화·개인정보(이름·전화번호·주소·주민등록번호)를 넣지 않는다. `data/calls.json` 의 `note` 와 화면 고지를 유지한다.
- 커밋 전 `node --test tests/*.test.mjs` · `benchmark.py --gate` · `verify_doc_sync.py --gate` 를 돌린다. 화면을 고쳤으면 화면 시험 29개도 돌린다.

<!-- agentic-repo-standard:start -->
## 원칙 문서와 verify (먼저 읽을 것)

판단이 갈리면 아래 문서가 기준이다. 새 기능 · 버그 수정 전에 읽는다.

- `docs/PRODUCT.md` — 무엇을 왜 만드는가, 하지 않는 것, 성공 지표
- `DESIGN.md` — 색 · 글꼴 · 간격 · 컴포넌트 · 접근성 규칙 (`design-md` 스킬)
- `docs/SECURITY.md` — 자산 · 행위자 · 신뢰 경계 · 위협(STRIDE) · 비밀 관리
- `.claude/skills/verify/SKILL.md` — 끝내기 전에 `verify.recipe.json` 대로 **실제로 실행**해 확인한다. 건너뜀은 통과가 아니다.
<!-- agentic-repo-standard:end -->
