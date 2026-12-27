"use strict";
// The diagnosis and next-question rules of padhai/diagnosis.py and next_item.py, so a phone needs no laptop.
// tests/test_phone.py checks that both give the same answers on thousands of made-up histories.
function makeEngine(data) {
  const S = Object.fromEntries(data.skills.map((s) => [s.id, s])), order = Object.fromEntries(data.skills.map((s, i) => [s.id, i]));
  const items = Object.fromEntries(data.items.map((i) => [i.id, i]));
  const mis = Object.fromEntries(data.misconceptions.map((m) => [m.id, m]));
  const upTo = {};
  const ancestors = (id) => upTo[id] || (upTo[id] = new Set([id, ...S[id].prerequisites.flatMap((p) => [...ancestors(p)])]));
  data.skills.forEach((s) => ancestors(s.id));
  const traps = (item) => new Set(item.options.map((o) => o.misconception).filter(Boolean));
  const revealing = Object.fromEntries(data.misconceptions.map((m) => [m.id, data.items.filter((i) => traps(i).has(m.id))]));
  const count = (list, f) => list.reduce((n, x) => n + (f(x) ? 1 : 0), 0);
  const minBy = (list, key) => list.reduce((best, x) => (best === undefined || less(key(x), key(best)) ? x : best), undefined);
  const less = (a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] < b[i]; return false; };
  const latest = (ids) => [...ids].sort((a, b) => order[b] - order[a])[0] || null;

  function replay(history) {
    const states = {};
    for (const a of history) {
      const s = states[a.skill] || (states[a.skill] = { attempts: 0, correct: 0, recent: [] });
      s.attempts++; s.correct += a.right ? 1 : 0; s.recent = [...s.recent, a.right].slice(-6);
    }
    for (const s of Object.values(states)) {
      const right = count(s.recent, Boolean), asked = s.recent.length;
      s.status = s.attempts < 2 ? "unchecked" : right <= 0.5 * asked && asked - right >= 2 ? "weak" : right >= 0.75 * asked ? "secure" : "developing";
    }
    return states;
  }
  const chances = (m, h) => { const offered = new Set(revealing[m].map((i) => i.id)); return h.filter((a) => offered.has(a.item)).slice(-8); };
  function seen(m, h, minHits) {
    const tried = chances(m, h), hits = tried.filter((a) => a.mis === m);
    return hits.length >= minHits && new Set(hits.map((a) => a.item)).size >= 2 && hits.length >= 0.6 * tried.length;
  }
  const isNamed = (m, h) => seen(m, h, 3);
  function skillStatuses(h) {
    const st = Object.fromEntries(data.skills.map((s) => [s.id, "unchecked"]));
    for (const [id, s] of Object.entries(replay(h))) st[id] = s.status;
    for (const m of new Set(h.map((a) => a.mis).filter(Boolean))) {
      if (isNamed(m, h) && !chances(m, h).at(-1).right) {
        const checked = [...new Set(h.filter((a) => a.mis === m).map((a) => a.skill))].filter((s) => st[s] !== "unchecked");
        if (checked.length) st[checked.sort((a, b) => order[a] - order[b])[0]] = "weak";
      }
    }
    return st;
  }
  function looksLikeGuessing(answers) {
    for (const s of Object.values(replay(answers))) if (s.recent.length >= 4 && count(s.recent, Boolean) >= 0.8 * s.recent.length) return false;
    const counted = {}; let total = 0, right = 0;
    for (const a of [...answers].reverse()) {
      counted[a.skill] = (counted[a.skill] || 0) + 1;
      if (counted[a.skill] <= 4) { total++; right += a.right ? 1 : 0; }
    }
    let sum = 0, comb = 1;
    for (let k = 0; k <= total; k++) { if (k >= right) sum += comb * 0.25 ** k * 0.75 ** (total - k); comb = (comb * (total - k)) / (k + 1); }
    return sum > 0.05;
  }
  function weakBehind(id, st) {
    const weak = new Set([id]), done = new Set([id]), todo = [...S[id].prerequisites];
    while (todo.length) {
      const c = todo.pop();
      if (done.has(c) || st[c] === "secure") continue;
      done.add(c);
      if (st[c] === "weak") weak.add(c);
      todo.push(...S[c].prerequisites);
    }
    return weak;
  }
  function linked(root, weak, h) {
    const hits = {};
    for (const a of h) if (a.mis && weak.has(a.skill)) hits[a.mis] = (hits[a.mis] || 0) + 1;
    const fitting = Object.keys(hits).filter((m) => upTo[root].has(mis[m].root_skill) && isNamed(m, h));
    return fitting.sort((a, b) => hits[b] - hits[a] || (a < b ? -1 : 1))[0] || null;
  }
  function suspected(started, st) {
    for (const a of [...started].reverse()) if (a.mis && st[a.skill] !== "secure" && seen(a.mis, started, 2)) return [a.skill];
    return [];
  }
  function branchesOf(started, h, st) {
    let failing = [...new Set(started.filter((a) => st[a.skill] === "weak").map((a) => a.skill))];
    if (!failing.length) failing = suspected(started, st);
    const behind = failing.map((s) => weakBehind(s, st));
    const roots = new Set(behind.flatMap((f) => [...f]).filter((r) => { const w = weakBehind(r, st); return w.size === 1 && w.has(r); }));
    return [...roots].map((root) => {
      const weak = new Set([root]);
      for (const found of behind) for (const s of found) if (weakBehind(s, st).has(root)) weak.add(s);
      return { root, weak, mis: linked(root, weak, h) };
    }).sort((a, b) => (a.mis === null) - (b.mis === null) || b.weak.size - a.weak.size || order[a.root] - order[b.root]);
  }
  function checkNext(branch, h, st) {
    const before = S[branch.root].prerequisites, onRoot = h.filter((a) => a.skill === branch.root);
    const wrong = count(onRoot, (a) => !a.right), clearly = wrong >= 3 && wrong >= 0.6 * onRoot.length;
    const unsettled = st[branch.root] === "weak" ? before.filter((s) => st[s] !== "secure") : [branch.root];
    if (!unsettled.length && !branch.mis && !clearly) return branch.root;
    for (const a of [...h].reverse()) {
      if (a.mis && branch.weak.has(a.skill)) {
        const suspect = mis[a.mis].root_skill;
        if (upTo[branch.root].has(suspect) && st[suspect] === "unchecked" && seen(a.mis, h, 2)) return suspect;
      }
    }
    return latest(unsettled);
  }
  function explain(focus, main, next, others, h) {
    const states = replay(h), name = (id) => S[id].name, at = states[focus], deep = states[main.root];
    const mr = [`‘${name(focus).mr}’: ${at.attempts} पैकी ${at.correct} उत्तरे बरोबर.`], en = [`'${name(focus).en}': ${at.correct} of ${at.attempts} right.`];
    if (main.root !== focus) {
      mr.push(`त्यामागची कच्ची पायरी: ‘${name(main.root).mr}’ (${deep.attempts} पैकी ${deep.correct} बरोबर).`);
      en.push(`The weak step behind it: '${name(main.root).en}' (${deep.correct} of ${deep.attempts} right).`);
    }
    if (main.mis) {
      const tried = chances(main.mis, h), hits = count(tried, (a) => a.mis === main.mis), t = mis[main.mis].name;
      mr.push(`अशी चूक होऊ शकणाऱ्या ${tried.length} पैकी ${hits} प्रश्नांत एकच चूक दिसली: ${t.mr}.`);
      en.push(`The same mistake appeared in ${hits} of the ${tried.length} questions that allow it: ${t.en}.`);
    }
    if (next) {
      mr.push(`अजून खात्री नाही. पुढे ‘${name(next).mr}’ तपासा.`);
      en.push(`Not certain yet. Check '${name(next).en}' next.`);
    } else {
      for (const id of S[main.root].prerequisites) {
        const b = states[id];
        mr.push(`आधीची पायरी ‘${name(id).mr}’: ${b.attempts} पैकी ${b.correct} बरोबर.`);
        en.push(`The step before, '${name(id).en}': ${b.correct} of ${b.attempts} right.`);
      }
      mr.push("पुरावा भक्कम आहे, पण खात्री शिक्षकांनी करावी.");
      en.push("The evidence is strong, but the teacher should confirm it with the child.");
    }
    for (const o of others) { mr.push(`वेगळी कच्ची पायरी: ‘${name(o.root).mr}’.`); en.push(`A separate weak step: '${name(o.root).en}'.`); }
    return { mr: mr.join(" "), en: en.join(" ") };
  }
  const result = (status, explanation, more = {}) => ({ status, explanation, root_skill: null, misconception: null, check_next: null, other_roots: [], ...more });

  function diagnose(h, subject) {
    const st = skillStatuses(h), started = h.filter((a) => !subject || S[a.skill].subject === subject);
    const guessing = looksLikeGuessing(started), branches = branchesOf(started, h, st);
    if (guessing && started.length >= 8 && !branches.some((b) => b.mis && seen(b.mis, h, 4))) {
      const right = count(started, (a) => a.right), first = data.skills.find((s) => s.subject === S[started.at(-1).skill].subject);
      if (started.length < 12) return result("not_enough_evidence", {
        mr: `${started.length} पैकी ${right} उत्तरे बरोबर. एवढ्यावरून कारण सांगता येत नाही. आधी ‘${first.name.mr}’ वरचे सोपे प्रश्न विचारा.`,
        en: `${right} of ${started.length} answers are right. That is too little to name a cause. Ask easy questions on '${first.name.en}' first.`,
      }, { check_next: first.id });
      return result("may_be_guessing", {
        mr: `${started.length} पैकी ${right} उत्तरे बरोबर. ही उत्तरे अंदाजाने दिलेली असू शकतात, म्हणून कारण सांगता येत नाही. मुलाजवळ बसून ‘${first.name.mr}’ पासून तोंडी विचारा. कदाचित अगदी पहिली पायरीच कच्ची असेल.`,
        en: `${right} of ${started.length} answers are right. This may be guessing, so no cause is named. Sit with the child and ask aloud, starting from '${first.name.en}'. The very first step may also be the weak one.`,
      }, { check_next: first.id });
    }
    if (!branches.length) {
      const checked = started.some((a) => st[a.skill] !== "unchecked") || started.length >= 8;
      const open = started.some((a) => !a.right && st[a.skill] === "unchecked");
      return checked && !open
        ? result("no_gap_found", { mr: "आतापर्यंतच्या उत्तरांत कोणतीही कच्ची पायरी दिसली नाही.", en: "The answers so far do not show a weak step." })
        : result("not_enough_evidence", { mr: "अजून पुरेशी उत्तरे नाहीत. कारण सांगण्याआधी आणखी प्रश्न हवेत.", en: "Not enough evidence yet. More questions are needed before naming a cause." });
    }
    const [main, ...others] = branches;
    let next = checkNext(main, h, st);
    if (next === null && guessing && main.mis === null) next = latest(S[main.root].prerequisites) || main.root;
    const focus = latest(main.weak);
    return result(next ? "likely" : "strong_evidence", explain(focus, main, next, others, h), {
      root_skill: main.root, misconception: main.mis, check_next: next,
      other_roots: others.map((b) => ({ root_skill: b.root, misconception: b.mis })),
    });
  }

  const metTraps = (h) => new Set(h.filter((a) => items[a.item]).flatMap((a) => [...traps(items[a.item])]));
  const itemsFor = (skill) => data.items.filter((i) => i.skill === skill);
  function pick(skill, m, h) {
    const lastSeen = {}; h.forEach((a, i) => (lastSeen[a.item] = i + 1));
    const just = h.length ? h.at(-1).item : null, met = metTraps(h);
    return minBy(itemsFor(skill).filter((i) => i.id !== just), (i) => [
      count(h, (a) => a.item === i.id), traps(i).has(m) ? 0 : 1, -count([...traps(i)], (t) => !met.has(t)), lastSeen[i.id] || 0]);
  }
  function nextItem(all, grade, subject) {
    const taught = new Set(data.skills.filter((s) => s.grade <= grade).map((s) => s.id));
    const h = all.filter((a) => taught.has(a.skill)), st = skillStatuses(h), found = diagnose(h, subject);
    if (found.check_next && !found.root_skill && count(h, (a) => a.skill === found.check_next) < 4)
      return { item: pick(found.check_next, null, h), reason: "easy_start" };
    const last = h.at(-1);
    let trap = last ? last.mis : null;
    if (trap) {
      const tried = chances(trap, h), hits = count(tried, (a) => a.mis === trap);
      const others = revealing[trap].filter((i) => i.id !== last.item && taught.has(i.skill));
      if (S[last.skill].subject !== subject || hits >= 3 || isNamed(trap, h) || tried.length - hits > 1 || !others.length) trap = null;
      else if (!revealing[trap].some((i) => i.skill === found.check_next))
        return { item: minBy(others, (i) => [count(h, (a) => a.item === i.id), i.skill !== last.skill ? 1 : 0, order[i.skill]]), reason: "same_trap" };
    }
    if (found.status === "strong_evidence" || found.status === "likely") {
      const skill = found.check_next || found.root_skill;
      return { item: pick(skill, found.misconception || (last ? last.mis : null), h), reason: found.check_next ? "check_step" : "practise_root_cause" };
    }
    for (const a of [...h].reverse())
      if (S[a.skill].subject === subject && !a.right && ["unchecked", "developing"].includes(st[a.skill]))
        return { item: pick(a.skill, null, h), reason: "finish_checking" };
    const skills = data.skills.filter((s) => s.subject === subject && taught.has(s.id));
    const notSecure = skills.filter((s) => st[s.id] !== "secure"), met = metTraps(h);
    const untried = skills.filter((s) => itemsFor(s.id).some((i) => [...traps(i)].some((t) => !met.has(t))));
    const pool = notSecure.length ? notSecure : untried.length ? untried : skills;
    const skill = minBy(pool, (s) => [count(h, (a) => a.skill === s.id), s.grade < grade - 1 ? 1 : 0, order[s.id]]);
    return { item: pick(skill.id, null, h), reason: "explore" };
  }
  return { items, skills: S, diagnose, nextItem, skillStatuses };
}
if (typeof module !== "undefined") module.exports = makeEngine;
