// Screens and controls. Nothing about a child is stored: answers live in memory until the page is closed.
import { makeStage, reduced, mr } from "./stage.mjs";
import { LESSONS } from "./lessons3d.mjs";
import { world } from "./scenes.mjs";
import { teacherScene } from "./teacher.mjs";
import { chime, bell, celebrate, hand, noHand } from "./fx.mjs";
import { SUGGEST, SUGGEST_ANY } from "./faq.mjs";
import { makeBrain } from "./brain.mjs";
import { makePractice, hintFor } from "./practice.mjs";

const DATA = window.DATA, makeEngine = window.makeEngine;
const $ = (s) => document.querySelector(s);
const el = (tag, props = {}, ...children) => {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...children.filter((c) => c !== null && c !== false && c !== undefined));
  return e;
};
const button = (text, onclick, props = {}) => el("button", { type: "button", textContent: text, onclick, ...props });
const brain = makeBrain(DATA.brain);
const cards = Object.fromEntries([...DATA.brain.cards, ...DATA.brain.extraCards].map((c) => [c.skill, c]));
const newCards = new Set(DATA.brain.extraCards.map((c) => c.skill));
const DRAFT = "मसुदा, अजून शिक्षकांनी तपासलेला नाही";
const skills = Object.fromEntries(DATA.skills.map((s) => [s.id, s]));
const COLORS = { maths: 0x6b9bf2, science: 0x58c58a, reading: 0xf29e6b };
const threeD = Object.keys(LESSONS);
const flatOnly = DATA.skills.filter((s) => !LESSONS[s.id] && DATA.items.some((i) => i.skill === s.id)).map((s) => s.id);
const nameOf = (id) => skills[id].name.mr;

let stage = null;
try {
  if (innerWidth > 260) stage = makeStage($("#canvas"));
} catch { stage = null; }
if (!stage) {
  document.body.classList.add("flat");
  $("#nowebgl").hidden = false;
}

const stars = new Set(), practices = {};
let starCount = 0, english = false; // both last only while the page is open
let lesson = null, view = null, tab = "do", note = null, controlsKind = "", calling = false, teacher = null, token = 0, lastWorld = null;

// ---------------------------------------------------------------- home
// was the keyboard (or a finger) on something that is about to be replaced?
const hadFocus = () => $("#panel").contains(document.activeElement) || document.activeElement === $("#back");

function home() {
  const from = lesson, focus = hadFocus();
  closeTeacher(true);
  stopSpeech();
  lesson = null; view = null; token++;
  quietGuide();
  document.body.dataset.screen = "home";
  $("#back").hidden = true;
  $("#title").textContent = "पढाई साथी";
  if (stage) {
    lastWorld = world({}, threeD.map((id) => ({ id, name: nameOf(id), color: COLORS[skills[id].subject] })), openLesson);
    stage.show(lastWorld);
  }
  const tile = (id) => button("", () => openLesson(id), { className: `tile ${skills[id].subject}` });
  const tiles = (ids) => el("div", { className: "tiles" }, ...ids.map((id) => {
    const b = tile(id);
    b.dataset.lesson = id;
    b.textContent = nameOf(id) + (stars.has(id) ? " ⭐" : "");
    return b;
  }));
  $("#panel").replaceChildren(
    el("h2", { textContent: stage ? "धडा निवड — ३D मध्ये करून बघ" : "धडा निवड" }), tiles(threeD),
    el("h2", { textContent: "आणखी सराव (फक्त प्रश्न)" }), tiles(flatOnly),
    el("p", { className: "note", textContent: "सर्व प्रश्न आणि धडे मसुदे आहेत, अजून शिक्षकांनी तपासलेले नाहीत. तुझे नाव किंवा माहिती कुठेही साठवली जात नाही." }),
  );
  $("#panel").scrollTop = 0;
  if (focus) $(`[data-lesson="${from}"]`)?.focus();
}

