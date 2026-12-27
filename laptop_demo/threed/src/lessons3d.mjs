// The touchable 3D lessons. Each returns a view: a scene, how to frame it, and ui() for the panel.
// Every touch action also has a button, so a keyboard or TV remote can do the whole lesson.
import { THREE, mr, mesh, box, ball, tube, group, lit, label, reduced, rbox, canvasTexture, shiny } from "./stage.mjs";
import { MORE } from "./more.mjs";
import { shadow, steelPlate, plateLayout, laddoo, stick, bundle, child, tree, leaf, flower, mango, flame, cloud, earthTexture } from "./art.mjs";

const rand = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const shuffle = (list) => { for (let i = list.length - 1; i > 0; i--) { const j = rand(0, i); [list[i], list[j]] = [list[j], list[i]]; } return list; };
const btn = (t, on, more = {}) => ({ t, on, ...more });
const WOOD = 0xd9a45b, RED = 0xd64545, GREEN = 0x2e9e5b, BLUE = 0x2b59c3, YELLOW = 0xf2c14e, BROWN = 0x8a5a2b;

function drop(object) { object.removeFromParent(); object.traverse((o) => { o.geometry?.dispose(); for (const m of [].concat(o.material || [])) { m.map?.dispose(); m.dispose(); } }); }
// a soft mat on the table, with its name on the far edge
function mat(scene, x, z, w, d, color, text) {
  scene.add(shadow(w * 1.08, d * 1.14, x, -0.17, z + 0.06, 0.3, true), rbox(w, 0.1, d, 0.05, color, x, -0.12, z),
    rbox(w - 0.22, 0.02, d - 0.22, 0.01, new THREE.Color(color).lerp(new THREE.Color(0xffffff), 0.45).getHex(), x, -0.072, z));
  if (text) { const s = label(text, 0.55); s.position.set(x, 0.35, z - d / 2); scene.add(s); }
}
// the table that everything stands on (its top is at height y)
function table(scene, w, d, y, color, x = 0, z = 0) {
  scene.add(rbox(w, 0.4, d, 0.2, color, x, y - 0.2, z));
}
const fitBox = (x, y0, y1, z0, z1) => [[-x, y0, z0], [x, y1, z1]];
// answer buttons: the right number among believable others
function choices(right, others, done) {
  const values = [right];
  for (const v of [...others, right + 1, right - 1, right + 10, right + 2]) if (v >= 0 && values.length < 4 && !values.includes(v)) values.push(v);
  return shuffle(values).map((v) => btn(mr(v), () => done(v === right), { choice: true }));
}

// a bigger, invisible shape so that a small finger can hit a thin stick
function grip(g, w, h, d) { g.add(mesh(new THREE.BoxGeometry(w, h, d), 0, 0, 0, 0, { transparent: true, opacity: 0, depthWrite: false })); return g; }

function sticksView(ctx) {
  const scene = lit(0xfdf3df);
  const view = { scene, dir: [0, 1, 0.75] };
  view.put = (object, x, y, z) => ctx.stage.tween(object.position, { x, y, z });
  view.spawn = (make, from, handlers) => {
    const o = make();
    o.add(shadow(o.userData.wide || 0.34, 1.75, 0, -0.082, 0, 0.3));
    o.position.set(...from);
    Object.assign(o.userData, handlers);
    scene.add(o);
    return o;
  };
  return view;
}
const sticksFit = (view, z0, z1) => (aspect) => { view.fit = fitBox(4.55, -0.1, 0.5, z0, z1); view.dir = [0, 1, aspect < 1.3 ? 0.5 : 0.75]; };
const looseSlot = (i, x0, z0) => [x0 + (i % 10) * 0.37, 0.02, z0 + Math.floor(i / 10) * 1.65];
// More than ten loose sticks: two rows of shorter sticks, so that every one can be counted.
function layLoose(view, list, x0, z0) {
  const two = list.length > 10;
  list.forEach((o, i) => {
    o.scale.z = two ? 0.62 : 1;
    view.put(o, x0 + (i % 10) * 0.37, 0.02, z0 + (two ? (i < 10 ? -0.55 : 0.55) : 0));
  });
}
const bundleSlot = (i, x0, z0) => [x0 + (i % 5) * 0.82, 0.02, z0 + Math.floor(i / 5) * 1.65];

export function placeValue(ctx) {
  const view = sticksView(ctx), scene = view.scene;
  view.layout = sticksFit(view, -2.55, 3.25);
  view.layout(1.4);
  table(scene, 16, 13, -0.17, 0xf1dcb4);
  mat(scene, -2.3, -0.2, 4.4, 3.8, 0xbfd3f5, "दशक (गठ्ठे)");
  mat(scene, 2.3, -0.2, 4.4, 3.8, 0xc9ecd2, "एकक (सुट्या)");
  const jar = group(0, 0.2, 2.7, rbox(2.2, 0.62, 0.95, 0.14, 0xa9713d, 0, 0, 0));
  jar.add(rbox(1.95, 0.08, 0.72, 0.04, 0x6e4420, 0, 0.3, 0), shadow(2.7, 1.5, 0, -0.36, 0.05, 0.4, true));
  for (let i = 0; i < 9; i++) {
    const end = tube(0.075, 0.075, 0.62, 0xe3ae62, -0.72 + i * 0.18, 0.42, i % 2 ? 0.12 : -0.1);
    end.rotation.z = (i - 4) * -0.05;
    jar.add(end);
  }
  const jarName = label("काड्यांचा डबा — दाब", 0.42); jarName.position.set(0, -0.1, 0.62); jar.add(jarName);
  scene.add(jar);
  const tens = [], ones = [];
  let target, done, first = true;
  function arrange() {
    tens.forEach((o, i) => view.put(o, ...bundleSlot(i, -3.9, -0.9)));
    layLoose(view, ones, 0.65, -0.9);
    ctx.refresh();
  }
  const addOne = () => {
    if (done || ones.length >= 19) return;
    const o = view.spawn(() => grip(stick(), 0.34, 0.3, 1.6), [0, 0.5, 2.6], {});
    o.userData.tap = () => removeOne(o);
    ones.push(o); arrange();
  };
  const removeOne = (o = ones.at(-1)) => { if (done || !o) return; ones.splice(ones.indexOf(o), 1); drop(o); arrange(); };
  const tie = () => {
    if (done || ones.length < 10 || tens.length >= 9) return;
    ones.splice(0, 10).forEach(drop);
    const o = view.spawn(() => grip(bundle(), 0.8, 0.5, 1.6), [2, 0.6, 0], {});
    o.userData.tap = () => open(o);
    tens.push(o); arrange(); ctx.say("१० सुट्या काड्यांचा एक गठ्ठा झाला!", true);
  };
  const open = (o = tens.at(-1)) => {
    if (done || !o) return;
    if (ones.length > 9) return ctx.say("आधी काही सुट्या कमी कर.");
    tens.splice(tens.indexOf(o), 1); drop(o);
    for (let i = 0; i < 10; i++) { const s = view.spawn(() => grip(stick(), 0.34, 0.3, 1.6), [-2, 0.5, 0], {}); s.userData.tap = () => removeOne(s); ones.push(s); }
    arrange(); ctx.say("गठ्ठा सोडला: १० सुट्या काड्या.", true);
  };
  jar.userData.tap = addOne;
  function check() {
    const n = tens.length * 10 + ones.length;
    if (n === target && ones.length < 10) { done = true; ctx.refresh(); ctx.win(`${mr(target)} म्हणजे ${mr(tens.length)} दशक आणि ${mr(ones.length)} एकक.`); }
    else if (n === target) ctx.say("काड्या तेवढ्याच आहेत, पण १० सुट्या झाल्या की गठ्ठा बांधायचा.");
    else ctx.say(n < target ? "अजून काड्या हव्या. पुन्हा मोज." : "काड्या जास्त झाल्या. पुन्हा मोज.");
  }
  function round() {
    [...tens, ...ones].forEach(drop); tens.length = ones.length = 0; done = false;
    target = first ? 24 : rand(12, 48); first = false; arrange(); ctx.say("");
  }
  view.guide = () => {
    if (done) return { button: 0, say: "छान! हे काम पूर्ण झाले." };
    const T = Math.floor(target / 10);
    if (tens.length < T && ones.length >= 10) return { object: ones[4], button: 2, say: "दहा सुट्या झाल्या. आता गठ्ठा बांध.", run: tie };
    if (ones.length < (tens.length < T ? 10 : target % 10)) return { object: jar, button: 0, say: "डब्याला स्पर्श कर. एक काडी येईल.", run: addOne };
    if (tens.length * 10 + ones.length !== target) return ones.length ? { object: ones.at(-1), button: 1, say: "एक काडी जास्त आहे. ती काढ.", run: () => removeOne() } : { object: tens.at(-1), button: 3, say: "एक गठ्ठा सोड.", run: () => open() };
    return { button: 4, say: "आता तू तपास." };
  };
  view.ui = () => ({
    en: `Make the number ${target} with sticks.`,
    task: `काड्यांनी ${mr(target)} ही संख्या तयार कर.`,
    status: `गठ्ठे: ${mr(tens.length)} · सुट्या: ${mr(ones.length)}`,
    buttons: done ? [btn("नवीन काम ▶", round, { next: true })] : [
      btn("➕ काडी", addOne, { dis: ones.length >= 19 }), btn("➖ काडी", () => removeOne(), { dis: !ones.length }),
      btn("गठ्ठा बांध", tie, { dis: ones.length < 10 || tens.length >= 9 }), btn("गठ्ठा सोड", () => open(), { dis: !tens.length }),
      btn("✓ तपास", check, { main: true })],
  });
  round();
  return view;
}

