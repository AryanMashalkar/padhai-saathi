// Runs the app's own modules in Node for test_brain.py. Reads JSON on stdin, writes JSON on stdout.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { makeBrain } from "../src/brain.mjs";
import { SUGGEST, SUGGEST_ANY } from "../src/faq.mjs";
import { makePractice, hintFor, givesAway, SAFE_HINT } from "../src/practice.mjs";

const makeEngine = createRequire(import.meta.url)("../../phone/engine.js");
const { data, sentences, asked, replies } = JSON.parse(readFileSync(0, "utf-8"));
const laptopOnly = makeBrain({ ...data.brain, extraCards: [], appUnsafe: null }), app = makeBrain(data.brain);
const brain = sentences.map((s) => ({ plain: app.plainWords(s), unsafe: app.isUnsafe(s), words: app.words(s), laptop: laptopOnly.answer(s), app: app.answer(s) }));

const hints = data.items.map((item) => {
  const hint = hintFor(item, data.hints), answer = item.options.find((o) => o.id === item.answer).text;
  return { item: item.id, answer, hint, leaks: givesAway(hint, answer), fallback: hint === SAFE_HINT };
});

let seed = 7;
const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const practice = [];
for (const skill of data.skills.filter((s) => data.items.some((i) => i.skill === s.id))) {
  for (const accuracy of [1, 0.6, 0.25, 0]) {
    const p = makePractice(data, makeEngine, skill.id);
    const seen = [];
    for (let n = 0; n < 40; n++) {
      const item = p.next();
      const right = item.options.find((o) => o.id === item.answer);
      p.record(item, random() < accuracy ? right : item.options.filter((o) => o !== right)[Math.floor(random() * (item.options.length - 1))]);
      seen.push(item.skill);
      p.diagnose().explanation.mr.trim();
    }
    practice.push({ skill: skill.id, accuracy, first: seen[0], skills: [...new Set(seen)] });
  }
}
const lesson = (asked || []).map(([skill, q]) => app.answer(q, skill));
// the teacher's own replies: the given questions, every sentence, and every question she offers as a button
const reply = (replies || []).map(([skill, q]) => app.reply(q, skill));
const all = sentences.map((s) => app.reply(s));
const offered = [...Object.entries(SUGGEST), ...[["", SUGGEST_ANY]]].flatMap(([skill, list]) => list.map((q) => ({ skill, q, got: app.reply(q, skill || undefined) })));
console.log(JSON.stringify({ brain, hints, practice, lesson, reply, all, offered }));