// ---------------------------------------------------------------- lesson
function openLesson(id) {
  const focus = hadFocus();
  closeTeacher(true);
  stopSpeech();
  lesson = id;
  const mine = ++token;
  document.body.dataset.screen = "lesson";
  $("#back").hidden = false;
  $("#title").textContent = nameOf(id);
  view = null;
  note = null;
  controlsKind = "";
  if (stage && LESSONS[id]) {
    const alive = () => mine === token;
    view = LESSONS[id]({
      stage,
      refresh: () => { if (alive() && view && !calling) renderDo(); },
      say: (text, good) => { if (alive()) feedback(text, good ? "good" : "try"); },
      win: (text) => { if (alive()) { stars.add(id); reward(); feedback(`शाब्बास! 🎉 ${text}`, "good"); } },
    });
    stage.show(view);
  } else if (stage) {
    lastWorld = world({}, threeD.map((i) => ({ id: i, name: nameOf(i), color: COLORS[skills[i].subject] })), openLesson);
    stage.show(lastWorld);
  }
  practices[id] ||= { p: makePractice(DATA, makeEngine, id), item: null, answered: null };
  if (!view && lastWorld) lastWorld.locked = true;
  tab = view ? "do" : "quiz";
  spoken = "";
  quietGuide();
  renderLesson();
  $("#panel").scrollTop = 0;
  if (focus) $("#panel button:not(:disabled)")?.focus({ preventScroll: true });
}

function renderLesson() {
  document.body.dataset.tab = tab;
  if (view) { // on the question tab the 3D scene is only a picture: it must not answer or name anything
    view.locked = tab !== "do";
    if (view.locked) view.quiet?.();
  }
  const tabs = view && el("div", { className: "tabs", role: "tablist" },
    ...[["do", "🖐 करून बघ"], ["quiz", "❓ प्रश्न सोडव"]].map(([key, text]) =>
      button(text, () => { tab = key; renderLesson(); $(`#tab-${key}`).focus(); }, { id: `tab-${key}`, role: "tab", ariaSelected: String(tab === key) })));
  const body = el("div", { id: "body" });
  quietGuide();
  $("#panel").replaceChildren(...[tabs, body].filter(Boolean));
  if (tab === "do") {
    const task = el("p", { id: "task", ariaLive: "polite" });
    const hear = voice() && button("🔊", () => speak([task.textContent], ""), { id: "hear", ariaLabel: "काम ऐक" });
    body.append(el("div", { className: "taskrow" }, ...[task, hear].filter(Boolean)), el("p", { id: "taskEn", className: "en", lang: "en", hidden: true }),
      el("p", { id: "status", ariaLive: "polite" }), el("p", { id: "feedback", role: "status" }), el("div", { id: "slider" }), el("div", { id: "controls", className: "controls" }));
    renderDo();
    if (note) feedback(note.text, note.kind);
  } else renderQuiz();
  stage?.invalidate();
}

function renderDo() {
  if (tab !== "do" || !$("#controls") || !view) return;
  const ui = view.ui(), box = $("#controls");
  const focused = [...box.children].indexOf(document.activeElement);
  if ($("#task").textContent !== ui.task) { $("#task").textContent = ui.task; newTask(ui.task); }
  if ($("#status").textContent !== (ui.status || "")) $("#status").textContent = ui.status || "";
  $("#taskEn").textContent = ui.en || "";
  $("#taskEn").hidden = !english;
  box.replaceChildren(...ui.buttons.map((b) => button(b.t, b.on, {
    disabled: !!b.dis, className: [b.main && "main", b.choice && "choice"].filter(Boolean).join(" "),
    ...(b.pressed === undefined ? {} : { ariaPressed: String(b.pressed) }),
  })));
  const kind = ui.buttons.some((b) => b.next) ? "next" : ui.buttons.some((b) => b.choice) ? "choice" : "act";
  if (controlsKind && kind !== controlsKind) settle(box);
  controlsKind = kind;
  if (focused >= 0 && box.children.length) {
    const again = box.children[Math.min(focused, box.children.length - 1)];
    (again.disabled ? box.querySelector("button:not(:disabled)") : again)?.focus({ preventScroll: true });
  }
  const s = ui.slider;
  if (!s) return void $("#slider").replaceChildren();

  let range = $("#slider input");
  if (!range) {
    range = el("input", { type: "range", min: s.min, max: s.max, step: s.step, ariaLabel: s.label });
    range.oninput = () => view.ui().slider.on(Number(range.value));
    $("#slider").replaceChildren(el("label", {}, `${s.label} `, range));
  }
  range.value = s.value;
}

// New buttons appear where the finger just was: ignore touches for a moment, so a double tap does nothing.
function settle(box) {
  box.classList.add("fresh");
  setTimeout(() => box.classList.remove("fresh"), 500);
}

