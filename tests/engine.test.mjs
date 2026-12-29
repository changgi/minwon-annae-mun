// tests/engine.test.mjs — 민원 안내문 엔진 단위 시험(node:test). 외부 의존성 0.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  SCRIPT_STEPS, classify, classifyAll, analyze, buildPoster, scriptFor, posterText, callSummary,
} from "../engine/minwon-engine.js";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CALLS_RAW = JSON.parse(fs.readFileSync(path.join(ROOT, "data/calls.json"), "utf8"));
const ITEMS = JSON.parse(fs.readFileSync(path.join(ROOT, "data/categories.json"), "utf8"));
const HOLDOUT = JSON.parse(fs.readFileSync(path.join(ROOT, "data/holdout.json"), "utf8")).items;
const CALLS = CALLS_RAW.calls;
const CLASSIFIED = classifyAll(CALLS, ITEMS);
const ANALYSIS = analyze(CLASSIFIED, ITEMS);

test("가상 통화 100건 — 고유 번호·정답 분류·개인정보 필드 없음", () => {
  assert.equal(CALLS.length, 100);
  assert.equal(new Set(CALLS.map((c) => c.id)).size, 100);
  assert.ok(CALLS.every((c) => c.id && c.time && c.question && ITEMS[c.category] && c.durationSec > 0));
  assert.ok(CALLS_RAW.note.indexOf("가상") !== -1);
  const allowed = new Set(["id", "time", "question", "category", "durationSec", "predicted"]);
  for (const c of CLASSIFIED) for (const k of Object.keys(c)) assert.ok(allowed.has(k), `허용하지 않은 필드 ${k}`);
  assert.equal(JSON.stringify(CALLS_RAW).indexOf("010-"), -1);
});

test("반복 7종은 정확히 75통 — 전입 15 · 인감 13 · 등본 12 · 복지 11 · 쓰레기 9 · 주차 8 · 민방위 7", () => {
  const count = (id) => CALLS.filter((c) => c.category === id).length;
  assert.deepEqual([count("jeonin"), count("ingam"), count("deungbon"), count("bokji"), count("sseuregi"), count("jucha"), count("minbangwi")], [15, 13, 12, 11, 9, 8, 7]);
  assert.equal(Object.values(ITEMS).filter((v) => v.repeated).length, 7);
});

test("classify — 말투가 달라도 맞는 분류로 보낸다", () => {
  assert.equal(classify("도장 하나 떼러 왔는데요", ITEMS).id, "ingam");
  assert.equal(classify("새 집으로 주소 옮기려고 하는데요", ITEMS).id, "jeonin");
  assert.equal(classify("종량제 봉투 어디서 사요?", ITEMS).id, "sseuregi");
  assert.equal(classify("전입신고하고 등본도 같이 떼려는데요", ITEMS).id, "jeonin");
  assert.equal(classify("전입신고 하고 나서 확정일자도 받을 수 있나요?", ITEMS).id, "jeonin");
  assert.equal(classify("예비군이랑 민방위는 다른가요?", ITEMS).id, "minbangwi");
  assert.equal(classify("고지서 금액이 이상해서 확인하고 싶어요", ITEMS).id, "jibangse");
  assert.equal(classify("오늘 날씨가 어떤가요?", ITEMS).id, null);
  assert.equal(classify("오늘 날씨가 어떤가요?", ITEMS).label, "미분류");
});

test("100건 분류 — 모두 정확, 미분류 0", () => {
  const correct = CLASSIFIED.filter((c) => c.predicted === c.category).length;
  assert.equal(correct, 100);
  assert.equal(ANALYSIS.unknown, 0);
});