export function addCarry(ctx) {
  const view = sticksView(ctx), scene = view.scene;
  view.layout = sticksFit(view, -2.55, 3.2);
  view.layout(1.4);
  table(scene, 16, 13, -0.17, 0xf1dcb4);
  mat(scene, -2.3, -1, 4.4, 2.3, 0xbfd3f5, "दशक");
  mat(scene, 2.3, -1, 4.4, 2.3, 0xc9ecd2, "एकक");
  mat(scene, -2.3, 2, 4.4, 2.3, 0xe4e7f0);
  mat(scene, 2.3, 2, 4.4, 2.3, 0xe4e7f0);
  let a, b, step, answers, pieces = [], tens, ones, newTens, newOnes, first = true;
  const make = (maker, from, list, w) => {
    const o = view.spawn(() => grip(maker(), w, 0.5, 1.6), from, {});
    pieces.push(o); list.push(o); o.userData.tap = () => act(o); return o;
  };
  function arrange() {
    layLoose(view, ones, 0.65, -1);
    tens.forEach((o, i) => view.put(o, ...bundleSlot(i, -3.9, -1)));
    newTens.forEach((o, i) => view.put(o, ...bundleSlot(i, -3.9, 2)));
    newOnes.forEach((o, i) => view.put(o, ...looseSlot(i, 0.65, 2)));
    ctx.refresh();
  }
  const moveOne = (o = newOnes.at(-1)) => { if (!o || !newOnes.includes(o)) return; newOnes.splice(newOnes.indexOf(o), 1); ones.push(o); next(); };
  const tie = () => {
    if (step !== "tie") return;
    ones.splice(0, 10).forEach(drop);
    step = "carry";
    const o = view.spawn(() => grip(bundle(), 0.8, 0.5, 1.6), [2.3, 0.5, -1], { tap: () => carry(o) });
    o.userData.drop = (p) => p.x < 0 && (carry(o), true);
    pieces.push(o); view.carried = o; arrange(); ctx.say("१० सुट्या काड्या झाल्या: एक नवा गठ्ठा. हा हातचा!", true);
  };
  const carry = (o) => { if (step !== "carry") return; step = "tens"; delete o.userData.drop; tens.push(o); arrange(); ctx.say("गठ्ठा दशकांत गेला.", true); next(); };
  const moveTen = (o = newTens.at(-1)) => { if (step !== "tens" || !o || !newTens.includes(o)) return; newTens.splice(newTens.indexOf(o), 1); tens.push(o); next(); };
  const act = (o) => (newOnes.includes(o) ? moveOne(o) : step === "tie" && ones.includes(o) ? tie() : moveTen(o));
  function next() {
    if (step === "ones" && !newOnes.length) step = "tie";
    if (step === "tens" && !newTens.length) step = "answer";
    arrange();
  }
  function round() {
    pieces.forEach(drop); pieces = []; tens = []; ones = []; newTens = []; newOnes = [];
    if (first) [a, b] = [27, 15];
    else { const ua = rand(4, 9), ub = rand(10 - ua, 9); [a, b] = [rand(1, 2) * 10 + ua, rand(1, 2) * 10 + ub]; }
    first = false; step = "ones";
    for (let i = 0; i < Math.floor(a / 10); i++) make(bundle, [-2.3, 0.02, -1], tens, 0.8);
    for (let i = 0; i < a % 10; i++) make(stick, [2.3, 0.02, -1], ones, 0.34);
    for (let i = 0; i < Math.floor(b / 10); i++) make(bundle, [-2.3, 0.02, 2], newTens, 0.8);
    for (let i = 0; i < b % 10; i++) make(stick, [2.3, 0.02, 2], newOnes, 0.34);
    answers = choices(a + b, [a + b - 10], (ok) => {
      if (!ok) return ctx.say("वरचे गठ्ठे आणि सुट्या पुन्हा मोज.");
      step = "done"; ctx.refresh(); ctx.win(`${mr(a)} + ${mr(b)} = ${mr(a + b)}. १० सुट्यांचा १ गठ्ठा म्हणजे हातचा.`);
    });
    arrange(); ctx.say("");
  }
  const HELP = { ones: "आधी खालच्या सुट्या काड्या वर आण. काडीला स्पर्श कर.", tie: "सुट्या दहा किंवा जास्त झाल्या का? गठ्ठा बांध.",
    carry: "नवा गठ्ठा दशकांकडे ओढ किंवा दाब.", tens: "आता खालचे गठ्ठे वर आण.", answer: "एकूण काड्या किती?", done: "छान!" };
  view.guide = () => {
    if (step === "ones") return { object: newOnes.at(-1), button: 0, say: "ही खालची सुटी काडी वर आण.", run: () => moveOne() };
    if (step === "tie") return { object: ones[4], button: 1, say: "दहा किंवा जास्त सुट्या झाल्या. गठ्ठा बांध.", run: tie };
    if (step === "carry") return { object: view.carried, button: 2, say: "हा नवा गठ्ठा दशकांत ने. हाच हातचा.", run: () => carry(view.carried) };
    if (step === "tens") return { object: newTens.at(-1), button: 3, say: "आता खालचा गठ्ठा वर आण.", run: () => moveTen() };
    return step === "answer" ? { controls: true, say: "आता तू गठ्ठे आणि सुट्या मोजून उत्तर निवड." } : { button: 0, say: "छान! हे काम पूर्ण झाले." };
  };
  view.ui = () => ({
    en: `${a} + ${b}: put the sticks together.`,
    task: `${mr(a)} + ${mr(b)} : काड्या एकत्र कर.`, status: HELP[step],
    buttons: step === "answer" ? answers : step === "done" ? [btn("नवीन काम ▶", round, { next: true })] : [
      btn("सुटी काडी वर", () => moveOne(), { dis: step !== "ones", main: step === "ones" }),
      btn("गठ्ठा बांध", tie, { dis: step !== "tie", main: step === "tie" }),
      btn("हातचा दशकांत ने", () => carry(view.carried), { dis: step !== "carry", main: step === "carry" }),
      btn("गठ्ठा वर आण", () => moveTen(), { dis: step !== "tens", main: step === "tens" })],
  });
  round();
  return view;
}

