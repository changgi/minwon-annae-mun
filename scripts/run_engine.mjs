// run_engine.mjs — 브라우저와 같은 engine/minwon-engine.js 를 Node 로 돌려 분류·집계·안내문·스크립트와 시간을 잰다.
// stdin: { calls, items, holdout, repeats }
// stdout: { predictions, holdoutPredictions, analysis, poster, timing }
import fs from "node:fs";
import { classify, classifyAll, analyze, buildPoster, scriptFor, posterText } from "../engine/minwon-engine.js";

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const calls = input.calls;
const items = input.items;
const holdout = input.holdout || [];
const repeats = input.repeats || 50;

const classified = classifyAll(calls, items);
const predictions = {};
for (const c of classified) predictions[c.id] = c.predicted;

const holdoutPredictions = holdout.map((h) => ({ category: h.category, question: h.question, predicted: classify(h.question, items).id }));

let analysis = null;
const times = [];
for (let i = 0; i < repeats; i += 1) {
  const s = performance.now();
  analysis = analyze(classified, items);
  const poster = buildPoster(analysis, items, { officeName: "○○동 주민센터", url: "https://example.go.kr/minwon" });
  for (const u of analysis.repeated7) scriptFor(u.id, items, analysis);
  posterText(poster);
  times.push(performance.now() - s);
}
const poster = buildPoster(analysis, items, { officeName: "○○동 주민센터", url: "https://example.go.kr/minwon" });
const scripts = analysis.repeated7.map((u) => scriptFor(u.id, items, analysis));

process.stdout.write(JSON.stringify({
  predictions,
  holdoutPredictions,
  analysis: {
    total: analysis.total,
    totalDurationSec: analysis.totalDurationSec,
    unknown: analysis.unknown,
    top7Count: analysis.top7Count,
    top7Share: analysis.top7Share,
    top7DurationShare: analysis.top7DurationShare,
    repeated7: analysis.repeated7.map((u) => ({ id: u.id, label: u.label, count: u.count, share: u.share, durationSec: u.durationSec, rank: u.rank })),
    others: analysis.others.map((u) => ({ id: u.id, label: u.label, count: u.count, share: u.share })),
  },
  poster: { title: poster.title, subtitle: poster.subtitle, entries: poster.entries.length, url: poster.url },
  scripts: scripts.length,
  timing: { runs: times.length, timesMs: times },
}));
