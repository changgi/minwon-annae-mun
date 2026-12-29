# verify 결과 — minwon-annae-mun (static)

- 판정: **PASS** · 1.36초

## 빌드

| 명령 | 코드 | 초 | 결과 |
|---|---|---|---|
| `node --check engine/minwon-engine.js && node --check app/app.js && node --check scripts/run_engine.mjs` | 0 | 0.413 | OK |

## 실행 · 준비

- 명령: `python3 -m http.server 8800 --bind 127.0.0.1` → http://127.0.0.1:8800/index.html
- 준비됨: True · 준비 시간 209 ms

## 확인

| 이름 | 코드 | 결과 | 근거 |
|---|---|---|---|
| index-200 | 0 | OK | ok |
| engine-200 | 0 | OK | ok |
| calls-200 | 0 | OK | ok |
| unit-tests | 0 | OK | ok |
| benchmark-gate | 0 | OK | ok |
| doc-sync | 0 | OK | ok |

## 수치 목표(budgets)

| 목표 | 한도 | 잰 값 | 판정 |
|---|---|---|---|
| ready_ms | 1500 | 209 | OK |

못 잰 목표(통과로 세지 않음): ci_p90_minutes
