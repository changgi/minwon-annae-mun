# minwon-annae-mun — 디자인 규칙 (DESIGN.md)

> 화면의 색 · 글꼴 · 간격 · 컴포넌트를 이 문서의 토큰만으로 정한다. 토큰은 `app/styles.css` 의 `:root` 에 있다.
> 최종 갱신: 2026-12-29

## 색 (Color)

- 관공서 게시판 팔레트: 한지 바탕 `--bg #f4f1ea` · 카드 `--surface #fffef9` · 보조 바탕 `--surface-2 #e9e3d6`, 글자 `--ink #1c2430`, 보조 글자 `--muted #5a6472`, 헤어라인 `--line #d8d0c0` · `--line-strong #b9ae99`.
- 주색은 관청 남색: `--navy #14335a` · `--navy-ink #0f2745` · `--navy-soft #dde7f2`. 강조는 주홍 하나: `--accent #c8471c` · `--accent-ink #a2370f` · `--accent-soft #fbe4d8`.
- 상태색: 통과·일치 `--ok #1d5c44`(`--ok-soft #dcefe6`), 주의(가상 샘플 안내) `--warn #6e4a00`(`--warn-soft #fbeccb`).
- 상단 바·게시판 카드·푸터는 `--header-bg #14335a` 에 크림 글자 `--header-ink #f6f2e8`. 그라데이션·번지는 그림자·유리 효과는 쓰지 않는다(게시판 카드의 6px 단색 그림자 한 곳만).

## 글꼴 (Font)

- 제목: `--serif` (Nanum Myeongjo → Noto Serif KR → Apple SD Gothic Neo → Georgia). 굵기 700, 자간 −0.01em, `word-break: keep-all`.
- 본문: `--sans` (Apple SD Gothic Neo → Malgun Gothic → Noto Sans KR → system-ui). 16px / 줄 높이 1.65 / 굵기 400. 700px 이하 15.5px.
- 코드·번호·시각: `--mono` (ui-monospace 계열). 12–13px.
- 크기 단계: h1 `clamp(30px, 4.6vw, 50px)`, 섹션 h2 `clamp(24px, 3.2vw, 34px)`, 결과 제목 26px, 카드 제목 18–19px. 안내문(A4)은 오피스 15px · 제목 40px · 항목 제목 23px · 한 줄 13.5px · 준비물 11.5px — 큰 글씨를 우선하고 종이 한 장 안에 들어가게 한다. 외부 웹폰트를 내려받지 않는다.

## 간격 (Spacing)

- 4px 눈금: 4 · 6 · 8 · 10 · 12 · 14 · 16 · 18 · 20 · 24 · 32 · 40 · 44px. 카드 안 여백 14–22px, 카드 사이 12px, 섹션 사이 40px.
- 본문 폭 최대 1200px, 좌우 여백 24px(700px 이하 16px). 960px 이하에서 두 단 → 한 단, 390px 에서 가로 넘침 0(`overflow-x: clip`).
- 모서리: 입력·작은 요소 6–8px, 카드 10–12px. 알약(999px) 반지름은 순위 동그라미(34px)에만 쓴다.

## 컴포넌트 (Component)

- **버튼** `.btn` — 최소 높이 44px, 8px 모서리, 1px 헤어라인. 변형: `primary`(남색 — 안내문 만들기), `ghost`(투명 — A4 인쇄·문구 복사). 호버는 색·테두리만(0.16s).
- **입력** — 기관 이름·QR 링크 주소: `<input type="text">` 높이 44px, 라벨 연결, 안내 문구(`.hint`)는 12.5px 보조 글자.
- **게시판 카드** `.board-card` — 첫 화면 요약: 오늘의 게시판, 전화 100통, 반복 7종 비중·안내문 1장·분류 정확도·3시간 → 10분.
- **A4 안내문** `.poster` — 흰 종이, `aspect-ratio: 210 / 297`(화면) · `210mm × 297mm`(인쇄). 머리말(기관 이름·제목 40px·부제), 2열 7항목(`.poster-item`: 남색 순위 원 34px + 항목 제목 23px + 한 줄 안내 + 준비물·어디서), 마지막 항목은 두 열 전체(`.wide`). 꼬리말: 점선 QR 자리(`.qr-box` 46px) + 안내 주소 + 기준 문구 + 날짜. 700px 이하에서는 1열·비율 해제로 읽기만 한다.
- **반복 질문 막대** `.top7-row` — 순번(모노) · 이름 · 남색 막대(`.bar i` 너비 = 최대 대비 비율) · `15통 15.0%`.
- **스크립트** `.script-tabs` 7버튼(선택 시 남색) + `.script-panel`: 제목, 4단계(`.step-name` 주홍 옅은 바탕 + 본문), 자주 들은 질문 목록.
- **통화 표** `.bench-table` — 헤어라인만, 머리글 sticky, 100행을 420px 안에서 스크롤. 일치/불일치 `.pill.ok/.bad`.
- **배지** `.badge` — ok / navy / 기본 3종, 6px 모서리, 12px 굵기 700.

## 접근성 (Accessibility)

- 본문 대비 4.5:1 이상(`--ink #1c2430` on `--surface #fffef9` 약 15:1, `--muted #5a6472` on `--surface` 약 5.9:1, `#fff` on `--navy #14335a` 약 12:1, `--accent-ink #a2370f` on `--accent-soft #fbe4d8` 약 5.6:1, `--header-ink` on `--navy` 약 11:1).
- 키보드 초점 표시 `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }`, 본문 건너뛰기 링크, `role="tablist"`/`aria-selected`(스크립트 탭), `aria-live="polite"`(결과), `role="status"`(불러오기 안내), `role="img"` + `aria-label`(막대).
- `<h1>` 은 화면에 하나. 모든 입력에 연결된 라벨. 버튼·링크·입력·선택·요약의 터치 높이 44px 이상(`touch-action: manipulation`).
- `prefers-reduced-motion: reduce` 에서 전환·스크롤 애니메이션을 끈다. 이미지 없음(QR 그림도 넣지 않음).
- 인쇄(`@page { size: A4; margin: 0 }`)에서는 안내문 하나만 210×297mm 로 남기고 나머지를 숨긴다.