function feedback(text, kind) {
  note = { text, kind };
  const f = $("#feedback");
  if (!f) return;
  f.textContent = text;
  f.className = text ? kind : "";
  if (text) f.scrollIntoView({ block: "nearest" });
}

// ---------------------------------------------------------------- practice questions
function renderQuiz() {
  const state = practices[lesson], p = state.p;
  if (!state.item) { state.item = p.next(); state.answered = null; }
  const item = state.item, done = state.answered;
  const options = el("div", { id: "options" }, ...item.options.map((o) => {
    const b = button(o.text, () => answer(o), { disabled: !!done });
    b.dataset.id = o.id;
    if (done?.option === o.id) b.className = done.right ? "right" : "wrong";
    return b;
  }));
  const step = item.skill !== lesson && el("p", { className: "note", textContent: `आधीची पायरी तपासू: ${p.nameOf(item.skill)}` });
  const listen = canSpeak(item.id) && button("🔊 प्रश्न ऐक", () => speak([item.prompt.mr.replace("+", " अधिक ").replace("−", " वजा ")], item.id));
  let teacherNote = null;
  if (p.history.length) {
    const found = p.diagnose(), card = cards[found.root_skill];
    teacherNote = el("details", {}, el("summary", { textContent: "शिक्षकांसाठी" }), el("p", { textContent: found.explanation.mr }),
      card?.activity && el("p", { textContent: `उद्यासाठी कृती: ${card.activity.mr}` }));
  }
  const draft = newCards.has(lesson) && el("p", { className: "note", textContent: DRAFT });
  $("#body").replaceChildren(...[draft, step, el("p", { id: "question", textContent: item.prompt.mr }), listen, options,
    el("p", { id: "feedback", role: "status", className: done ? (done.right ? "good" : "try") : "", textContent: done ? (done.right ? "शाब्बास! 🎉" : done.hint) : "" }),
    done && button("पुढचा प्रश्न ▶", () => { state.item = null; stopSpeech(); renderQuiz(); settle($("#options")); $("#options button")?.focus({ preventScroll: true }); }, { id: "next", className: "main wide" }),
    teacherNote].filter(Boolean));
}

function answer(option) {
  const state = practices[lesson];
  if (state.answered) return;
  const right = state.p.record(state.item, option);
  state.answered = { option: option.id, right, hint: right ? "" : hintFor(state.item, DATA.hints) };
  if (right) { stars.add(lesson); reward(); }
  renderQuiz();
  settle($("#next"));
  const audio = right ? "praise" : `hint_${state.item.skill}`;
  // a recorded hint is used only when the written hint it goes with was safe to show
  if (DATA.audio[audio] && (right || state.answered.hint === DATA.hints[state.item.skill])) playRecording(audio);
  $("#next").focus({ preventScroll: true });
  $("#next").scrollIntoView({ block: "nearest" });
}

// ---------------------------------------------------------------- voice
let speaking = 0, recording = null, timer = 0, listening = null;
const voices = () => window.speechSynthesis?.getVoices() || [];
function voice() {
  const usable = voices().filter((v) => v.localService || navigator.onLine);
  const of = (lang) => usable.filter((v) => v.lang.toLowerCase().startsWith(lang)).sort((a, b) => b.localService - a.localService)[0];
  return of("mr") || of("hi");
}
const canSpeak = (id) => !!(DATA.audio[id] || voice());
function playRecording(id, ended = () => {}) {
  recording = new Audio(DATA.audio[id]);
  recording.onended = ended;
  recording.onerror = ended;
  recording.play().catch(ended);
}
function stopSpeech() {
  speaking++;
  if (listening) { // stopping on purpose is not "I could not hear you"
    listening.onresult = listening.onerror = listening.onstart = listening.onend = null;
    listening.abort();
    listening = null;
    const n = $("#micnote");
    if (n) n.textContent = "";
  }
  clearTimeout(timer);
  recording?.pause();
  recording = null;
  window.speechSynthesis?.cancel();
  teacher?.talk(false);
  if (stage) stage.invalidate();
}
// Says the sentences one by one, or only shows them as captions when the device has no Marathi or Hindi voice.
function speak(sentences, id, highlight = () => {}) {
  stopSpeech();
  const mine = speaking;
  const chosen = voice();
  teacher?.talk(!!(chosen || DATA.audio[id])); // her mouth moves only when there is sound
  stage?.invalidate();
  const finish = () => { if (mine !== speaking) return; speaking++; teacher?.talk(false); highlight(-1); stage?.invalidate(); };
  if (DATA.audio[id]) {
    teacher?.line(sentences.join(" "), captions.safety);
    return playRecording(id, finish);
  }
  const step = (i) => {
    if (mine !== speaking) return;
    if (i >= sentences.length) return finish();
    highlight(i);
    teacher?.line(sentences[i], captions.safety);
    stage?.invalidate();
    let moved = false;
    const on = () => { if (!moved && mine === speaking) { moved = true; clearTimeout(timer); step(i + 1); } };
    const reading = 700 + sentences[i].length * 75;
    if (!chosen) return void (timer = setTimeout(on, reading));
    const u = new SpeechSynthesisUtterance(sentences[i]);
    u.voice = chosen; u.lang = chosen.lang; u.rate = 0.9;
    u.onend = on;
    u.onboundary = (e) => { if (mine === speaking) teacher?.seek(e.charIndex, sentences[i]); };
    u.onerror = () => { if (!moved && mine === speaking) { clearTimeout(timer); timer = setTimeout(on, reading); } };
    timer = setTimeout(on, 4000 + sentences[i].length * 200); // some phones never say that they finished
    window.speechSynthesis.speak(u);
  };
  step(0);
}

