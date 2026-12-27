// Practice for one lesson. The next question and the diagnosis come from phone/engine.js, unchanged.
const DIGITS = "०१२३४५६७८९";
const WORDS = { एक: "1", दोन: "2", तीन: "3", चार: "4", पाच: "5", सहा: "6", सात: "7", आठ: "8", नऊ: "9", दहा: "10", वीस: "20", शंभर: "100" };
const EDGE = "[\\s.,?!:;=+×÷−–।()‘’'\"-]";

const flat = (t) => String(t).normalize("NFC").toLowerCase().replace(/[०-९]/g, (d) => DIGITS.indexOf(d))
  .split(new RegExp(`(${EDGE}+)`)).map((w) => WORDS[w] || w).join("");

// Does the hint say the answer? Number words, both kinds of digits and Marathi word endings count.
export function givesAway(hint, answer) {
  const esc = flat(answer).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // सूर्याचा says सूर्य: a longer Marathi or Hindi word may follow on from the answer
  const end = /^[\u0900-\u0963]{3,}$/.test(flat(answer)) ? "" : `($|${EDGE})`;
  return new RegExp(`(^|${EDGE})${esc}${end}`).test(flat(hint));
}

export const SAFE_HINT = "पुन्हा सावकाश विचार कर. अडले तर शिक्षकांना विचार.";

export function hintFor(item, hints) {
  const right = item.options.find((o) => o.id === item.answer).text;
  const hint = hints[item.skill];
  return hint && !givesAway(hint, right) ? hint : SAFE_HINT;
}

export function makePractice(data, makeEngine, skillId) {
  const byId = Object.fromEntries(data.skills.map((s) => [s.id, s]));
  const chain = new Set();
  const walk = (id) => { if (!chain.has(id)) { chain.add(id); byId[id].prerequisites.forEach(walk); } };
  walk(skillId);
  const skill = byId[skillId];
  const items = data.items.filter((i) => chain.has(i.skill));
  const full = makeEngine({ skills: data.skills.filter((s) => chain.has(s.id)), items, misconceptions: data.misconceptions });
  const alone = makeEngine({ skills: [{ ...skill, prerequisites: [] }], items: items.filter((i) => i.skill === skillId), misconceptions: data.misconceptions });
  const history = [];
  return {
    history,
    // Only this lesson's questions until a wrong answer; then the engine may step back to what comes before it.
    next() {
      const engine = history.some((a) => !a.right) ? full : alone;
      const h = engine === full ? history : history.filter((a) => a.skill === skillId);
      return engine.nextItem(h, skill.grade, skill.subject).item;
    },
    record(item, option) {
      const right = option.id === item.answer;
      history.push({ item: item.id, skill: item.skill, right, mis: option.misconception || null });
      return right;
    },
    diagnose: () => full.diagnose(history, skill.subject),
    nameOf: (id) => byId[id].name.mr,
  };
}
