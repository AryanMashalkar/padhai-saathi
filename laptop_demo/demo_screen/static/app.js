"use strict";
const $ = (s) => document.querySelector(s);
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; };
let cfg, device, content, items, skills, item, asked = 0, auto = false, lang = "mr", view = "live";

async function api(path, token, body, method) {
  const reply = await fetch(path, {
    method: method || (body ? "POST" : "GET"),
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!reply.ok) throw Object.assign(new Error(path + " " + reply.status), { status: reply.status });
  return reply.status === 204 ? null : reply.json();
}
const teacher = (path) => api(path, cfg.teacher);
function fail(error) {
  if (error.status === 401 || error.status === 404) return start(); // the story was reset
  auto = false;
  $("#error").hidden = false;
  $("#error").textContent = "Cannot reach the app on the laptop. " + error.message;
}

async function start() {
  cfg = await (await fetch("/demo/config")).json();
  // each browser is its own tablet, with its own token and answer count; a refresh keeps them
  let saved = JSON.parse(localStorage.getItem("tablet") || "null");
  if (!saved || saved.hero !== cfg.hero) {
    const added = await api("/v1/class/devices", cfg.teacher, undefined, "POST");
    saved = { hero: cfg.hero, token: added.token, sequence: 0 };
    localStorage.setItem("tablet", JSON.stringify(saved));
    $("#trail").replaceChildren();
  }
  device = saved.token;
  content = await api("/v1/content", device);
  items = Object.fromEntries(content.items.map((i) => [i.id, i]));
  skills = Object.fromEntries(content.skills.map((s) => [s.id, s]));
  asked = saved.sequence;
  $("#answer").replaceChildren(); $("#follow").replaceChildren();
  await question();
  await refresh();
  window.dispatchEvent(new Event("view"));
}

async function question() {
  // the story opens on 47 + 38; after that the backend chooses every question
  const id = asked === 0 ? "m_add_carry_p1" : (await api(`/v1/learners/${cfg.hero}/next-item`, device)).item.id;
  item = items[id];
  $("#skill").textContent = skills[item.skill].name.mr;
  $("#question").textContent = item.prompt.mr;
  $("#feedback").replaceChildren();
  $("#heard").textContent = "";
  $("#next").hidden = true;
  $("#options").replaceChildren(...item.options.map((o) => {
    const b = el("button", o.text);
    b.onclick = () => choose(o, b).catch(fail);
    return b;
  }));
}

async function choose(option, button) {
  document.querySelectorAll("#options button").forEach((b) => (b.disabled = true));
  const saved = JSON.parse(localStorage.getItem("tablet"));
  saved.sequence += 1;
  localStorage.setItem("tablet", JSON.stringify(saved));
  const event = {
    event_id: uuid(), learner_code: cfg.hero, item_id: item.id, chosen_option: option.id,
    occurred_at: new Date().toISOString(), sequence: saved.sequence,
  };
  const sent = await api("/v1/sync", device, { events: [event], sent_at: new Date().toISOString() });
  if (sent.results[0].status === "rejected") throw new Error(sent.results[0].reason);
  asked = saved.sequence;
  const reply = await api(`/v1/items/${item.id}/hint?chosen_option=${option.id}`, device);
  button.className = reply.correct ? "right" : "wrong";
  $("#feedback").replaceChildren(el("div", reply.correct ? "शाब्बास! 🎉" : reply.hint.mr));
  if (!reply.correct) sticks(item);
  const line = el("li", `${item.prompt.mr}  →  ${option.text}  ${reply.correct ? "✓" : "✗"}`);
  $("#trail").prepend(line);
  $("#trail").reversed = true;
  $("#next").hidden = false;
  await refresh();
}

function uuid() { // crypto.randomUUID is missing on a phone over plain http
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 15) | 64; b[8] = (b[8] & 63) | 128;
  const h = [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}

const mr = (n) => String(n).replace(/\d/g, (d) => "०१२३४५६७८९"[d]);
function sticks(it) { // ten loose sticks become one bundle, shown with other numbers than the question's
  if (!["m_add_carry", "m_add_no_carry", "m_place_value"].includes(it.skill)) return;
  const [a, b] = it.prompt.en.startsWith("18 +") ? [7, 6] : [8, 5];
  const pile = (n) => { const d = el("span"); for (let i = 0; i < n; i++) d.append(el("b")); return d; };
  const row = el("div", null, "sticks");
  const bundle = pile(10); bundle.className = "bundle";
  row.append(bundle, pile(a + b - 10));
  $("#feedback").append(el("div", `${mr(a)} + ${mr(b)} : १० काड्यांचा १ गठ्ठा आणि ${mr(a + b - 10)} सुट्या = ${mr(a + b)}`), row);
}

const NS = "http://www.w3.org/2000/svg";
function svg(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  parent.append(e);
  return e;
}
function graph(cells, found) {
  const all = content.skills; // reading too: a word problem can fail because of reading
  const depth = {};
  const level = (s) => depth[s.id] ?? (depth[s.id] = 1 + Math.max(-1, ...s.prerequisites.map((p) => level(skills[p]))));
  all.forEach(level);
  const columns = [];
  all.forEach((s) => (columns[depth[s.id]] ||= []).push(s));
  const at = {};
  columns.forEach((list, x) => list.forEach((s, y) => (at[s.id] = [80 + x * (740 / (columns.length - 1)), (460 / (list.length + 1)) * (y + 1)])));
  const root = $("#graph");
  root.replaceChildren();
  const gap = (id) => cells[id]?.status === "weak" || id === found.root_skill;
  all.forEach((s) => s.prerequisites.forEach((p) => svg("line", {
    x1: at[p][0], y1: at[p][1], x2: at[s.id][0], y2: at[s.id][1], class: found.root_skill && gap(p) && gap(s.id) ? "path" : "",
  }, root)));
  all.forEach((s) => {
    const [x, y] = at[s.id];
    const node = svg("g", { class: (cells[s.id]?.status || "unchecked") + (s.id === found.root_skill ? " root" : "") }, root);
    svg("rect", { x: x - 66, y: y - 25, width: 132, height: 50, rx: 12 }, node);
    const words = s.name[lang].split(" ");
    const cut = words.length > 1 ? Math.ceil(words.length / 2) : 1;
    [words.slice(0, cut), words.slice(cut)].filter((w) => w.length).forEach((w, i, all) => {
      const t = svg("text", { x, y: y + 5 + (i - (all.length - 1) / 2) * 16 }, node);
      t.textContent = w.join(" ").slice(0, 22);
    });
    svg("title", {}, node).textContent = s.name.mr + " · " + s.name.en;
  });
}

const T = {
  mr: { plan: "उद्याची १५ मिनिटे", groups: "गट", follow: "सत्राचा उपयोग झाला का?", heat: "वर्गाचा नकाशा", min: "मि." },
  en: { plan: "Tomorrow's 15 minutes", groups: "Groups", follow: "Did the session help?", heat: "Class map", min: "min" },
};
async function refresh() {
  const [heat, found, plan, groups, usage] = await Promise.all([
    teacher("/v1/class/heatmap"), teacher(`/v1/learners/${cfg.hero}/diagnosis?subject=maths`),
    teacher("/v1/class/plan"), teacher("/v1/class/groups"), teacher("/v1/class/usage"),
  ]);
  $("#error").hidden = true;
  const cells = heat.rows.find((r) => r.learner === cfg.hero)?.skills || {};
  graph(cells, found);
  $("#verdict").className = "card " + found.status;
  $("#verdict").textContent = found.explanation[lang];
  for (const k of ["plan", "groups", "follow", "heat"]) $(`#${k}Title`).textContent = T[lang][k];
  const stat = (number, label) => { const d = el("div"); d.append(el("b", number), el("span", label)); return d; };
  $("#stats").replaceChildren(
    stat(heat.rows.length, "children (simulated)"), stat(groups.length, "groups to teach"),
    stat(usage.reduce((n, u) => n + u.answers, 0), "answers this week"));
  $("#plan").replaceChildren(...(plan.steps.length
    ? [el("p", `${plan.date} · ${plan.group.root_skill_name[lang]}`), ...plan.steps.map((s) => {
        const d = el("div", null, "step"); d.append(el("b", `${s.minutes} ${T[lang].min}`), el("span", s[lang])); return d; })]
    : []), el("p", plan.note[lang]));
  $("#groups").replaceChildren(...groups.map((g) => {
    const d = el("div", null, "group");
    d.append(el("b", g.root_skill_name[lang]), el("div", g.learners.join(", ")));
    if (g.misconception_name) d.append(el("small", g.misconception_name[lang]));
    return d;
  }));
  const table = el("table");
  const head = table.insertRow();
  head.append(el("th"), ...heat.skills.map((s) => el("th", s.name[lang])));
  heat.rows.forEach((r) => {
    const row = table.insertRow();
    row.insertCell().textContent = r.learner + (r.learner === cfg.hero ? " ★" : "");
    heat.skills.forEach((s) => row.insertCell().append(el("span", null, r.skills[s.id]?.status || "")));
  });
  $("#heat").replaceChildren(table);
}

$("#after").onclick = async () => {
  try {
    const done = await (await fetch("/demo/after-session", { method: "POST" })).json();
    if (!done.simulated) return;
    const query = new URLSearchParams({ skill: done.skill, since: cfg.today });
    done.learners.forEach((c) => query.append("learner", c));
    const rows = await teacher("/v1/class/follow-up?" + query);
    const word = { now_secure: "✅ now secure", still_needs_help: "🔁 still needs help", ask_more_questions: "… ask more" };
    await refresh();
    $("#follow").replaceChildren(el("p", "Simulated answers after the session:"), ...rows.map((r) =>
      el("div", `${r.learner}: ${r.before.right}/${r.before.answers} → ${r.after.right}/${r.after.answers}  ${word[r.result]}`, "follow")));
  } catch (e) { fail(e); }
};

const voice = () => { const all = speechSynthesis?.getVoices() || [];
  return all.find((v) => v.lang.startsWith("mr") && v.localService) || all.find((v) => v.lang.startsWith("hi") && v.localService); };
$("#say").onclick = async () => {
  const recorded = (await (await fetch("/demo/extras")).json()).recorded; // a teammate's own voice comes first
  if (recorded.includes(item.id)) return void new Audio(`/audio/${item.id}.webm?${Date.now()}`).play();
  if (!voice()) return void ($("#say").textContent = "या उपकरणावर मराठी आवाज नाही");
  const u = new SpeechSynthesisUtterance(item.prompt.mr.replace("+", " अधिक ").replace("−", " वजा ").replace("=", ""));
  u.voice = voice(); u.lang = u.voice.lang; speechSynthesis.cancel(); speechSynthesis.speak(u);
};
window.speechSynthesis?.getVoices();

$("#mic").onclick = () => listen("mr-IN", item, [...document.querySelectorAll("#options button")], $("#heard"));
$("#next").onclick = () => question().catch(fail);
$("#ask").onsubmit = async (e) => {
  e.preventDefault();
  const q = $("#ask input").value.trim();
  if (!q) return;
  try { $("#answer").textContent = (await api("/v1/ask", device, { question: q })).text.mr; } catch (x) { fail(x); }
};
$("#auto").onclick = async () => {
  auto = !auto;
  $("#auto").textContent = auto ? "⏸ Stop" : "▶ Play a child who forgets to carry";
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  try {
    for (let i = 0; auto && i < 20; i++) {
      if (!$("#next").hidden) await question();
      await wait(900);
      const wanted = item.options.find((o) => o.misconception === "no_regroup") || item.options.find((o) => o.id === item.answer);
      const button = [...document.querySelectorAll("#options button")][item.options.indexOf(wanted)];
      if (!button.disabled) await choose(wanted, button);
      await wait(1800);
      if ($("#verdict").classList.contains("strong_evidence")) break;
    }
  } catch (x) { fail(x); }
  auto = false;
  $("#auto").textContent = "▶ Play a child who forgets to carry";
};
$("#lang").onclick = () => { lang = lang === "mr" ? "en" : "mr"; $("#lang").textContent = lang === "mr" ? "English" : "मराठी"; refresh().catch(fail); };
$("#reset").onclick = async () => { auto = false; await fetch("/demo/reset", { method: "POST" }); start().catch(fail); };
function show(name) {
  view = ["live", "teacher", "child", "paper", "slips", "schools", "proof", "cost", "record", "pilot"].includes(name) ? name : "live";
  document.body.className = ["live", "teacher", "child"].includes(view) ? view : "more";
  window.dispatchEvent(new Event("view"));
  document.querySelectorAll("nav button").forEach((b) => b.classList.toggle("on", b.dataset.view === view));
}
document.querySelectorAll("nav button").forEach((b) => (b.onclick = () => { location.hash = b.dataset.view; }));
onhashchange = () => show(location.hash.slice(1));
show(location.hash.slice(1));
start().catch(fail);
setInterval(() => cfg && !document.hidden && refresh().catch(fail), 3000); // a phone's answers appear by themselves