test("analyze — 반복 7종 75통(75.0%) · 통화 시간 75.3% · 순위 1~7", () => {
  assert.equal(ANALYSIS.total, 100);
  assert.equal(ANALYSIS.totalDurationSec, 11750);
  assert.equal(ANALYSIS.top7Count, 75);
  assert.equal(ANALYSIS.top7Share, 0.75);
  assert.equal(Math.round(ANALYSIS.top7DurationShare * 1000) / 1000, 0.753);
  assert.equal(ANALYSIS.repeated7.length, 7);
  assert.deepEqual(ANALYSIS.repeated7.map((u) => u.rank), [1, 2, 3, 4, 5, 6, 7]);
  assert.deepEqual(ANALYSIS.repeated7.map((u) => u.id), ["jeonin", "ingam", "deungbon", "bokji", "sseuregi", "jucha", "minbangwi"]);
  assert.equal(ANALYSIS.repeated7.reduce((s, u) => s + u.count, 0), 75);
  assert.equal(ANALYSIS.others.length, 5);
  assert.equal(ANALYSIS.repeated7[0].topQuestions.length, 2);
});

test("buildPoster — A4 안내문 항목 7개, 빈 기관 이름은 기본값", () => {
  const p = buildPoster(ANALYSIS, ITEMS, { officeName: "  ", url: "https://example.go.kr/minwon", dateText: "2026-12-29" });
  assert.equal(p.officeName, "○○동 주민센터");
  assert.equal(p.title, "자주 묻는 질문 TOP 7");
  assert.ok(p.subtitle.indexOf("75통(75%)") !== -1);
  assert.equal(p.entries.length, 7);
  assert.equal(p.entries[0].big, "전입신고");
  assert.ok(p.entries.every((e) => e.big && e.line && e.prepare && e.where));
  assert.equal(p.url, "https://example.go.kr/minwon");
});

test("scriptFor — 4단계(인사·확인·안내·마무리)와 자주 들은 질문", () => {
  assert.deepEqual(SCRIPT_STEPS, ["인사", "확인", "안내", "마무리"]);
  const s = scriptFor("jeonin", ITEMS, ANALYSIS);
  assert.equal(s.label, "전입신고");
  assert.deepEqual(s.steps.map((x) => x.name), SCRIPT_STEPS);
  assert.ok(s.steps.every((x) => x.text.length > 5));
  assert.equal(s.count, 15);
  assert.equal(s.topQuestions.length, 2);
  assert.equal(scriptFor("nope", ITEMS, ANALYSIS), null);
});

test("posterText — 7항목·주소·기준 문구가 한 글에 담긴다", () => {
  const p = buildPoster(ANALYSIS, ITEMS, { officeName: "○○동 주민센터", url: "https://example.go.kr/minwon" });
  const text = posterText(p);
  assert.ok(text.indexOf("자주 묻는 질문 TOP 7") !== -1);
  for (const e of p.entries) assert.ok(text.indexOf(e.big) !== -1);
  assert.ok(text.indexOf("https://example.go.kr/minwon") !== -1);
  assert.ok(text.indexOf("가상 통화 100건") !== -1);
});

test("callSummary — 100건 모두 일치로 표시된다", () => {
  const rows = CLASSIFIED.map((c) => callSummary(c, ITEMS));
  assert.equal(rows.length, 100);
  assert.equal(rows.filter((r) => r.correct).length, 100);
  assert.equal(rows[0].predictedLabel, rows[0].truthLabel);
});

test("새 표현 12건 — 정확 9 · 미분류 3 · 오분류 0", () => {
  const res = HOLDOUT.map((h) => ({ ...h, pred: classify(h.question, ITEMS).id }));
  assert.equal(res.filter((r) => r.pred === r.category).length, 9);
  assert.equal(res.filter((r) => !r.pred).length, 3);
  assert.equal(res.filter((r) => r.pred && r.pred !== r.category).length, 0);
});

test("같은 입력이면 항상 같은 결과다", () => {
  const again = analyze(classifyAll(CALLS, ITEMS), ITEMS);
  assert.equal(JSON.stringify(again), JSON.stringify(ANALYSIS));
  const p1 = buildPoster(ANALYSIS, ITEMS, { officeName: "○○동 주민센터" });
  const p2 = buildPoster(ANALYSIS, ITEMS, { officeName: "○○동 주민센터" });
  assert.equal(JSON.stringify(p1), JSON.stringify(p2));
});
