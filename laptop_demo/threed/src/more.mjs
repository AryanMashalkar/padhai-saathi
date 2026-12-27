// Three more touch activities: the next number, the bigger number, and letters that look alike.
// Like lessons3d.mjs, every touch action also has a button.
import { THREE, mr, mesh, box, ball, tube, group, lit, label, rbox, canvasTexture, reduced } from "./stage.mjs";
import { shadow, tree, cloud } from "./art.mjs";

const rand = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const shuffle = (list) => { for (let i = list.length - 1; i > 0; i--) { const j = rand(0, i); [list[i], list[j]] = [list[j], list[i]]; } return list; };
const btn = (t, on, more = {}) => ({ t, on, ...more });
function drop(object) { object.removeFromParent(); object.traverse((o) => { o.geometry?.dispose(); for (const m of [].concat(o.material || [])) { m.map?.dispose(); m.dispose(); } }); }

// a number or letter painted on a flat board
function face(text, w, h, ink = "#1d2433", paper = "#fffdf5") {
  const map = canvasTexture(256, Math.round((256 * h) / w), (ctx, canvas) => {
    ctx.fillStyle = paper; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = ink; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.font = `bold ${Math.min(canvas.height * 0.72, 190)}px "Noto Sans Devanagari", system-ui, sans-serif`;
    ctx.fillText(text, canvas.width / 2, canvas.height * 0.54);
  });
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map }));
}

