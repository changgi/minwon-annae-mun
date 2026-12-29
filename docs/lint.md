# 에이전틱 저장소 표준 점검 — minwon-annae-mun

- 판정: **PASS** (100.0 / 100)
- 시각: 2026-12-29T16:30:05
- 실패: 없음

| 게이트 | 내용 | 배점 | 판정 | 근거 |
|---|---|---|---|---|
| RS-1 | PRODUCT.md — 문제·사용자·비목표·성공 지표 | 12 | PASS | 절 4/4 · 22줄 |
| RS-2 | DESIGN.md — 색·글꼴·간격·컴포넌트·접근성 | 10 | PASS | 절 5/5 · 32줄 |
| RS-3 | SECURITY.md — 자산·행위자·신뢰 경계·위협·비밀·신고 | 12 | PASS | 절 6/6 · 33줄 |
| RS-4 | verify 스킬 — name·실제 실행·스킵 규칙 | 10 | PASS | name=verify · 레시피 참조 · 스킵 규칙 · 실제 실행 |
| RS-5 | verify 레시피 — 스키마(빌드·실행·확인·시간·skip_policy) | 12 | PASS | checks 6 · build 1 · port 8800 · skip_policy fail |
| RS-6 | 수치 목표 — 숫자 시간 예산, 모호한 말 금지 | 8 | PASS | ready_ms=1500 · ci_p90_minutes=10 |
| RS-7 | 자리표시자 0 — TODO·{{…}}·TBD 남김 없음 | 10 | PASS | 자리표시자 0 |
| RS-8 | 주간 유지보수 — 체크박스 8개 이상, 6범주 | 10 | PASS | 체크박스 12개 · 범주 6/6 |
| RS-9 | 에이전트 연결 — AGENTS/CLAUDE 가 네 문서를 가리킴 | 8 | PASS | AGENTS.md 가 네 문서를 가리킴 |
| RS-10 | 비밀·개인정보 0 — 키·주민번호·휴대전화 없음 | 8 | PASS | 비밀·개인정보 0 |

| 파일 | 찾은 경로 |
|---|---|
| product | docs/PRODUCT.md |
| design | DESIGN.md |
| security | docs/SECURITY.md |
| verify_skill | .claude/skills/verify/SKILL.md |
| recipe | .claude/skills/verify/verify.recipe.json |
| weekly | docs/WEEKLY_MAINTENANCE.md |
