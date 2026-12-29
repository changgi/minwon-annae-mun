// minwon-engine.js — 민원 안내문 엔진: 질문 분류 · 반복 질문 집계 · A4 안내문 초안 · 전화 응대 스크립트.
// 화면(app/app.js)과 Node 벤치마크(scripts/run_engine.mjs)가 같은 파일을 쓴다.
// 외부 호출 없음. 같은 통화 100건이면 항상 같은 결과가 나온다.

export const SCRIPT_STEPS = ["인사", "확인", "안내", "마무리"];
export const POSTER_TITLE = "자주 묻는 질문 TOP 7";
export const POSTER_NOTE = "가상 통화 100건 분석 기준 · 게시 전 담당자가 기관 기준으로 확인";

const round4 = (x) => Math.round(x * 10000) / 10000;

function hasIn(s, k) {
  return String(s).indexOf(k) !== -1;
}

/**
 * 질문 한 건을 분류한다. 키워드 길이 합이 가장 큰 분류로 보내고, 하나도 없으면 unknown 이다.
 * @param {string} question
 * @param {object} items data/categories.json
 */
export function classify(question, items) {
  const q = String(question || "").replace(/\s+/g, " ").trim();
  let best = null;
  for (const id of Object.keys(items)) {
    const kws = items[id].keywords || [];
    let score = 0;
    const matched = [];
    for (const k of kws) {
      if (hasIn(q, k)) { score += k.length; matched.push(k); }
    }
    if (score > 0 && (!best || score > best.score)) best = { id, score, matched };
  }
  if (!best) return { id: null, label: "미분류", score: 0, matched: [] };
  return { id: best.id, label: items[best.id].label, score: best.score, matched: best.matched };
}

/** 통화 기록 전체에 예측 분류를 붙여 돌려준다(원본 변형 없음). */
export function classifyAll(calls, items) {
  return calls.map((c) => ({ ...c, predicted: classify(c.question, items).id }));
}

function topQuestions(list, n) {
  const m = new Map();
  for (const c of list) m.set(c.question, (m.get(c.question) || 0) + 1);
  return [...m.entries()].map(([question, count]) => ({ question, count })).sort((a, b) => b.count - a.count || a.question.localeCompare(b.question)).slice(0, n);
}

/**
 * 통화 100건을 집계한다.
 * @returns {{total:number, totalDurationSec:number, units:object[], repeated7:object[], others:object[], unknown:number, top7Share:number, top7DurationShare:number}}
 */
export function analyze(calls, items) {
  const order = Object.keys(items);
  const total = calls.length;
  let totalDurationSec = 0;
  const byId = new Map(order.map((id) => [id, { id, label: items[id].label, short: items[id].short, repeated: !!items[id].repeated, count: 0, durationSec: 0, list: [] }]));
  let unknown = 0;
  let unknownDuration = 0;
  for (const c of calls) {
    totalDurationSec += c.durationSec || 0;
    const id = c.predicted === undefined ? classify(c.question, items).id : c.predicted;
    if (!id || !byId.has(id)) { unknown += 1; unknownDuration += c.durationSec || 0; continue; }
    const u = byId.get(id);
    u.count += 1;
    u.durationSec += c.durationSec || 0;
    u.list.push(c);
  }
  const units = [...byId.values()].map((u) => ({
    id: u.id, label: u.label, short: u.short, repeated: u.repeated, count: u.count,
    share: total ? round4(u.count / total) : 0,
    durationSec: u.durationSec,
    durationShare: totalDurationSec ? round4(u.durationSec / totalDurationSec) : 0,
    topQuestions: topQuestions(u.list, 2),
  }));
  const repeated = units.filter((u) => u.repeated).sort((a, b) => b.count - a.count || order.indexOf(a.id) - order.indexOf(b.id));
  const repeated7 = repeated.map((u, i) => ({ ...u, rank: i + 1 }));
  const others = units.filter((u) => !u.repeated).sort((a, b) => b.count - a.count || order.indexOf(a.id) - order.indexOf(b.id));
  const top7Count = repeated7.reduce((s, u) => s + u.count, 0);
  const top7Dur = repeated7.reduce((s, u) => s + u.durationSec, 0);
  return {
    total, totalDurationSec,
    units, repeated7, others, unknown,
    unknownDuration, unknownDurationSec: unknownDuration,
    top7Count,
    top7Share: total ? round4(top7Count / total) : 0,
    top7DurationShare: totalDurationSec ? round4(top7Dur / totalDurationSec) : 0,
  };
}

/** A4 게시용 안내문 한 장의 데이터. entries 는 반복 질문 7종(많은 순). */
export function buildPoster(analysis, items, opts = {}) {
  const officeName = (opts.officeName || "○○동 주민센터").trim() || "○○동 주민센터";
  const url = (opts.url || "").trim();
  const entries = analysis.repeated7.map((u) => {
    const meta = items[u.id];
    return {
      rank: u.rank, id: u.id, big: meta.big, line: meta.line, prepare: meta.prepare, where: meta.where,
      count: u.count, share: u.share,
    };
  });
  return {
    officeName, url,
    title: POSTER_TITLE,
    subtitle: `전화 100통 중 ${analysis.top7Count}통(${Math.round(analysis.top7Share * 100)}%)이 이 7가지를 물었습니다`,
    entries,
    note: POSTER_NOTE,
    dateText: opts.dateText || "2026-12-29",
  };
}

/** 전화 응대 스크립트 — 분류 하나의 4단계(인사·확인·안내·마무리) + 자주 들은 질문 2개. */
export function scriptFor(id, items, analysis) {
  const meta = items[id];
  if (!meta) return null;
  const unit = analysis.units.find((u) => u.id === id);
  return {
    id,
    label: meta.label,
    steps: SCRIPT_STEPS.map((name, i) => ({ name, text: meta.script[i] || "" })),
    topQuestions: unit ? unit.topQuestions : [],
    count: unit ? unit.count : 0,
  };
}

/** 안내문 문구를 문자·메신저로 붙여 넣을 수 있는 글 한 장으로. */
export function posterText(poster) {
  const lines = [`[${poster.officeName}] ${poster.title}`, poster.subtitle, ""];
  for (const e of poster.entries) {
    lines.push(`${e.rank}. ${e.big} — ${e.line}`);
    lines.push(`   준비물: ${e.prepare} / 어디서: ${e.where}`);
  }
  lines.push("");
  if (poster.url) lines.push(`온라인 안내: ${poster.url}`);
  lines.push(poster.note);
  return lines.join("\n");
}

/** 전체 통화 기록 표에 쓸 요약 한 줄. */
export function callSummary(call, items) {
  const pred = call.predicted === undefined ? classify(call.question, items).id : call.predicted;
  return {
    id: call.id, time: call.time, question: call.question,
    predicted: pred, predictedLabel: pred ? items[pred].label : "미분류",
    truthLabel: items[call.category] ? items[call.category].label : call.category,
    correct: pred === call.category,
    durationSec: call.durationSec,
  };
}