// ---- a number train: which number goes on the empty coach? ----
export function numberTrain(ctx) {
  const scene = lit(0xcfeaff), view = { scene, dir: [0, 0.22, 1] };
  scene.add(box(40, 0.3, 20, 0x86c96a, 0, -0.55, -4));
  const track = () => {
    const g = group(0, 0, 0, box(40, 0.06, 0.1, 0x6b748a, 0, -0.36, 0.42), box(40, 0.06, 0.1, 0x6b748a, 0, -0.36, -0.42));
    for (let i = -30; i <= 30; i++) g.add(box(0.18, 0.05, 1.3, 0x9a6b3f, i * 0.55, -0.39, 0));
    scene.add(g);
    return g;
  };
  const front = track(), behind = track();
  for (const [x, z, s] of [[-6, -5, 1.3], [5.4, -5.4, 1.5], [1.6, -6.6, 1.1], [-2.4, -7, 1.2]]) { const t = tree(s); t.position.set(x, -0.45, z); scene.add(t); }
  scene.add(cloud(-3.4, 3, -3, 0.9), cloud(3.2, 3.5, -4, 1.1));
  let numbers, gap, coaches = [], done = false, answers, rows = 1, first = true;
  const COLORS = [0xe0453c, 0x3d8bd9, 0xf29b30, 0x8c5fd0, 0x2fae62];
  function coach(i) {
    const g = group(0, 0, 0, rbox(1.5, 1.25, 0.9, 0.16, COLORS[i % 5], 0, 0.55, 0), rbox(1.62, 0.16, 1, 0.07, 0x33415c, 0, 1.24, 0), shadow(2, 1.3, 0, -0.355, 0.1, 0.35, true));
    for (const x of [-0.45, 0.45]) { const wheel = tube(0.22, 0.22, 1.05, 0x2b3040, x, -0.14, 0); wheel.rotation.x = Math.PI / 2; g.add(wheel, ball(0.07, 0xd5dbe6, x, -0.14, 0.54)); }
    const board = face(i === gap && !done ? "?" : mr(numbers[i]), 1.22, 0.86, i === gap && !done ? "#b0302a" : "#1d2433", i === gap && !done ? "#ffe27a" : "#fffdf5");
    board.position.set(0, 0.55, 0.46);
    g.add(board);
    g.userData.tap = () => ctx.say(i === gap && !done ? "या डब्याचा नंबर तू शोध." : `हा डबा ${mr(numbers[i])} नंबरचा आहे.`, false);
    return g;
  }
  function engine() {
    const g = group(0, 0, 0, rbox(1.2, 0.6, 0.85, 0.16, 0x2b59c3, -0.1, 0.25, 0), rbox(0.6, 1.2, 0.9, 0.12, 0x24305e, 0.55, 0.55, 0), rbox(0.72, 0.14, 1, 0.06, 0xe0453c, 0.55, 1.2, 0),
      tube(0.18, 0.13, 0.5, 0x33415c, -0.42, 0.75, 0), tube(0.24, 0.2, 0.12, 0xf6c13d, -0.42, 1.03, 0), ball(0.14, 0xffe27a, -0.74, 0.3, 0.2, { emissive: 0x996600 }), shadow(2, 1.3, 0, -0.355, 0.1, 0.35, true));
    for (const x of [-0.42, 0.45]) { const wheel = tube(0.25, 0.25, 1.05, 0x2b3040, x, -0.12, 0); wheel.rotation.x = Math.PI / 2; g.add(wheel, ball(0.08, 0xf6c13d, x, -0.12, 0.54)); }
    for (const [y, r] of [[1.4, 0.16], [1.72, 0.22], [2.12, 0.27]]) g.add(ball(r, 0xffffff, -0.42 + (y - 1.3) * 0.5, y, 0, { emissive: 0x777777 }));
    return g;
  }
  function build() {
    coaches.forEach(drop);
    const loco = engine();
    coaches = [loco, ...numbers.map((_, i) => coach(i))];
    coaches.forEach((c) => scene.add(c));
    view.layout(rows === 2 ? 0.8 : 2);
    ctx.stage.invalidate();
  }
  // on a narrow screen the train is drawn in two rows, engine first
  view.layout = (aspect) => {
    rows = aspect < 1.5 ? 2 : 1;
    coaches.forEach((c, i) => {
      if (rows === 1) c.position.set((i - (coaches.length - 1) / 2) * 1.72, 0, 0);
      else c.position.set(((i % 3) - 1) * 1.72, 0, i < 3 ? -3.1 : 0.4);
    });
    behind.visible = rows === 2;
    behind.position.z = -3.1;
    front.position.z = rows === 2 ? 0.4 : 0;
    const half = rows === 1 ? (coaches.length * 1.72) / 2 + 0.05 : 2.6;
    view.dir = rows === 1 ? [0, 0.22, 1] : [0, 0.75, 1];
    view.fit = rows === 1 ? [[-half, -0.55, -0.5], [half, 2.2, 0.6]] : [[-half, -0.4, -3.6], [half, 1.9, 0.9]];
  };
  function round() {
    const start = first ? 37 : rand(1, 20) * 5 - rand(0, 3);
    gap = first ? 3 : rand(1, 4); first = false; done = false;
    numbers = [0, 1, 2, 3, 4].map((i) => Math.max(1, start) + i);
    const right = numbers[gap];
    answers = shuffle([right, right + 10, right - 2, right + 1].filter((v, i, all) => v > 0 && all.indexOf(v) === i)).map((v) => btn(mr(v), () => {
      if (v !== right) return ctx.say("आधीच्या डब्याचा नंबर बघ. त्यात एक मिळव.");
      done = true; build(); ctx.refresh(); ctx.win(`${mr(right - 1)} च्या नंतर ${mr(right)} येते.`);
    }, { choice: true }));
    build(); ctx.say(""); ctx.refresh();
  }
  view.guide = () => (done ? { button: 0, say: "छान! हे काम पूर्ण झाले." } : { object: coaches[gap + 1], say: "रिकाम्या डब्याच्या आधीचा नंबर वाच.", controls: true });
  view.ui = () => ({
    en: "Which number goes on the empty coach?",
    task: "रिकाम्या डब्यावर कोणती संख्या येईल?",
    status: done ? "छान!" : "डब्यांवरचे नंबर क्रमाने वाच.",
    buttons: done ? [btn("नवीन काम ▶", round, { next: true })] : answers,
  });
  round();
  return view;
}

