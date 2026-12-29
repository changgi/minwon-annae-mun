// app.js — 민원 안내문 화면. engine/minwon-engine.js(화면·벤치마크 공용)만 부른다.
// 외부 API·키 없음. 데이터는 같은 저장소의 data/*.json · reports/benchmark.json (가상 통화 100건).
import {
  classifyAll, analyze, buildPoster, scriptFor, posterText, callSummary, POSTER_NOTE,
} from "../engine/minwon-engine.js";

const state = {
  calls: null, items: null, bench: null, classified: null,
  analysis: null, poster: null, activeScript: null, filter: "all", rows: [],
};

function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === "class") e.className = v;
    else if (k === "text") e.textContent = v;
    else if (k.startsWith("on") && typeof v === "function") e.addEventListener(k.slice(2), v);
    else if (v === true) e.setAttribute(k, "");
    else if (v !== false && v != null) e.setAttribute(k, v);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    e.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return e;
}

const $ = (id) => document.getElementById(id);
const pct1 = (x) => `${(x * 100).toFixed(1)}%`;

function readInputs() {
  return { officeName: $("inp-office").value, url: $("inp-url").value, dateText: "2026-12-29" };
}

function buildPosterNow() {
  state.poster = buildPoster(state.analysis, state.items, readInputs());
  renderPoster(state.poster);
}

function renderPoster(poster) {
  $("poster-office").textContent = poster.officeName;
  $("poster-sub").textContent = poster.subtitle;
  $("poster-url-text").textContent = poster.url || "안내 주소를 입력하면 여기에 적힙니다";
  $("poster-note").textContent = poster.note || POSTER_NOTE;
  $("poster-date").textContent = poster.dateText;
  const list = $("poster-list");
  list.textContent = "";
  poster.entries.forEach((e, i) => {
    list.append(h("li", { class: `poster-item${i === poster.entries.length - 1 ? " wide" : ""}` },
      h("span", { class: "poster-rank", "aria-hidden": "true" }, String(e.rank)),
      h("div", {},
        h("div", { class: "poster-big" }, e.big),
        h("p", { class: "poster-line" }, e.line),
        h("p", { class: "poster-meta" }, `준비물: ${e.prepare} · 어디서: ${e.where}`),
      ),
    ));
  });
}

function renderTop7() {
  const wrap = $("top7-list");
  wrap.textContent = "";
  const max = Math.max(...state.analysis.repeated7.map((u) => u.count), 1);
  for (const u of state.analysis.repeated7) {
    wrap.append(h("div", { class: "top7-row" },
      h("span", { class: "top7-no" }, String(u.rank)),
      h("span", { class: "top7-name" }, u.label),
      h("div", { class: "bar", role: "img", "aria-label": `${u.label} ${u.count}통` }, h("i", { style: `width:${Math.round((u.count / max) * 100)}%` })),
      h("span", { class: "top7-val" }, `${u.count}통 ${pct1(u.share)}`),
    ));
  }
}

function renderScriptTabs() {
  const tabs = $("script-tabs");
  tabs.textContent = "";
  for (const u of state.analysis.repeated7) {
    tabs.append(h("button", {
      type: "button", role: "tab", id: `tab-${u.id}`, "aria-selected": String(state.activeScript === u.id), "aria-controls": "script-panel",
      onclick: () => { state.activeScript = u.id; renderScriptTabs(); renderScript(); },
    }, `${u.rank}. ${u.label}`));
  }
}

function renderScript() {
  const sc = scriptFor(state.activeScript, state.items, state.analysis);
  if (!sc) return;
  $("script-title").textContent = `${sc.label} — 전화 ${sc.count}통`;
  const steps = $("script-steps");
  steps.textContent = "";
  for (const s of sc.steps) {
    steps.append(h("li", {}, h("span", { class: "step-name" }, s.name), h("span", { class: "step-text" }, s.text)));
  }
  const faq = $("script-faq");
  faq.textContent = "";
  for (const q of sc.topQuestions) faq.append(h("li", {}, `“${q.question}”${q.count > 1 ? ` (${q.count}회)` : ""}`));
  if (!sc.topQuestions.length) faq.append(h("li", {}, "자주 들은 질문이 없습니다."));
}