// ---------------------------------------------------------------- stars
function reward() {
  starCount++;
  const badge = $("#stars");
  badge.hidden = false;
  badge.textContent = `⭐ ${mr(starCount)}`;
  badge.ariaLabel = `या वेळचे तारे: ${mr(starCount)}`;
  badge.classList.remove("pop");
  void badge.offsetWidth; // start the little jump again
  badge.classList.add("pop");
  chime();
  celebrate();
}

// ---------------------------------------------------------------- showing a slow reader where to start
let pointTimer = 0, readTimer = 0, spoken = "";
function unpoint() {
  noHand();
  document.querySelectorAll(".point").forEach((e) => e.classList.remove("point"));
}
function quietGuide() {
  clearTimeout(pointTimer);
  clearTimeout(readTimer);
  unpoint();
}
// Points at what view.guide() names: a thing in the picture, a button, or the row of buttons.
function point(g) {
  unpoint();
  const inScene = (object) => object && stage && (() => stage.project(object));
  const control = g.el ? $(g.el) : $("#controls")?.children[g.button];
  if (g.controls && $("#controls")) $("#controls").classList.add("point");
  else control?.classList.add("point");
  // on a button the finger rests low and to the right, so that the words stay readable
  const low = () => { const r = control.getBoundingClientRect(); return r.width ? { x: r.left + r.width * 0.8, y: r.bottom - 16 } : null; };
  const from = inScene(g.object) || (!g.controls && control && low);
  if (from) hand(from, { to: inScene(g.to), swipe: g.swipe });
}
// a little while after the child last did anything on the lesson
function guideSoon(wait = 900) {
  clearTimeout(pointTimer);
  pointTimer = setTimeout(() => {
    if (calling || document.hidden || tab !== "do" || !view?.guide) return;
    if (stage.moving) return guideSoon(300);
    point(view.guide());
  }, wait);
}
// A new task: show where to start, and read it aloud if the child has not begun after a moment.
function newTask(task) {
  const first = spoken === "";
  spoken = task;
  guideSoon(first ? 900 : 2500);
  clearTimeout(readTimer);
  readTimer = setTimeout(() => {
    if (!calling && tab === "do" && spoken === task && !document.hidden && voice()) speak([task], "");
  }, 3500);
}
for (const type of ["pointerdown", "keydown", "wheel"]) addEventListener(type, () => {
  if (calling) return;
  quietGuide();
  if (lesson && view) guideSoon(9000);
}, { capture: true, passive: true });
addEventListener("resize", unpoint);
$("#panel").addEventListener("scroll", unpoint, { passive: true });