// ---- two numbers built from tens rods and single blocks: which is bigger? ----
export function compare(ctx) {
  const scene = lit(0xfdf3df), view = { scene, dir: [0, 0.5, 1], fit: [[-3.35, -0.2, -0.8], [3.35, 3.9, 1.1]] };
  scene.add(rbox(16, 0.4, 7, 0.2, 0xf1dcb4, 0, -0.32, 0));
  let numbers, bigger, done, piles = [], first = true;
  function pile(n, side) {
    const color = side ? 0x2fae62 : 0x3d8bd9, x = side ? 1.7 : -1.7;
    const g = group(x, 0, 0, rbox(3.15, 0.14, 1.8, 0.07, side ? 0xd6f0dc : 0xd8e6fb, 0, -0.06, 0), shadow(3.6, 2.3, 0, -0.115, 0.1, 0.3, true));
    const cube = (cx, cy) => g.add(rbox(0.27, 0.27, 0.27, 0.05, color, cx, cy, 0), shadow(0.4, 0.4, cx, 0.015, 0.05, 0.15));
    const tens = Math.floor(n / 10), ones = n % 10;
    // the rods, then the single blocks three to a row, together in the middle of their mat
    const singles = Math.min(3, ones), left = -(tens * 0.34 + (ones ? 0.22 + singles * 0.32 : 0)) / 2 + 0.17;
    for (let t = 0; t < tens; t++) for (let k = 0; k < 10; k++) cube(left + t * 0.34, 0.16 + k * 0.285);
    for (let k = 0; k < ones; k++) cube(left + tens * 0.34 + 0.22 + (k % 3) * 0.32, 0.16 + Math.floor(k / 3) * 0.285);
    const name = label(mr(n), 0.62, "#ffffff", side ? "#1f7f47" : "#2b59c3", null); name.position.set(0, 3.5, 0); g.add(name);
    g.userData.tap = () => pick(side);
    scene.add(g);
    return g;
  }
  function pick(side) {
    if (done) return;
    if (side !== bigger) return ctx.say("आधी दशकांच्या उभ्या ओळी मोज. कोणाकडे जास्त आहेत?");
    done = true;
    const sign = label(bigger ? "<" : ">", 1.2, "#d0342c", "#fff3c4"); sign.position.set(0, 1.5, 0.9); scene.add(sign); piles.push(sign);
    ctx.stage.invalidate(); ctx.refresh();
    ctx.win(`${mr(numbers[bigger])} ही ${mr(numbers[1 - bigger])} पेक्षा मोठी आहे.`);
  }
  function round() {
    piles.forEach(drop);
    if (first) numbers = [38, 61];
    else {
      const t = rand(1, 4), a = t * 10 + rand(0, 9);
      let b = rand(0, 1) ? t * 10 + rand(0, 9) : rand(1, 4) * 10 + rand(0, 9);
      if (b === a) b = a % 10 === 9 ? a - 1 : a + 1;
      numbers = [a, b];
    }
    first = false; done = false; bigger = numbers[0] > numbers[1] ? 0 : 1;
    piles = numbers.map((n, side) => pile(n, side));
    ctx.say(""); ctx.refresh(); ctx.stage.invalidate();
  }
  view.guide = () => (done ? { button: 0, say: "छान! हे काम पूर्ण झाले." } : { controls: true, say: "दोन्हीकडच्या दहाच्या उभ्या ओळी मोज, मग निवड." });
  view.ui = () => ({
    en: "Which number is bigger? Touch its blocks.",
    task: "कोणती संख्या मोठी? तिला स्पर्श कर.",
    status: "एक उभी ओळ म्हणजे १ दशक. सुटा ठोकळा म्हणजे १ एकक.",
    buttons: done ? [btn("नवीन काम ▶", round, { next: true })] : numbers.map((n, side) => btn(mr(n), () => pick(side), { choice: true })),
  });
  view.targets = () => piles;
  round();
  return view;
}