function renderCalls() {
  const body = $("call-body");
  body.textContent = "";
  const rows = state.filter === "all" ? state.rows : state.rows.filter((r) => r.predicted === state.filter);
  for (const r of rows) {
    body.append(h("tr", {},
      h("td", {}, r.id),
      h("td", {}, r.time),
      h("td", {}, r.question),
      h("td", {}, r.predictedLabel),
      h("td", {}, r.truthLabel),
      h("td", {}, h("span", { class: `pill ${r.correct ? "ok" : "bad"}` }, r.correct ? "일치" : "불일치")),
      h("td", { class: "num" }, String(r.durationSec)),
    ));
  }
  $("call-count-note").textContent = `${rows.length}통 표시 / 전체 ${state.rows.length}통`;
}

function renderBench() {
  const b = state.bench;
  if (!b) return;
  $("stat-calls").textContent = String(b.corpus.calls);
  $("stat-share").textContent = pct1(b.after.top7Share);
  $("stat-poster").textContent = "1장";
  $("stat-acc").textContent = `${Math.round(b.after.accuracy * 100)}%`;
  $("stat-time").textContent = `${b.before.manualHoursAssumed}시간 → ${b.after.afterMinutesTarget}분`;

  const body = $("bench-body");
  body.textContent = "";
  body.append(h("tr", {},
    h("td", {}, "단순 규칙 — 낱말 그대로만 찾기"),
    h("td", {}, `${pct1(b.before.accuracy)} (${b.before.correct}/${b.corpus.calls})`),
    h("td", {}, `${b.before.unclassified}통`),
    h("td", {}, "없음"),
    h("td", {}, `${b.before.manualHoursAssumed}시간(가정)`),
  ));
  body.append(h("tr", { class: "best" },
    h("td", {}, "민원 안내문 (engine/minwon-engine.js)"),
    h("td", {}, `${pct1(b.after.accuracy)} (${b.after.correct}/${b.corpus.calls})`),
    h("td", {}, `${b.after.unclassified}통`),
    h("td", {}, `A4 ${b.after.posterEntries}종 1장 · 스크립트 ${b.after.scripts}종`),
    h("td", {}, `${b.after.afterMinutesTarget}분(검토+인쇄)`),
  ));

  $("b-share").textContent = pct1(b.after.top7Share);
  document.querySelector("#bench-cards .bench-card:nth-child(1) small").textContent = `${b.after.top7Count}통 / ${b.corpus.calls}통`;
  $("b-durshare").textContent = pct1(b.after.top7DurationShare);
  $("b-pages").textContent = b.after.posterPages ? `${b.after.posterPages}쪽` : "—";
  document.querySelector("#bench-cards .bench-card:nth-child(3) small").textContent = b.after.posterHeightPx ? `높이 ${b.after.posterHeightPx}px / A4 ${b.after.a4HeightPx}px` : "인쇄 PDF 실측";
  $("b-holdout").textContent = `${b.holdout.correct} / ${b.holdout.total}`;
  document.querySelector("#bench-cards .bench-card:nth-child(4) small").textContent = `미분류 ${b.holdout.unclassified} · 오분류 ${b.holdout.wrong}`;
  $("b-ms").textContent = `${b.timing.analyzeMedianMs} ms`;
  document.querySelector("#bench-cards .bench-card:nth-child(5) small").textContent = `50회 반복 · p95 ${b.timing.analyzeP95Ms}ms`;
  $("b-time").textContent = `${b.before.manualHoursAssumed}시간 → ${b.after.afterMinutesTarget}분`;
  document.querySelector("#bench-cards .bench-card:nth-child(6) small").textContent = `수작업 ${b.before.manualMinutesAssumed}분은 가정`;

  const rank = $("rank-body");
  rank.textContent = "";
  for (const u of b.analysis.repeated7) {
    rank.append(h("tr", {},
      h("td", {}, String(u.rank)),
      h("td", {}, u.label),
      h("td", { class: "num" }, String(u.count)),
      h("td", { class: "num" }, pct1(u.share)),
      h("td", { class: "num" }, String(u.durationSec)),
    ));
  }

  const cells = document.querySelectorAll(".strip-cell .strip-v");
  if (cells.length === 4) {
    const vals = [
      [`${b.corpus.calls}통`, "안내문 1장"],
      [`${b.after.top7Count}통`, pct1(b.after.top7Share)],
      [pct1(b.before.accuracy), pct1(b.after.accuracy)],
      [`${b.before.manualHoursAssumed}시간`, `${b.after.afterMinutesTarget}분`],
    ];
    cells.forEach((c, i) => {
      const [before, after] = vals[i];
      c.textContent = "";
      c.append(h("s", {}, before), document.createTextNode(` → ${after}`));
    });
  }
}