export function subBorrow(ctx) {
  const view = sticksView(ctx), scene = view.scene;
  view.layout = sticksFit(view, -2.55, 3.2);
  view.layout(1.4);
  table(scene, 16, 13, -0.17, 0xf1dcb4);
  mat(scene, -2.3, -1, 4.4, 2.3, 0xbfd3f5, "दशक");
  mat(scene, 2.3, -1, 4.4, 2.3, 0xc9ecd2, "एकक");
  mat(scene, 0, 2.1, 9, 2.1, 0xf6d3c4, "काढलेल्या काड्या");
  let a, b, done, answering, answers, tens, ones, outTens, outOnes, opened, pieces = [], first = true;
  const make = (maker, from, list, w) => {
    const o = view.spawn(() => grip(maker(), w, 0.5, 1.6), from, {});
    o.userData.tap = () => (w > 0.5 ? (needOpen() ? open(o) : takeTen(o)) : takeOne(o));
    o.userData.drop = (p) => p.z > 0.8 && (w > 0.5 ? takeTen(o) : takeOne(o));
    pieces.push(o); list.push(o); return o;
  };
  const needOpen = () => !opened && ones.length + outOnes.length < b % 10;
  const enough = () => outOnes.length === b % 10 && outTens.length === Math.floor(b / 10);
  function arrange() {
    layLoose(view, ones, 0.65, -1);
    tens.forEach((o, i) => view.put(o, ...bundleSlot(i, -3.9, -1)));
    outTens.forEach((o, i) => view.put(o, -3.9 + i * 0.82, 0.02, 2.1));
    outOnes.forEach((o, i) => view.put(o, 0.65 + i * 0.37, 0.02, 2.1));
    if (enough() && !answering) answering = true;
    ctx.refresh();
  }
  const takeOne = (o = ones.at(-1)) => {
    if (done || !o || !ones.includes(o)) return false;
    if (outOnes.length >= b % 10) return ctx.say("सुट्या पुरेशा काढल्या. आता गठ्ठे बघ."), false;
    ones.splice(ones.indexOf(o), 1); outOnes.push(o); o.scale.z = 1; delete o.userData.drop; arrange(); return true;
  };
  const takeTen = (o = tens.at(-1)) => {
    if (done || !o || !tens.includes(o)) return false;
    if (needOpen()) return ctx.say("आधी सुट्या काढायच्या. कमी पडत असतील तर गठ्ठा सोड."), false;
    if (outTens.length >= Math.floor(b / 10)) return ctx.say("गठ्ठे पुरेसे काढले."), false;
    tens.splice(tens.indexOf(o), 1); outTens.push(o); delete o.userData.drop; arrange(); return true;
  };
  const open = (o = tens.at(-1)) => {
    if (done || !o) return;
    if (!needOpen()) return ctx.say("आता गठ्ठा सोडायची गरज नाही.");
    opened = true; tens.splice(tens.indexOf(o), 1);
    const at = o.position.toArray(); drop(o);
    for (let i = 0; i < 10; i++) make(stick, at, ones, 0.34);
    arrange(); ctx.say("१ गठ्ठा सोडला: १० सुट्या वाढल्या.", true);
  };
  function round() {
    pieces.forEach(drop); pieces = []; tens = []; ones = []; outTens = []; outOnes = []; opened = false; done = false; answering = false;
    if (first) [a, b] = [32, 15];
    else { const ub = rand(3, 9), ua = rand(1, ub - 1), tb = rand(1, 2); [a, b] = [rand(tb + 1, 4) * 10 + ua, tb * 10 + ub]; }
    first = false;
    for (let i = 0; i < Math.floor(a / 10); i++) make(bundle, [-2.3, 0.02, -1], tens, 0.8);
    for (let i = 0; i < a % 10; i++) make(stick, [2.3, 0.02, -1], ones, 0.34);
    answers = choices(a - b, [(Math.floor(a / 10) - Math.floor(b / 10)) * 10 + (b % 10 - a % 10), a - b + 10], (ok) => {
      if (!ok) return ctx.say("वर उरलेल्या काड्या पुन्हा मोज.");
      done = true; ctx.refresh(); ctx.win(`${mr(a)} − ${mr(b)} = ${mr(a - b)}.`);
    });
    arrange(); ctx.say("");
  }
  view.guide = () => {
    if (done) return { button: 0, say: "छान! हे काम पूर्ण झाले." };
    if (answering) return { controls: true, say: "आता वर उरलेल्या काड्या तू मोज." };
    if (needOpen()) return { object: tens.at(-1), button: 1, say: "सुट्या काड्या कमी पडतात. एक गठ्ठा सोड.", run: () => open() };
    if (outOnes.length < b % 10) return { object: ones.at(-1), button: 0, say: "एक सुटी काडी काढ.", run: () => takeOne() };
    return { object: tens.at(-1), button: 2, say: "आता एक गठ्ठा काढ.", run: () => takeTen() };
  };
  view.ui = () => ({
    en: `Take ${b} sticks away from ${a} sticks.`,
    task: `${mr(a)} काड्यांतून ${mr(b)} काड्या काढ.`,
    status: done ? "छान!" : answering ? "वर किती काड्या उरल्या?" : `काढलेले गठ्ठे: ${mr(outTens.length)} · सुट्या: ${mr(outOnes.length)}`,
    buttons: done ? [btn("नवीन काम ▶", round, { next: true })] : answering ? answers : [
      btn("सुटी काढ", () => takeOne(), { dis: !ones.length }), btn("गठ्ठा सोड", () => open(), { dis: !tens.length }),
      btn("गठ्ठा काढ", () => takeTen(), { dis: !tens.length })],
  });
  round();
  return view;
}

const inPlate = (i, n) => plateLayout(n)[i];
function plate(scene, x, z, number) {
  const p = group(x, 0, z, steelPlate());
  if (number) { const s = label(mr(number), 0.42, "#ffffff", "#24305e", null); s.position.set(0, 0.1, 1.38); p.add(s); }
  scene.add(p); return p;
}
function plateSpots(n, aspect) {
  const columns = aspect < 0.8 ? Math.min(2, n) : n <= 3 ? n : Math.ceil(n / 2), rows = Math.ceil(n / columns);
  return { columns, rows, at: [...Array(n)].map((_, i) => {
    const inRow = Math.min(columns, n - Math.floor(i / columns) * columns);
    return [((i % columns) - (inRow - 1) / 2) * 2.55, (Math.floor(i / columns) - (rows - 1) / 2) * 2.85];
  }) };
}

export function mulGroups(ctx) {
  const scene = lit(0xfdf3df), view = { scene, dir: [0, 1, 0.7] };
  let groups, each, plates = [], step, answers, first = true, aspect = 1.4;
  table(scene, 18, 16, -0.03, 0xf1dcb4);
  view.layout = (a) => {
    aspect = a;
    if (!plates.length) return;
    const spots = plateSpots(plates.length, a);
    plates.forEach((p, i) => p.position.set(spots.at[i][0], 0, spots.at[i][1]));
    view.fit = fitBox(Math.max(3, spots.columns * 1.3), 0, 0.6, -spots.rows * 1.425 - 0.1, spots.rows * 1.425 + 0.25);
  };
  const relay = (p, fresh) => p.userData.sweets.forEach((s, i) => {
    const [x, y, z] = inPlate(i, p.userData.sweets.length);
    if (s !== fresh) ctx.stage.tween(s.position, { x, y, z });
  });
  const total = () => plates.reduce((n, p) => n + p.userData.sweets.length, 0);
  const add = (p) => {
    if (step !== "fill" || p.userData.sweets.length >= 9) return;
    const s = laddoo(); s.position.set(0, 1.5, 0); p.add(s); p.userData.sweets.push(s);
    relay(p, s);
    const [x, y, z] = inPlate(p.userData.sweets.length - 1, p.userData.sweets.length);
    ctx.stage.tween(s.position, { x, y, z }); ctx.refresh();
  };
  const remove = (p) => { if (step !== "fill" || !p.userData.sweets.length) return; drop(p.userData.sweets.pop()); relay(p); ctx.stage.invalidate(); ctx.refresh(); };
  function check() {
    if (plates.every((p) => p.userData.sweets.length === each)) { step = "answer"; ctx.refresh(); ctx.say("सगळे गट समान आहेत!", true); }
    else ctx.say(`प्रत्येक ताटलीत ${mr(each)} लाडू हवेत. प्रत्येक ताटली मोज.`);
  }
  function round() {
    plates.forEach(drop);
    [groups, each] = first ? [4, 3] : [rand(2, 6), rand(2, 5)]; first = false; step = "fill";
    plates = [...Array(groups)].map((_, i) => {
      const p = plate(scene, 0, 0, i + 1); p.userData.sweets = []; p.userData.tap = () => add(p); return p;
    });
    view.layout(aspect);
    ctx.stage.frameCamera();
    answers = choices(groups * each, [groups + each, groups * each - each], (ok) => {
      if (!ok) return ctx.say(`${mr(each)} चे ${mr(groups)} गट. सगळे लाडू मोज.`);
      step = "done"; ctx.refresh();
      ctx.win(`${Array(groups).fill(mr(each)).join(" + ")} = ${mr(groups * each)}, म्हणजे ${mr(groups)} × ${mr(each)} = ${mr(groups * each)}.`);
    });
    ctx.refresh(); ctx.say("");
  }
  view.guide = () => {
    if (step === "done") return { button: 0, say: "छान! हे काम पूर्ण झाले." };
    if (step === "answer") return { controls: true, say: "आता सगळे लाडू तू मोज आणि उत्तर निवड." };
    const i = plates.findIndex((p) => p.userData.sweets.length < each);
    if (i >= 0) return { object: plates[i], button: i, say: `ताटली ${mr(i + 1)} ला स्पर्श कर. एक लाडू येईल.`, run: () => add(plates[i]) };
    return { button: plates.length + 1, say: "आता तू तपास." };
  };
  view.ui = () => ({
    en: `${groups} plates: put ${each} laddoos in each. Touch a plate.`,
    task: `${mr(groups)} ताटल्या, प्रत्येकीत ${mr(each)} लाडू ठेव. ताटलीला स्पर्श कर.`,
    status: step === "answer" ? `${mr(groups)} × ${mr(each)} = ?` : `लाडू ठेवलेल्या ताटल्या: ${mr(plates.filter((p) => p.userData.sweets.length).length)}`,
    buttons: step === "done" ? [btn("नवीन काम ▶", round, { next: true })] : step === "answer" ? answers : [
      ...plates.map((p, i) => btn(`ताटली ${mr(i + 1)} ➕ (${mr(p.userData.sweets.length)})`, () => add(p), { dis: p.userData.sweets.length >= 9 })),
      btn("➖ एक काढ", () => remove([...plates].reverse().find((p) => p.userData.sweets.length > each) || [...plates].reverse().find((p) => p.userData.sweets.length)), { dis: !total() }),
      btn("✓ तपास", check, { main: true })],
  });
  round();
  return view;
}