// ---------------------------------------------------------------- the teacher
function callTeacher() {
  if (calling) return;
  calling = true;
  quietGuide();
  stopSpeech();
  bell();
  document.body.dataset.screen = "teacher";
  $("#call").hidden = true;
  // with a lesson on screen she stands beside it and the lesson stays in view; otherwise she has the whole picture
  const beside = !!(stage && view);
  if (stage) {
    teacher = teacherScene(beside);
    if (beside) { view.locked = true; view.quiet?.(); stage.setGuest(teacher); }
    else stage.show(teacher, true);
  }
  const card = cards[lesson];
  const greeting = "नमस्कार! मी तुझी साथी शिक्षिका.";
  const lessonText = card ? `आज आपण ‘${card.title.mr}’ शिकू. आधी एक उदाहरण पाहू. ${card.body.mr}` : "कोणता धडा हवा आहे? तुझा प्रश्न खाली लिही, किंवा बंद करून एक धडा निवड.";
  const lessonEnglish = card ? `Hello! I am your teacher. Today we will learn "${card.title.en}". ${card.body.en}` : "Hello! I am your teacher. Which lesson would you like? Type your question below, or choose a lesson from the home screen.";
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const input = el("input", { id: "ask", type: "text", autocomplete: "off", maxLength: 300, placeholder: "इथे प्रश्न लिही…", ariaLabel: "तुझा प्रश्न", enterKeyHint: "send" });
  const form = el("form", { onsubmit: (e) => { e.preventDefault(); const q = input.value; input.value = ""; if (q.trim()) ask(q); } }, input, el("button", { type: "submit", textContent: "विचार", className: "main" }));
  const mic = Recognition && button("🎤 बोलून विचार (इंटरनेट लागते)", () => {
    stopSpeech();
    listening = new Recognition();
    listening.lang = "mr-IN";
    listening.onresult = (e) => { if (calling && input.isConnected) ask(e.results[0][0].transcript); };
    listening.onerror = () => { $("#micnote").textContent = "ऐकू आले नाही. इंटरनेट नसेल तर लिहून विचार."; };
    listening.onstart = () => { $("#micnote").textContent = "ऐकत आहे…"; };
    listening.onend = () => { const n = $("#micnote"); if (n?.textContent === "ऐकत आहे…") n.textContent = ""; };
    listening.start();
  }, { id: "mic" });
  const chips = el("div", { id: "chips" }, ...[...(SUGGEST[lesson] || SUGGEST_ANY), ...(lesson ? ["मला समजले नाही", "पुन्हा सांगा"] : [])].map((q) => button(q, () => ask(q))));
  const show1 = beside && tab === "do" && view.guide && button("👉 करून दाखव", demonstrate, { id: "demo", className: "main" });
  $("#panel").replaceChildren(...[
    el("div", { id: "captions", ariaLive: "polite", tabIndex: 0 }),
    el("div", { className: "controls" }, ...[show1, button("🔁 पुन्हा", () => show(captions.parts, captions)), button("⏹ थांब", stopSpeech), button("✖ बंद कर", () => closeTeacher(), { id: "close" })].filter(Boolean)),
    chips,
    form,
    mic && el("div", { className: "controls" }, mic),
    el("p", { id: "micnote", className: "note" }),
    el("p", { id: "about", className: "note" }),
  ].filter(Boolean));
  show([greeting, ...sentences(lessonText)], { badge: card && newCards.has(lesson) ? DRAFT : "", id: card ? `card_${lesson}` : "", english: lessonEnglish });
  $("#close").focus({ preventScroll: true });
}

// She points at the next step of the task on screen and, where it is only a move (never the answer), makes it.
let demoTimer = 0;
function demonstrate() {
  if (!calling || !view?.guide) return;
  clearTimeout(demoTimer);
  stopSpeech();
  const g = view.guide(), mine = token;
  teacher?.point(true);
  point(g);
  show([g.say], { english: "" });
  const stop = () => { if (!calling || mine !== token) return; unpoint(); teacher?.point(false); stage.invalidate(); };
  demoTimer = setTimeout(() => {
    if (!calling || mine !== token) return;
    if (g.run) { g.run(); stage.invalidate(); }
    demoTimer = setTimeout(stop, 1600);
  }, g.run ? 1400 : 2600);
}