function renderAll() {
  buildPosterNow();
  renderTop7();
  renderScriptTabs();
  renderScript();
  renderCalls();
}

async function loadJson(path) {
  const r = await fetch(path, { cache: "no-cache" });
  if (!r.ok) throw new Error(`${path} ${r.status}`);
  return r.json();
}

async function init() {
  try {
    const [callsPayload, items, bench] = await Promise.all([
      loadJson("./data/calls.json"), loadJson("./data/categories.json"), loadJson("./reports/benchmark.json"),
    ]);
    state.calls = callsPayload.calls;
    state.items = items;
    state.bench = bench;
    state.classified = classifyAll(state.calls, state.items);
    state.analysis = analyze(state.classified, state.items);
    state.rows = state.classified.map((c) => callSummary(c, state.items));
    state.activeScript = state.analysis.repeated7[0].id ?? null;

    const filter = $("sel-filter");
    filter.textContent = "";
    filter.append(h("option", { value: "all" }, `전체 ${state.calls.length}통`));
    for (const u of state.analysis.repeated7) filter.append(h("option", { value: u.id }, `${u.rank}. ${u.label} (${u.count}통)`));
    for (const u of state.analysis.others) filter.append(h("option", { value: u.id }, `${u.label} (${u.count}통)`));

    renderBench();
    renderAll();
    $("load-note").textContent = `가상 통화 ${state.calls.length}통을 분석했어요 — 반복 7종이 ${state.analysis.top7Count}통(${pct1(state.analysis.top7Share)}), 미분류 ${state.analysis.unknown}통. 기관 이름과 주소를 바꾸면 안내문이 바로 바뀝니다.`;
    $("btn-build").disabled = false;
    $("result-sub").textContent = `가상 통화 ${state.calls.length}통 · 반복 질문 7종 ${state.analysis.top7Count}통(${pct1(state.analysis.top7Share)}) · 안내문 1장 · 스크립트 7종`;
    const badges = $("result-badges");
    badges.textContent = "";
    badges.append(h("span", { class: "badge ok" }, `분류 ${state.analysis.total - state.analysis.unknown}/${state.analysis.total}`));
    badges.append(h("span", { class: "badge navy" }, `반복 7종 ${pct1(state.analysis.top7Share)}`));
    badges.append(h("span", { class: "badge" }, "A4 1장"));
  } catch (err) {
    $("load-note").textContent = `데이터를 불러오지 못했어요: ${err.message}`;
  }
}

$("controls").addEventListener("submit", (e) => {
  e.preventDefault();
  if (!state.analysis) return;
  buildPosterNow();
  $("load-note").textContent = "안내문을 다시 만들었어요. A4 인쇄를 누르면 게시용 한 장이 인쇄됩니다.";
});
$("inp-office").addEventListener("input", () => { if (state.analysis) buildPosterNow(); });
$("inp-url").addEventListener("input", () => { if (state.analysis) buildPosterNow(); });
$("btn-print").addEventListener("click", () => window.print());
$("btn-copy").addEventListener("click", async () => {
  if (!state.poster) return;
  try {
    await navigator.clipboard.writeText(posterText(state.poster));
    $("load-note").textContent = "안내문 문구를 복사했어요. 문자·메신저·게시판에 붙여 넣어 보세요.";
  } catch {
    $("load-note").textContent = "클립보드에 접근할 수 없어요. 안내문을 직접 선택해 복사해 주세요.";
  }
});
$("sel-filter").addEventListener("change", (e) => { state.filter = e.target.value; renderCalls(); });
$("btn-build").disabled = true;

init();