// ---- balloons with letters that look alike ----
const SETS = [["ध", ["घ", "छ", "ध"]], ["भ", ["म", "भ", "झ"]], ["ब", ["व", "ब", "क"]], ["ष", ["प", "ष", "फ"]], ["ड", ["ड", "ढ", "इ"]], ["थ", ["थ", "य", "ध"]], ["घ", ["घ", "ध", "छ"]]];
export function letters(ctx) {
  const scene = lit(0xbfe3ff), view = { scene, dir: [0, 0.05, 1], fit: [[-3.6, -2.2, -0.5], [3.6, 2.2, 0.6]] };
  scene.add(box(30, 3, 1, 0x86c96a, 0, -3.5, -1));
  scene.add(cloud(-3, 1.9, -2.5, 0.9), cloud(2.9, 1.4, -3, 1.1), cloud(0, -0.2, -4, 0.7));
  let at = 0, done = false, balloons = [], want, options;
  const COLORS = [0xe0453c, 0x8c5fd0, 0xf29b30];
  function balloon(letter, i) {
    const skin = mesh(new THREE.SphereGeometry(0.95, 32, 24), COLORS[i], 0, 0.35, 0, { emissive: 0x220808 });
    skin.scale.set(1, 1.15, 0.8);
    const shine = ball(0.16, 0xffffff, -0.45, 0.95, 0.6, { transparent: true, opacity: 0.6, emissive: 0x888888 }); shine.scale.set(0.8, 1.4, 0.4);
    const card = new THREE.Mesh(new THREE.CircleGeometry(0.62, 40), face(letter, 1, 1).material);
    card.position.set(0, 0.3, 0.8);
    const knot = mesh(new THREE.ConeGeometry(0.14, 0.2, 10), COLORS[i], 0, -0.8, 0);
    const string = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, -0.85], [0.14, -1.25], [-0.1, -1.7], [0.04, -2.1]].map(([x, y]) => new THREE.Vector3(x, y, 0))), 24, 0.022, 6), 0x55607a);
    const g = group((i - 1) * 2.35, i === 1 ? 0.3 : -0.1, 0, skin, shine, card, knot, string);
    g.userData.tap = () => pick(i);
    scene.add(g);
    return g;
  }
  // a popped balloon leaves a little burst of its colour
  function burst(from, color) {
    const bits = group(from.x, from.y + 0.3, from.z);
    for (let k = 0; k < 14; k++) {
      const bit = box(0.16, 0.09, 0.03, k % 3 ? color : 0xffd23f, 0, 0, 0);
      bit.rotation.z = k;
      bits.add(bit);
      ctx.stage.tween(bit.position, { x: Math.cos(k * 0.449) * (1 + (k % 3) * 0.25), y: Math.sin(k * 0.449) * (1 + (k % 2) * 0.3), z: 0.6 }, 0.6);
    }
    scene.add(bits);
    balloons.push(bits);
  }
  function pick(i) {
    if (done || !balloons[i].visible) return;
    if (options[i] !== want) return ctx.say(`ते ‘${options[i]}’ आहे. नीट बघ आणि ‘${want}’ शोध.`);
    done = true; balloons[i].visible = false; burst(balloons[i].position, COLORS[i]); ctx.stage.invalidate(); ctx.refresh();
    ctx.win(`हे ‘${want}’ आहे.`);
  }
  function round() {
    balloons.forEach(drop);
    const [letter, set] = SETS[at++ % SETS.length];
    want = letter; options = shuffle([...set]); done = false;
    balloons = options.map(balloon);
    ctx.say(""); ctx.refresh(); ctx.stage.invalidate();
  }
  view.guide = () => (done ? { button: 0, say: "छान! हे काम पूर्ण झाले." } : { controls: true, say: "तीनही फुग्यांवरची अक्षरे नीट बघ, मग निवड." });
  view.ui = () => ({
    en: `Pop the balloon with the letter "${want}".`,
    task: `‘${want}’ अक्षराचा फुगा फोड.`,
    status: "सारखी दिसणारी अक्षरे नीट बघ.",
    buttons: done ? [btn("नवीन काम ▶", round, { next: true })] : options.map((l, i) => btn(l, () => pick(i), { choice: true })),
  });
  view.targets = () => balloons;
  round();
  return view;
}

export const MORE = { m_count_100: numberTrain, m_compare: compare, r_letters: letters };