const sentences = (text) => text.match(/[^.?!]+[.?!]*[’']?\s*/g).map((s) => s.trim()).filter(Boolean);
let captions = { parts: [] };
function show(parts, more = {}) {
  captions = { badge: more.badge || "", english: more.english || "", safety: !!more.safety, title: more.title || "", id: more.id || "", parts };
  const spans = parts.map((s) => el("span", { textContent: s + " " }));
  const box = $("#captions");
  box.className = captions.safety ? "safety" : "";
  document.body.classList.toggle("unsafe", captions.safety);
  box.replaceChildren(...[
    captions.badge && el("small", { textContent: captions.badge }),
    captions.title && el("b", { textContent: captions.title }),
    // first, so that it shows without scrolling on the smallest screen
    captions.safety && el("a", { href: "tel:1098", className: "call1098", textContent: "📞 १०९८ वर फोन कर" }),
    el("p", { id: "said" }, ...spans),
    // the English of a safety message is always shown; other English only when a grown-up turns it on
    captions.english && (captions.safety || english) && el("p", { lang: "en", className: "en", textContent: captions.english }),
  ].filter(Boolean));
  box.scrollTop = 0;
  describeVoice();
  if (captions.safety) $("#panel").scrollTop = 0;
  speak(parts, captions.id, (i) => {
    spans.forEach((s, k) => (s.className = k === i ? "now" : ""));
    const above = Math.max(box.clientHeight / 3, (box.querySelector(".call1098")?.offsetHeight || 0) + 8); // the 1098 button stays on top
    if (i > 0) box.scrollTop = Math.max(0, spans[i].offsetTop - box.offsetTop - above);
  });
}

// Says she reads aloud only when this device really has a voice or a recording for what is on screen.
function describeVoice() {
  const about = $("#about");
  if (about) about.textContent = (DATA.audio[captions.id] || voice()
    ? "शिक्षिका आधीच तयार केलेले धडे वाचून दाखवते."
    : "या यंत्रावर आवाज नाही, म्हणून फक्त लिहिलेले दिसेल. शिक्षिका आधीच तयार केलेले धडे दाखवते.")
    + " लहान हिशेब ॲप स्वतः करते. ती स्वतः नवीन गोष्टी बनवत नाही.";
}
window.speechSynthesis?.addEventListener?.("voiceschanged", describeVoice);

function ask(question) {
  const reply = brain.reply(question, lesson); // the question itself is never shown again or kept
  clearTimeout(demoTimer);
  unpoint();
  teacher?.point?.(false);
  $("#micnote").textContent = "";
  if (reply.kind === "again") { // the last thing she said, once more
    if (captions.parts.length) show(captions.parts, captions);
    return;
  }
  const drafted = ["faq", "simple", "which", "sum"].includes(reply.kind);
  show(sentences(reply.text.mr), {
    safety: reply.kind === "safety",
    english: reply.text.en,
    title: reply.card ? reply.card.title.mr : "",
    badge: drafted || (reply.card && newCards.has(reply.card.skill)) ? DRAFT : "",
  });
}

function closeTeacher(leaving = false) {
  if (!calling) return;
  calling = false;
  clearTimeout(demoTimer);
  unpoint();
  stopSpeech();
  $("#call").hidden = false;
  if (stage) {
    teacher = null;
    stage.setGuest(null);
    const back = lesson && view ? view : lastWorld;
    if (stage.view !== back) {
      const old = stage.view.scene;
      stage.show(back, false);
      old.clear();
    }
  }
  captions = { parts: [] };
  document.body.classList.remove("unsafe");
  if (leaving) return;
  if (lesson) { document.body.dataset.screen = "lesson"; renderLesson(); } else home();
  $("#call").focus({ preventScroll: true });
}

// ---------------------------------------------------------------- English captions, for grown-ups who cannot read Marathi
$("#lang").onclick = () => {
  english = !english;
  $("#lang").ariaPressed = String(english);
  if (calling) show(captions.parts, captions);
  else if (lesson && tab === "do") renderDo();
};

// ---------------------------------------------------------------- keys
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") return calling ? closeTeacher() : lesson && home();
  if (e.target.tagName === "INPUT") return;
  if (/^[1-4]$/.test(e.key) && !calling) {
    const choices = [...document.querySelectorAll("#options button, #controls button.choice")];
    return choices[e.key - 1]?.click();
  }
  const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
  if (!step) return;
  const all = [...document.querySelectorAll("button, input, summary, a[href]")].filter((b) => !b.disabled && b.offsetParent);
  all[(all.indexOf(document.activeElement) + step + all.length) % all.length]?.focus();
  e.preventDefault();
});
document.addEventListener("visibilitychange", () => { if (document.hidden) stopSpeech(); });
voices(); // some browsers only start loading their voices when first asked

$("#back").onclick = () => home();
$("#call").onclick = callTeacher;
home();

// for the automated test
window.app = { get stars() { return starCount; }, get stage() { return stage; }, get view() { return view; }, get lesson() { return lesson; }, get teacher() { return teacher; }, get world() { return lastWorld; }, brain, practices, openLesson, reduced, mr };