export function division(ctx) {
  const scene = lit(0xeef6ff), view = { scene, dir: [0, 0.85, 1] };
  table(scene, 18, 14, -0.03, 0xf1dcb4, 0, 4.4);
  scene.add(box(30, 0.1, 20, 0xbfd9ef, 0, -1.2, -6));
  let count, kids, plates = [], pile = [], step, answers, first = true;
  const pileSpot = (i) => ({ x: ((i % 8) - 3.5) * 0.62, y: 0, z: 2.3 + Math.floor(i / 8) * 0.85 });
  function arrange() {
    pile.forEach((s, i) => ctx.stage.tween(s.position, pileSpot(i)));
    plates.forEach((p) => p.userData.sweets.forEach((s, i) => { const [x, y, z] = inPlate(i, p.userData.sweets.length); ctx.stage.tween(s.position, { x: p.position.x + x, y, z: p.position.z + z }); }));
    ctx.refresh();
  }
  const give = (p, s = pile.at(-1)) => {
    if (step !== "share" || !s || !pile.includes(s) || p.userData.sweets.length >= 9) return false;
    pile.splice(pile.indexOf(s), 1); p.userData.sweets.push(s); arrange(); return true;
  };
  const back = (s) => {
    const p = plates.find((q) => q.userData.sweets.includes(s));
    if (step !== "share" || !p) return;
    p.userData.sweets.splice(p.userData.sweets.indexOf(s), 1); pile.push(s); arrange();
  };
  function check() {
    const sizes = plates.map((p) => p.userData.sweets.length);
    if (pile.length) ctx.say("अजून लाडू उरले आहेत. ते पण वाटा.");
    else if (new Set(sizes).size > 1) ctx.say("सगळ्यांना सारखे मिळाले नाहीत. एक-एक करून वाट.");
    else { step = "answer"; ctx.refresh(); ctx.say("समान वाटणी झाली!", true); }
  }
  function round() {
    [...plates.flatMap((p) => p.userData.sweets), ...pile, ...plates].forEach(drop);
    const share = first ? 4 : rand(2, 6); kids = first ? 3 : rand(2, 4); first = false; count = share * kids; step = "share";
    plates = [...Array(kids)].map((_, i) => {
      const p = plate(scene, (i - (kids - 1) / 2) * 2.5, -0.35, i + 1); p.userData.sweets = []; p.userData.tap = () => give(p); p.userData.name = true;
      const who = child(i); who.position.set(0, 0, -1.7); p.add(who);
      return p;
    });
    const half = Math.max(2.75, kids * 1.25);
    view.fit = fitBox(half, 0, 1.3, -2.5, pileSpot(count - 1).z + 0.4);
    view.fit[0][1] = 0; view.fit[1][1] = 1.5;
    ctx.stage.frameCamera();
    pile = [...Array(count)].map((_, i) => {
      const s = laddoo(); s.position.copy(pileSpot(i)); scene.add(s);
      s.userData.tap = () => (pile.includes(s) ? ctx.say("लाडू ओढून ताटलीत ठेव, किंवा ताटलीला स्पर्श कर.") : back(s));
      s.userData.drop = (point) => {
        const p = plates.find((q) => Math.hypot(point.x - q.position.x, point.z - q.position.z) < 1.3 || (Math.abs(point.x - q.position.x) < 1.2 && point.z < q.position.z));
        return !!p && give(p, s);
      };
      return s;
    });
    answers = choices(share, [count - kids, kids], (ok) => {
      if (!ok) return ctx.say("एका ताटलीतले लाडू मोज.");
      step = "done"; ctx.refresh(); ctx.win(`${mr(count)} ÷ ${mr(kids)} = ${mr(share)}.`);
    });
    arrange(); ctx.say("");
  }
  view.guide = () => {
    if (step === "done") return { button: 0, say: "छान! हे काम पूर्ण झाले." };
    if (step === "answer") return { controls: true, say: "आता एका ताटलीतले लाडू तू मोज." };
    if (!pile.length) return { button: plates.length + 1, say: "सगळे वाटले. आता तू तपास." };
    const i = plates.reduce((best, p, k) => (p.userData.sweets.length < plates[best].userData.sweets.length ? k : best), 0);
    return { object: pile.at(-1), to: plates[i], button: i, say: `हा लाडू ताटली ${mr(i + 1)} मध्ये ठेव.`, run: () => give(plates[i]) };
  };
  view.ui = () => ({
    en: `Share ${count} laddoos equally among ${kids} children. Drag a laddoo or touch a plate.`,
    task: `${mr(count)} लाडू ${mr(kids)} मुलांना सारखे वाट. लाडू ओढ किंवा ताटलीला स्पर्श कर.`,
    status: step === "answer" ? "प्रत्येकाला किती लाडू मिळाले?" : `वाटायचे उरले: ${mr(pile.length)}`,
    buttons: step === "done" ? [btn("नवीन काम ▶", round, { next: true })] : step === "answer" ? answers : [
      ...plates.map((p, i) => btn(`मूल ${mr(i + 1)} ला दे (${mr(p.userData.sweets.length)})`, () => give(p), { dis: !pile.length || p.userData.sweets.length >= 9 })),
      btn("परत घे", () => back([...plates].sort((a, b) => b.userData.sweets.length - a.userData.sweets.length)[0].userData.sweets.at(-1)), { dis: pile.length === count }),
      btn("✓ तपास", check, { main: true })],
  });
  round();
  return view;
}

// a plain roasted bhakri: uneven brown patches and no lines, so nothing on it looks like a cut
function bhakriTexture() {
  return canvasTexture(512, 512, (ctx) => {
    const base = ctx.createRadialGradient(256, 256, 40, 256, 256, 256);
    base.addColorStop(0, "#efd29a"); base.addColorStop(0.82, "#e4bd7c"); base.addColorStop(1, "#c99755");
    ctx.fillStyle = base; ctx.fillRect(0, 0, 512, 512);
    let seed = 13;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 260; i++) {
      const x = random() * 512, y = random() * 512, big = i < 36, r = big ? 12 + random() * 22 : 2 + random() * 5;
      const spot = ctx.createRadialGradient(x, y, 0, x, y, r);
      spot.addColorStop(0, big ? "rgba(146,88,34,.55)" : "rgba(130,78,30,.5)"); spot.addColorStop(1, "rgba(150,92,36,0)");
      ctx.fillStyle = spot; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
    }
  });
}

export function fraction(ctx) {
  const scene = lit(0xfff1e3), view = { scene, dir: [0, 1, 0.55], fit: fitBox(3.5, -0.25, 0.35, -3.45, 3.5) };
  table(scene, 18, 16, -0.33, 0xc9925a);
  const thali = new THREE.Mesh(new THREE.LatheGeometry([[0, -0.29], [3.05, -0.29], [3.32, -0.2], [3.5, 0.02], [3.42, 0.04], [3.22, -0.09], [3, -0.13], [0, -0.13]]
    .map(([x, y]) => new THREE.Vector2(x, y)), 64), shiny(0xc9d2e0, { side: THREE.DoubleSide }));
  scene.add(shadow(7.9, 7.9, 0, -0.325, 0.15, 0.4), thali);
  let parts, taken, pieces = [], want, done, first = true;
  function cut(n) {
    pieces.forEach(drop); parts = n; taken = new Set(); done = false;
    const skin = bhakriTexture();
    pieces = [...Array(n)].map((_, i) => {
      const angle = (Math.PI * 2) / n, middle = angle * (i + 0.5), out = [Math.sin(middle), Math.cos(middle)];
      const piece = group(out[0] * gap(n), 0, out[1] * gap(n));
      piece.add(mesh(new THREE.CylinderGeometry(2.6, 2.55, 0.26, Math.max(4, Math.ceil(64 / n)), 1, false, angle * i, angle), 0xffffff, 0, 0, 0, { map: skin }));
      // the soft inside, seen where it was cut
      if (n > 1) for (const a of [angle * i, angle * (i + 1)]) {
        const face = new THREE.Mesh(new THREE.PlaneGeometry(2.55, 0.24), new THREE.MeshLambertMaterial({ color: 0xfbe6b8, side: THREE.DoubleSide }));
        face.position.set(Math.sin(a) * 1.28, 0, Math.cos(a) * 1.28);
        face.rotation.y = a + Math.PI / 2;
        piece.add(face);
      }
      // an orange rim under a piece that has been taken
      const mark = new THREE.Mesh(new THREE.CylinderGeometry(2.72, 2.72, 0.06, Math.max(4, Math.ceil(64 / n)), 1, false, angle * i, angle), new THREE.MeshBasicMaterial({ color: 0xff8a00 }));
      mark.position.y = -0.13;
      mark.visible = false;
      piece.add(mark);
      piece.userData = { tap: () => toggle(i), out, mark };
      scene.add(piece); return piece;
    });
    ctx.stage.invalidate();
    ctx.refresh();
  }
  const gap = (n) => (n > 1 ? 0.06 : 0);
  function toggle(i) {
    if (done || parts === 1) return;
    taken.has(i) ? taken.delete(i) : taken.add(i);
    const piece = pieces[i], on = taken.has(i), far = on ? 0.45 : gap(parts);
    ctx.stage.tween(piece.position, { x: piece.userData.out[0] * far, y: on ? 0.3 : 0, z: piece.userData.out[1] * far });
    piece.children[0].material.emissive.set(on ? 0x55400a : 0x000000);
    piece.userData.mark.visible = on;
    ctx.stage.invalidate(); ctx.refresh();
  }
  function check() {
    const [top, bottom] = want;
    if (parts === 1) return ctx.say("आधी भाकरीचे तुकडे कर.");
    if (parts === bottom && taken.size === top) ctx.win(`${mr(top)}/${mr(bottom)}: ${mr(bottom)} समान भागांपैकी ${mr(top)} भाग घेतले.`);
    else if (taken.size * bottom === top * parts) ctx.win(`${mr(taken.size)}/${mr(parts)} हे ${mr(top)}/${mr(bottom)} एवढेच आहे.`);
    else return ctx.say("किती समान भाग केले आणि किती घेतले ते पुन्हा बघ.");
    done = true; ctx.refresh();
  }
  function round() {
    want = first ? [3, 4] : [[1, 2], [1, 4], [2, 3], [1, 3], [5, 6], [3, 8], [2, 4]][rand(0, 6)]; first = false;
    cut(1); ctx.say("");
  }
  view.guide = () => {
    if (done) return { button: 0, say: "छान! हे काम पूर्ण झाले." };
    const [top, bottom] = want, at = [2, 3, 4, 6, 8].indexOf(bottom);
    if (parts !== bottom) return { object: pieces[0], button: at, say: `आधी भाकरीचे ${mr(bottom)} समान भाग कर.`, run: () => cut(bottom) };
    if (taken.size < top) { const i = [...Array(parts).keys()].find((k) => !taken.has(k)); return { object: pieces[i].children[0], offset: pieces[i].userData.out, button: 5, say: "या तुकड्याला स्पर्श कर.", run: () => toggle(i) }; }
    if (taken.size > top) return { button: 6, say: "एक तुकडा जास्त आहे. परत ठेव.", run: () => toggle([...taken].at(-1)) };
    return { button: 7, say: "आता तू तपास." };
  };
  view.ui = () => ({
    en: `Take ${want[0]}/${want[1]} of the bhakri. First cut it, then touch the pieces.`,
    task: `भाकरीचा ${mr(want[0])}/${mr(want[1])} भाग घे. आधी काप, मग तुकड्यांना स्पर्श कर.`,
    status: parts === 1 ? "अख्खी भाकरी" : `समान भाग: ${mr(parts)} · घेतलेले: ${mr(taken.size)}`,
    buttons: done ? [btn("नवीन काम ▶", round, { next: true })] : [
      ...[2, 3, 4, 6, 8].map((n) => btn(`🔪 ${mr(n)} भाग`, () => cut(n), { pressed: parts === n })),
      btn("एक तुकडा घे", () => toggle([...Array(parts).keys()].find((i) => !taken.has(i))), { dis: parts === 1 || taken.size === parts }),
      btn("एक परत ठेव", () => toggle([...taken].at(-1)), { dis: !taken.size }),
      btn("✓ तपास", check, { main: true })],
  });
  round();
  return view;
}

