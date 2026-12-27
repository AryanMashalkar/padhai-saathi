"use strict";
// Teachers add any chapter from a spreadsheet saved as CSV:
// subject, class, topic, question, right answer, wrong 1, wrong 2, wrong 3
function parseCsv(text) {
  const rows = [[""]];
  let quoted = false;
  const t = text.replace(/^\uFEFF/, "");
  for (let i = 0; i < t.length; i++) {
    const c = t[i], row = rows[rows.length - 1];
    if (quoted) {
      if (c === '"' && t[i + 1] === '"') { row[row.length - 1] += '"'; i++; }
      else if (c === '"') quoted = false;
      else row[row.length - 1] += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") row.push("");
    else if (c === "\n") rows.push([""]);
    else if (c !== "\r") row[row.length - 1] += c;
  }
  return rows.map((r) => r.map((x) => x.trim())).filter((r) => r.some(Boolean));
}
function fromSheet(text) { // returns {skills, items}, or throws with the line to fix
  const rows = parseCsv(text);
  if (rows.length && !/^\d+$/.test(rows[0][1] || "")) rows.shift(); // the heading line
  if (!rows.length) throw new Error("The sheet has no questions.");
  const skills = new Map(), items = [];
  rows.forEach((r, n) => {
    const [subject, cls, topic, question, ...options] = r, grade = Number(cls);
    const bad = (why) => { throw new Error(`Line ${n + 2}: ${why}`); };
    if (r.length !== 8 || r.some((x) => !x)) bad("needs 8 filled columns.");
    if (!Number.isInteger(grade) || grade < 1 || grade > 8) bad("class must be 1 to 8.");
    if (new Set(options).size !== 4) bad("the four answers must be different.");
    const id = `t:${subject}:${grade}:${topic}`;
    if (!skills.has(id)) skills.set(id, { id, subject: "t:" + subject, grade, name: { mr: topic, en: topic }, prerequisites: [] });
    const number = items.filter((i) => i.skill === id).length, turn = items.length % 4; // the right answer moves around
    const placed = options.map((_, i) => options[(i + 4 - turn) % 4]);
    items.push({ id: `${id}:${number}`, skill: id, prompt: { mr: question, en: question }, answer: "abcd"[turn],
      options: placed.map((x, i) => ({ id: "abcd"[i], text: x, misconception: null })) });
  });
  for (const s of skills.keys()) if (items.filter((i) => i.skill === s).length < 2) throw new Error(`Topic "${skills.get(s).name.mr}" needs at least 2 questions.`);
  return { skills: [...skills.values()], items };
}
if (typeof module !== "undefined") module.exports = fromSheet;