export function area(ctx) {
  const scene = lit(0xeaf6ea), view = { scene, dir: [0, 1, 0.6], paint: true };
  table(scene, 18, 16, -0.16, 0xbfdfae);
  let w, h, cells = [], outline = null, step, answers, first = true;
  const filled = () => cells.filter((c) => c.userData.tile).length;
  const lay = (cell, again = false) => {
    if (step !== "fill") return;
    if (cell.userData.tile) { if (again) return; drop(cell.userData.tile); cell.userData.tile = null; }
    else {
      const color = (cell.userData.x + cell.userData.z) % 2 ? 0x4a8ae0 : 0x3163c9;
      const t = group(0, 1.2, 0, rbox(0.9, 0.22, 0.9, 0.07, color, 0, 0, 0), rbox(0.62, 0.03, 0.62, 0.015, new THREE.Color(color).offsetHSL(0, 0, 0.1).getHex(), 0, 0.11, 0));
      cell.add(t); cell.userData.tile = t; ctx.stage.tween(t.position, { y: 0.14 }, 0.25);
    }
    if (filled() === w * h) { step = "answer"; ctx.say("आयत पूर्ण भरला!", true); }
    ctx.refresh();
  };
  function round() {
    cells.forEach(drop); if (outline) drop(outline);
    [w, h] = first ? [4, 3] : [rand(2, 6), rand(2, 5)]; first = false; step = "fill";
    cells = [];
    for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
      const cell = group(x - (w - 1) / 2, 0, z - (h - 1) / 2, rbox(0.94, 0.08, 0.94, 0.03, 0xfffdf6, 0, 0, 0));
      cell.userData = { x, z, tile: null, tap: () => lay(cell), paint: () => lay(cell, true) };
      scene.add(cell); cells.push(cell);
    }
    outline = group(0, -0.06, 0, rbox(w + 0.34, 0.1, h + 0.34, 0.05, RED, 0, 0, 0), shadow(w + 1, h + 1, 0, -0.09, 0.08, 0.3, true));
    scene.add(outline);
    view.fit = fitBox(Math.max(2.2, w / 2 + 0.35), 0, 0.35, -h / 2 - 0.35, h / 2 + 0.35);
    ctx.stage.frameCamera();
    answers = choices(w * h, [2 * (w + h), w + h], (ok) => {
      if (!ok) return ctx.say("आतले चौरस ओळीने मोज.");
      step = "done"; ctx.refresh(); ctx.win(`${mr(h)} ओळी × ${mr(w)} चौरस = ${mr(w * h)} चौरस एकक.`);
    });
    ctx.refresh(); ctx.say("");
  }
  view.guide = () => {
    if (step === "done") return { button: 0, say: "छान! हे काम पूर्ण झाले." };
    if (step === "answer") return { controls: true, say: "आता आतले चौरस तू ओळीने मोज." };
    const cell = cells.find((c) => !c.userData.tile);
    return { object: cell, button: 0, say: "या रिकाम्या जागी एक फरशी ठेव.", run: () => lay(cell) };
  };
  view.ui = () => ({
    en: "Fill the red rectangle with square tiles. Touch, or slide your finger.",
    task: "लाल आयत चौरस फरशांनी भर. स्पर्श कर किंवा बोट फिरव.",
    status: step === "answer" ? "या आयताचे क्षेत्रफळ किती चौरस?" : `ठेवलेल्या फरशा: ${mr(filled())}`,
    buttons: step === "done" ? [btn("नवीन काम ▶", round, { next: true })] : step === "answer" ? answers : [
      btn("➕ एक फरशी", () => lay(cells.find((c) => !c.userData.tile)), { main: true }),
      btn("➕ एक ओळ", () => { const row = cells.find((c) => !c.userData.tile).userData.z; cells.filter((c) => c.userData.z === row).forEach((c) => lay(c, true)); })],
  });
  round();
  return view;
}

export function plant(ctx) {
  const scene = lit(0xcfeaff), view = { scene, dir: [0.1, 0.12, 1], fit: [[-2.35, -2.55, -0.3], [2.35, 4.05, 0.3]] };
  scene.add(rbox(16, 3.3, 0.4, 0.1, 0x8a5a2b, 0, -2.05, -0.9), box(16, 1.5, 0.05, 0x75491f, 0, -2.6, -0.68), rbox(16, 0.22, 1.7, 0.1, 0x67b04c, 0, -0.45, -0.5));
  for (let i = 0; i < 46; i++) { // pebbles in the soil and tufts of grass
    const x = ((i * 2.93) % 10) - 5, pebble = ball(0.05 + (i % 3) * 0.025, i % 2 ? 0xc29a6b : 0x6b4420, x, -0.75 - ((i * 0.61) % 2.6), -0.68);
    pebble.scale.y = 0.7;
    const tuft = mesh(new THREE.ConeGeometry(0.06, 0.24 + (i % 3) * 0.07, 6), i % 2 ? 0x57a63f : 0x79c255, x * 1.1, -0.24, -0.15 - (i % 4) * 0.22);
    scene.add(pebble, tuft);
  }
  const sun = group(-2.3, 3.6, -1.5, ball(0.5, 0xffd23f, 0, 0, 0, { emissive: 0xcc8800 }));
  scene.add(sun, cloud(2.4, 3.3, -1.6, 0.9), cloud(-2.9, 1.7, -2, 0.7));
  const plantGroup = group();
  scene.add(plantGroup);
  const parts = {};
  const part = (key, name, object) => { object.userData.tap = () => choose(key); parts[key] = { name, object }; plantGroup.add(object); };
  const rod = (ax, ay, bx, by, r, color) => {
    const d = new THREE.Vector2(bx - ax, by - ay), t = tube(r * 0.6, r, d.length(), color, (ax + bx) / 2, (ay + by) / 2, 0);
    t.rotation.z = -Math.atan2(d.x, d.y);
    return group(0, 0, 0, t, ball(r * 0.6, color, bx, by, 0));
  };
  const ROOT = 0xf4e2c0;
  part("root", "मूळ", group(0, 0, 0, rod(0, -0.35, 0.05, -2.2, 0.16, ROOT), rod(0, -0.6, -0.7, -1.3, 0.1, ROOT), rod(-0.7, -1.3, -1.25, -1.75, 0.065, ROOT), rod(0, -0.8, 0.75, -1.5, 0.1, ROOT), rod(0.75, -1.5, 1.2, -2.1, 0.065, ROOT),
    rod(0.02, -1.4, -0.6, -2.3, 0.08, ROOT), rod(-0.7, -1.3, -0.95, -2.2, 0.04, ROOT), rod(0.75, -1.5, 1.45, -1.45, 0.04, ROOT), rod(0, -0.45, 0.85, -0.85, 0.07, ROOT),
    mesh(new THREE.BoxGeometry(2.8, 2, 0.6), 0, 0, -1.4, 0, { transparent: true, opacity: 0, depthWrite: false })));
  part("stem", "खोड", group(0, 0, 0, tube(0.15, 0.24, 3.35, 0x57913c, 0, 1.25, 0), tube(0.19, 0.2, 0.07, 0x457a2e, 0, 0.8, 0), tube(0.17, 0.18, 0.07, 0x457a2e, 0, 1.6, 0), tube(0.16, 0.17, 0.07, 0x457a2e, 0, 2.25, 0)));
  const leafAt = (x, y, turn, length = 1.55) => { const l = leaf(length, length * 0.55); l.position.set(x, y, 0.02); l.rotation.z = turn; return l; };
  part("leaf", "पान", group(0, 0, 0, leafAt(-0.12, 0.62, Math.PI - 0.22), leafAt(0.12, 1.6, 0.3), leafAt(-0.12, 2.22, Math.PI - 0.5, 1.4)));
  const bloom = flower(); bloom.position.set(0, 3.2, 0.1);
  part("flower", "फूल", bloom);
  const ripe = mango(); ripe.position.set(1.3, 0.45, 0.2);
  part("fruit", "फळ", group(0, 0, 0, ripe, rod(0.1, 0.9, 0.75, 1.2, 0.07, 0x57913c), rod(0.75, 1.2, 1.25, 1.03, 0.05, 0x57913c)));
  const QUESTIONS = shuffle([["root", "मातीतून पाणी घेणारा भाग दाखव."], ["leaf", "अन्न तयार करणारा भाग दाखव."], ["stem", "पाणी पानांपर्यंत नेणारा भाग दाखव."], ["flower", "ज्यापासून फळ होते तो भाग दाखव."], ["fruit", "ज्यात बी असते तो भाग दाखव."]]);
  let at = 0, done = false, tag = null;
  function choose(key) {
    if (tag) drop(tag);
    const { name, object } = parts[key], middle = new THREE.Box3().setFromObject(object).getCenter(new THREE.Vector3());
    tag = label(name, 0.55); tag.position.copy(middle).add(new THREE.Vector3(key === "stem" ? 1 : 0, 0.3, 0.8)); scene.add(tag);
    ctx.stage.invalidate();
    if (done) return;
    if (key !== QUESTIONS[at][0]) return ctx.say(`हे ${name} आहे. पुन्हा विचार कर.`);
    if (++at === QUESTIONS.length) { at--; done = true; ctx.win("वनस्पतीचे सगळे भाग ओळखले!"); }
    else ctx.say(`बरोबर! हे ${name} आहे.`, true);
    ctx.refresh();
  }
  view.ui = () => ({
    en: `${{ root: "Show the part that takes water from the soil.", leaf: "Show the part that makes food.", stem: "Show the part that carries water to the leaves.", flower: "Show the part that becomes a fruit.", fruit: "Show the part that holds the seed." }[QUESTIONS[at][0]]} Touch the plant.`,
    task: QUESTIONS[at][1] + " झाडावर स्पर्श कर.",
    status: `प्रश्न ${mr(at + 1)} / ${mr(QUESTIONS.length)}`,
    buttons: done ? [btn("पुन्हा खेळा ▶", () => { shuffle(QUESTIONS); at = 0; done = false; if (tag) { drop(tag); tag = null; } ctx.say(""); ctx.refresh(); }, { next: true })]
      : Object.entries(parts).map(([key, p]) => btn(p.name, () => choose(key))),
  });
  view.quiet = () => { if (tag) { drop(tag); tag = null; ctx.stage.invalidate(); } };
  view.guide = () => (done ? { button: 0, say: "छान! हे काम पूर्ण झाले." } : { controls: true, say: "झाडावरचा भाग शोधून त्याला तू स्पर्श कर." });
  view.targets = parts;
  return view;
}

export function dayNight(ctx) {
  // seen from above and a little in front, so that the village (well north) never goes out of sight
  const scene = lit(0x0b1026, 0, 0.55, 0), view = { scene, dir: [0, 1, 0.55] };
  view.layout = (aspect) => {
    const near = aspect < 1.25; // on a narrow screen the Sun moves in closer
    sun.position.x = near ? -2.85 : -3.9;
    view.fit = [[near ? -3.6 : -4.8, -0.2, -2.45], [near ? 3.2 : 3.6, 1.8, 2.3]];
  };
  const sunlight = new THREE.DirectionalLight(0xfff0c8, 2.5);
  sunlight.position.set(-10, 0.5, 0);
  const sun = group(-3.9, 0, 0, mesh(new THREE.SphereGeometry(0.72, 28, 18), 0xffd23f, 0, 0, 0, { emissive: 0xffa000 }));
  const halo = (r, opacity) => new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffb325, transparent: true, opacity, depthWrite: false }));
  sun.add(halo(0.86, 0.22), halo(1.02, 0.1));
  const sunName = label("सूर्य", 0.45); sunName.position.set(0, 0.5, 1.15); sun.add(sunName);
  const stars = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute([...Array(220)].flatMap(() => [rand(-200, 200) / 10, -rand(40, 120) / 10, rand(-150, 100) / 10]), 3));
  scene.add(sunlight, sun, new THREE.Points(stars, new THREE.PointsMaterial({ color: 0xffffff, size: 0.07 })));
  const earth = group(0.9, 0, 0, mesh(new THREE.SphereGeometry(2, 48, 32), 0xffffff, 0, 0, 0, { map: earthTexture() }));
  const air = new THREE.Mesh(new THREE.SphereGeometry(2.1, 40, 24), new THREE.MeshBasicMaterial({ color: 0x66c4ff, transparent: true, opacity: 0.16, side: THREE.BackSide, depthWrite: false }));
  air.position.copy(earth.position);
  const LATITUDE = 0.82, up = new THREE.Vector3(Math.cos(LATITUDE), Math.sin(LATITUDE), 0);
  const windows = [];
  const home = (x, z, color) => {
    const pane = box(0.1, 0.11, 0.02, 0x8fb4d9, 0, 0.14, 0.17);
    const side = box(0.02, 0.11, 0.1, 0x8fb4d9, -0.17, 0.14, 0);
    windows.push(pane, side);
    const roof = mesh(new THREE.ConeGeometry(0.29, 0.24, 4), color, 0, 0.4, 0); roof.rotation.y = Math.PI / 4;
    return group(x, 0, z, box(0.32, 0.28, 0.32, 0xfff4dc, 0, 0.14, 0), roof, pane, side);
  };
  const green = mesh(new THREE.CylinderGeometry(0.62, 0.7, 0.09, 24), 0x8fd16a, 0, -0.01, 0);
  const village = group(0, 0, 0, green, home(-0.2, 0.1, RED), home(0.27, -0.12, 0xe58a2b), home(0.12, 0.34, 0x8c5fd0), tree(0.27));
  village.children.at(-1).position.set(-0.22, 0, -0.32);
  village.position.copy(up).multiplyScalar(2.02);
  village.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), up);
  const name = label("आपले गाव", 0.38); name.position.copy(up).multiplyScalar(3.05);
  earth.add(village, name);
  scene.add(earth, air);
  const TASKS = [["night", "आपल्या गावात रात्र कर."], ["noon", "आपल्या गावात दुपार कर (सूर्य डोक्यावर)."], ["morning", "आपल्या गावात पहाट कर (अंधारातून उजेडात येताना)."]];
  let at = 0, done = false;
  const START = 2.04; // late morning: neither night, noon nor dawn
  earth.rotation.y = START;
  const facing = () => -Math.cos(earth.rotation.y); // 1: the village looks straight at the Sun
  const now = () => (facing() > 0.45 ? (facing() > 0.85 ? "दुपार" : "दिवस") : facing() < -0.45 ? "रात्र" : Math.sin(earth.rotation.y) > 0 ? "पहाट" : "संध्याकाळ");
  let shown = "";
  view.tick = () => { // lamps come on after dark, and the words below the picture follow the Earth
    const dark = facing() < 0.1;
    windows.forEach((w) => { w.material.color.set(dark ? 0xffd95e : 0x8fb4d9); w.material.emissive.set(dark ? 0xffb300 : 0x000000); });
    if (shown !== now()) { shown = now(); queueMicrotask(ctx.refresh); }
    return false;
  };
  const turn = (by) => ctx.stage.tween(earth.rotation, { y: earth.rotation.y + by }, 0.5);
  view.swipe = (dx) => { earth.rotation.y += dx * 5; ctx.refresh(); };
  earth.userData.tap = () => { turn(Math.PI / 4); setTimeout(ctx.refresh, 550); };
  function check() {
    const f = facing(), ok = { night: f < -0.6, noon: f > 0.85, morning: Math.abs(f) < 0.45 && Math.sin(earth.rotation.y) > 0 }[TASKS[at][0]];
    if (!ok) return ctx.say(`आता गावात ${now()} आहे. पृथ्वी अजून फिरव.`);
    if (++at === TASKS.length) { at--; done = true; ctx.win("पृथ्वी स्वतःभोवती फिरते, म्हणून दिवस आणि रात्र होतात."); }
    else ctx.say("बरोबर!", true);
    ctx.refresh();
  }
  view.guide = () => (done ? { button: 0, say: "छान! हे काम पूर्ण झाले." } : { object: earth.children[0], swipe: true, button: 0, say: "पृथ्वी हळू फिरव आणि आपले गाव बघ.", run: () => { turn(Math.PI / 4); setTimeout(ctx.refresh, 550); } });
  view.ui = () => ({
    en: `${{ night: "Make it night in our village.", noon: "Make it noon in our village (Sun overhead).", morning: "Make it dawn in our village (from dark into light)." }[TASKS[at][0]]} Turn the Earth with your finger.`,
    task: TASKS[at][1] + " पृथ्वी बोटाने फिरव.",
    status: `प्रश्न ${mr(at + 1)} / ${mr(TASKS.length)} · गावात आता: ${now()} · चित्र प्रमाणात नाही: सूर्य खूप मोठा आहे.`,
    buttons: done ? [btn("पुन्हा खेळा ▶", () => { at = 0; done = false; earth.rotation.y = START; ctx.stage.invalidate(); ctx.say(""); ctx.refresh(); }, { next: true })] : [
      btn("पृथ्वी फिरव ⟲", () => { turn(Math.PI / 4); setTimeout(ctx.refresh, 550); }),
      btn("✓ तपास", check, { main: true })],
  });
  view.earth = earth;
  return view;
}

export function matter(ctx) {
  const scene = lit(0xf1f4fb), view = { scene, dir: [0.15, 0.25, 1], fit: [[-2.45, -3.65, -1.3], [2.45, 2.4, 1.3]] };
  scene.add(rbox(20, 0.4, 9, 0.2, 0xd9b98c, 0, -3.75, -1), shadow(6.4, 3.8, 0, -3.54, 0, 0.35));
  for (const x of [-2.2, 2.2]) for (const z of [-1.15, 1.15]) scene.add(tube(0.08, 0.1, 1.2, 0x5a6275, x, -2.95, z));
  scene.add(rbox(4.75, 0.14, 2.75, 0.05, 0x6b748a, 0, -2.38, 0));
  const glass = group(0, 0, 0);
  const pane = new THREE.Mesh(new THREE.BoxGeometry(4.4, 4.55, 2.4), new THREE.MeshBasicMaterial({ color: 0x9fd4ff, transparent: true, opacity: 0.13, side: THREE.BackSide, depthWrite: false }));
  glass.add(pane);
  for (const x of [-2.2, 2.2]) for (const z of [-1.2, 1.2]) glass.add(tube(0.045, 0.045, 4.55, 0x7f8aa3, x, 0, z));
  for (const y of [-2.28, 2.28]) { for (const z of [-1.2, 1.2]) glass.add(box(4.45, 0.08, 0.08, 0x7f8aa3, 0, y, z)); for (const x of [-2.2, 2.2]) glass.add(box(0.08, 0.08, 2.45, 0x7f8aa3, x, y, 0)); }
  glass.add(box(0.14, 3.6, 0.02, 0xffffff, -1.85, 0.1, 1.21, { transparent: true, opacity: 0.55 }));
  const fire = flame(); fire.position.set(0, -3.3, 0.2);
  scene.add(tube(0.5, 0.62, 0.22, 0x3c4456, 0, -3.45, 0.2), tube(0.3, 0.3, 0.1, 0xc9a34a, 0, -3.32, 0.2));
  const N = 64, dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.19, 12, 8), new THREE.MeshLambertMaterial({ color: 0x2b8be0 }), N);
  scene.add(glass, fire, dots);
  const seeds = [...Array(N)].map((_, i) => [Math.random(), Math.random(), Math.random(), i]);
  const dummy = new THREE.Object3D();
  const TASKS = [["liquid", "बर्फाचे पाणी कर."], ["gas", "पाण्याची वाफ कर."], ["solid", "पुन्हा बर्फ कर."]];
  let heat = -10, at = 0, done = false;
  const state = () => (heat <= 0 ? "solid" : heat < 100 ? "liquid" : "gas");
  const NAMES = { solid: "स्थायू (बर्फ)", liquid: "द्रव (पाणी)", gas: "वायू (वाफ)" };
  function paint(time) {
    const s = state(), move = reduced.matches ? 0 : time;
    for (const [a, b, c, i] of seeds) {
      let x, y, z;
      if (s === "solid") {
        const shake = Math.sin(move * 14 + i) * 0.015;
        x = ((i % 4) - 1.5) * 0.4 + shake; y = -2.05 + Math.floor(i / 16) * 0.4; z = ((Math.floor(i / 4) % 4) - 1.5) * 0.4;
      } else if (s === "liquid") {
        x = ((i % 8) - 3.5) * 0.52 + Math.sin(move * (1 + a) + i) * 0.12; y = -2.05 + Math.floor(i / 32) * 0.45 + (Math.floor(i / 8) % 2) * 0.12 + Math.sin(move * 2 + c * 6) * 0.07;
        z = ((Math.floor(i / 8) % 4) - 1.5) * 0.52 + Math.cos(move * (1 + b) + i) * 0.1;
      } else {
        const bounce = (v) => Math.abs((((v % 2) + 2) % 2) - 1) * 2 - 1;
        x = bounce(a * 2 + move * (0.25 + b * 0.4)) * 2; y = bounce(b * 2 + move * (0.3 + c * 0.4)) * 2.1; z = bounce(c * 2 + move * (0.2 + a * 0.4));
      }
      dummy.position.set(x, y, z); dummy.updateMatrix(); dots.setMatrixAt(i, dummy.matrix);
    }
    dots.instanceMatrix.needsUpdate = true;
    dots.material.color.set(s === "solid" ? 0x8fd0f5 : s === "liquid" ? 0x2b8be0 : 0x8b7bd8);
    fire.visible = heat > 20;
    const size = 0.55 + Math.max(0, heat) / 260;
    fire.scale.set(size * (1 + Math.sin(move * 17) * 0.05), size * (1 + Math.sin(move * 11) * 0.09 + Math.sin(move * 23) * 0.04), size);
  }
  view.tick = (dt, time) => { paint(time); return !reduced.matches; };
  const set = (v) => { heat = Math.max(-20, Math.min(120, v)); paint(0); ctx.stage.invalidate(); ctx.refresh(); };
  function check() {
    if (state() !== TASKS[at][0]) return ctx.say(`आत्ता ${NAMES[state()]} आहे. उष्णता बदलून बघ.`);
    if (++at === TASKS.length) { at--; done = true; ctx.win("उष्णतेमुळे पदार्थाची अवस्था बदलते."); }
    else ctx.say("बरोबर!", true);
    ctx.refresh();
  }
  view.guide = () => (done ? { button: 0, say: "छान! हे काम पूर्ण झाले." } : { el: "#slider input", say: "उष्णता बदलली की कण कसे वागतात ते बघ.", run: () => set(heat + (TASKS[at][0] === "solid" ? -30 : 30)) });
  view.ui = () => ({
    en: `${{ liquid: "Turn the ice into water.", gas: "Turn the water into vapour.", solid: "Turn it into ice again." }[TASKS[at][0]]} Heat or cool it.`,
    task: TASKS[at][1] + " तापव किंवा थंड कर.",
    status: `तापमान: ${heat < 0 ? "−" : ""}${mr(Math.abs(heat))}°C · कण आता: ${NAMES[state()]}`,
    slider: { label: "तापमान", min: -20, max: 120, step: 10, value: heat, on: set },
    buttons: done ? [btn("पुन्हा खेळा ▶", () => { at = 0; done = false; set(-10); ctx.say(""); }, { next: true })] : [
      btn("❄ थंड कर", () => set(heat - 30)), btn("🔥 तापव", () => set(heat + 30)), btn("✓ तपास", check, { main: true })],
  });
  paint(0);
  return view;
}

function creature(kind) {
  const g = group();
  const eye = (x, y, z) => group(x, y, z, ball(0.075, 0xffffff, 0, 0, 0), ball(0.045, 0x1d150f, 0.015, 0, 0.055));
  if (kind === "tree") g.add(tree(0.9));
  if (kind === "dog") {
    const fur = 0xd99a54, dark = 0x8a5a2b;
    const trunk = ball(0.32, fur, -0.1, 0.55, 0); trunk.scale.set(1.55, 1, 1);
    g.add(trunk, ball(0.33, fur, 0.45, 0.95, 0.08), ball(0.17, 0xf3d9b0, 0.6, 0.85, 0.33), ball(0.075, 0x2b1d14, 0.66, 0.91, 0.48), eye(0.36, 1.05, 0.36), eye(0.64, 1.05, 0.33));
    for (const [x, turn] of [[0.17, 0.5], [0.73, -0.5]]) { const ear = ball(0.16, dark, x, 1.12, 0.05); ear.scale.set(0.6, 1.35, 0.5); ear.rotation.z = -turn; g.add(ear); }
    for (const [x, z] of [[-0.42, 0.18], [0.24, 0.18], [-0.42, -0.18], [0.24, -0.18]]) g.add(tube(0.085, 0.085, 0.4, fur, x, 0.2, z), ball(0.1, dark, x, 0.06, z + 0.03));
    const tail = tube(0.04, 0.09, 0.55, fur, -0.68, 0.82, 0); tail.rotation.z = 0.7; g.add(tail);
  }
  if (kind === "fish") {
    g.add(tube(0.62, 0.5, 0.1, 0x6cc3ee, 0, 0.05, 0));
    const body = ball(0.45, 0xf59430, 0.05, 0.65, 0); body.scale.set(1.3, 0.85, 0.55);
    const tail = mesh(new THREE.ConeGeometry(0.34, 0.45, 20), 0xee6a22, -0.7, 0.65, 0); tail.rotation.z = -Math.PI / 2; tail.scale.z = 0.25;
    const fin = mesh(new THREE.ConeGeometry(0.2, 0.3, 14), 0xee6a22, -0.02, 1.08, 0); fin.scale.z = 0.25; fin.rotation.z = 0.4;
    g.add(body, tail, fin, eye(0.38, 0.73, 0.22), ball(0.05, 0xc84a2a, 0.62, 0.58, 0.08));
  }
  if (kind === "bird") {
    const body = ball(0.34, 0xa9764f, -0.02, 0.55, 0); body.scale.set(1.2, 1, 1);
    const belly = ball(0.25, 0xf3e2c4, 0.08, 0.5, 0.15);
    const wing = ball(0.24, 0x7a5233, -0.17, 0.58, 0.28); wing.scale.set(1.3, 0.75, 0.4); wing.rotation.z = -0.35;
    const beak = mesh(new THREE.ConeGeometry(0.09, 0.22, 12), 0xf5a623, 0.6, 0.93, 0.1); beak.rotation.z = -Math.PI / 2;
    const tail = box(0.4, 0.09, 0.2, 0x7a5233, -0.52, 0.67, 0); tail.rotation.z = -0.5;
    g.add(body, belly, wing, tail, ball(0.25, 0xb98a62, 0.27, 0.94, 0.05), beak, eye(0.36, 1.01, 0.26), tube(0.03, 0.03, 0.3, 0xf5a623, -0.1, 0.15, 0), tube(0.03, 0.03, 0.3, 0xf5a623, 0.14, 0.15, 0));
  }
  if (kind === "stone") {
    for (const [r, x, y, z, color] of [[0.52, -0.05, 0.36, 0, 0x9aa0ab], [0.28, 0.52, 0.2, 0.2, 0x848a96], [0.16, -0.55, 0.11, 0.3, 0xaeb3bd]]) {
      const s = mesh(new THREE.DodecahedronGeometry(r, 0), color, x, y, z, { flatShading: true }); s.scale.y = 0.75; g.add(s);
    }
  }
  if (kind === "chair") {
    const wood = 0x3b6fd6;
    g.add(rbox(0.85, 0.14, 0.85, 0.05, wood, 0, 0.62, 0), rbox(0.85, 0.3, 0.12, 0.05, wood, 0, 1.33, -0.36), rbox(0.85, 0.16, 0.1, 0.04, wood, 0, 1.02, -0.36));
    for (const [x, z] of [[-0.34, 0.34], [0.34, 0.34], [-0.34, -0.34], [0.34, -0.34]]) g.add(tube(0.065, 0.055, z < 0 ? 1.45 : 0.6, wood, x, z < 0 ? 0.73 : 0.3, z));
  }
  if (kind === "ball") {
    g.add(mesh(new THREE.SphereGeometry(0.52, 28, 20), 0xffffff, 0, 0.52, 0, { map: canvasTexture(256, 64, (ctx) => {
      ["#e23b3b", "#ffffff", "#2f7de0", "#ffd23f"].forEach((c, i) => { ctx.fillStyle = c; ctx.fillRect(i * 64, 0, 33, 64); ctx.fillStyle = "#fff"; ctx.fillRect(i * 64 + 33, 0, 31, 64); });
    }) }));
    g.rotation.z = -0.25;
  }
  if (kind === "clock") {
    const face = tube(0.56, 0.56, 0.18, 0xffffff, 0, 0.72, 0); face.rotation.x = Math.PI / 2;
    g.add(face, mesh(new THREE.TorusGeometry(0.56, 0.09, 12, 36), 0xe0453c, 0, 0.72, 0.08), box(0.06, 0.34, 0.04, 0x1d2433, 0, 0.85, 0.13), box(0.28, 0.06, 0.04, 0x1d2433, 0.11, 0.72, 0.13), ball(0.05, 0x1d2433, 0, 0.72, 0.14));
    for (let i = 0; i < 12; i++) g.add(ball(0.025, 0x1d2433, Math.sin(i * 0.5236) * 0.42, 0.72 + Math.cos(i * 0.5236) * 0.42, 0.11));
    for (const x of [-0.3, 0.3]) { const foot = tube(0.05, 0.07, 0.26, 0x33415c, x, 0.11, 0); foot.rotation.z = x; g.add(foot, ball(0.16, 0xe0453c, x * 1.3, 1.34, 0)); }
  }
  return g;
}

export function living(ctx) {
  const scene = lit(0xeef7e8), view = { scene, dir: [0, 0.75, 1], labelPx: 20 };
  table(scene, 20, 18, -0.14, 0xc7e3a8);
  const THINGS = [["tree", "झाड", true], ["stone", "दगड", false], ["dog", "कुत्रा", true], ["chair", "खुर्ची", false], ["ball", "चेंडू", false], ["fish", "मासा", true], ["clock", "घड्याळ", false], ["bird", "चिमणी", true]];
  const picked = new Set();
  let done = false;
  const things = THINGS.map(([kind, name, alive], i) => {
    const g = group(0, 0, 0, tube(0.95, 1, 0.14, 0xffffff, 0, -0.06, 0), creature(kind), shadow(1.5, 1.1, 0, 0.015, 0.05, 0.3), shadow(2.5, 2.5, 0, -0.135, 0.1, 0.3));
    const text = label(name, 0.42); text.position.set(0, -0.1, 1.15); g.add(text);
    g.userData = { tap: () => toggle(i), name, alive };
    scene.add(g); return g;
  });
  view.layout = (aspect) => {
    const columns = aspect < 0.75 ? 2 : aspect < 1.3 ? 3 : 4, rows = Math.ceil(8 / columns);
    const deep = columns === 2 ? 2.8 : 3.5;
    view.fit = fitBox(columns * 1.08, -0.1, 0.9, -(rows / 2) * deep + 0.2, (rows / 2) * deep + 0.1);
    things.forEach((g, i) => {
      const inRow = Math.min(columns, 8 - Math.floor(i / columns) * columns);
      g.position.set(((i % columns) - (inRow - 1) / 2) * 2.15, 0, (Math.floor(i / columns) - (rows - 1) / 2) * deep);
    });
  };
  function toggle(i) {
    if (done) return;
    picked.has(i) ? picked.delete(i) : picked.add(i);
    things[i].children[0].material.color.set(picked.has(i) ? YELLOW : 0xffffff);
    ctx.stage.invalidate(); ctx.refresh();
  }
  function check() {
    const wrong = [...picked].find((i) => !THINGS[i][2]), missed = THINGS.filter((t, i) => t[2] && !picked.has(i)).length;
    if (wrong !== undefined) ctx.say(`${THINGS[wrong][1]} वाढते का? त्याला अन्न लागते का? पुन्हा विचार कर.`);
    else if (missed) ctx.say("आणखी सजीव शिल्लक आहेत. नीट बघ.");
    else { done = true; ctx.refresh(); ctx.win("सजीव वाढतात, त्यांना अन्न लागते आणि ते श्वास घेतात."); }
  }
  view.guide = () => (done ? { button: 0, say: "छान! हे काम पूर्ण झाले." } : { controls: true, say: "जे वाढते आणि अन्न घेते, त्याला तू स्पर्श कर." });
  view.ui = () => ({
    en: "Choose all the living things. Touch a thing.",
    task: "सगळे सजीव निवड. वस्तूला स्पर्श कर.",
    status: `निवडलेले: ${mr(picked.size)}`,
    buttons: done ? [btn("पुन्हा खेळा ▶", () => { done = false; [...picked].forEach(toggle); ctx.say(""); ctx.refresh(); }, { next: true })] : [
      ...THINGS.map(([, name], i) => btn(name, () => toggle(i), { pressed: picked.has(i) })),
      btn("✓ तपास", check, { main: true })],
  });
  view.targets = things;
  return view;
}

export const LESSONS = {
  m_place_value: placeValue, m_add_carry: addCarry, m_sub_borrow: subBorrow, m_mul_groups: mulGroups, m_division: division,
  m_fraction: fraction, d3_area: area, d3_plant: plant, d3_daynight: dayNight, d3_matter: matter, d3_living: living,
  ...MORE, // added after the others, so the first eleven keep their places on the home screen
};
