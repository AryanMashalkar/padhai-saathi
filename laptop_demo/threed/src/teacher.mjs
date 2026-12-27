// The teacher: a small character built from simple shapes, with glasses, hands and feet.
// She stands in a classroom when there is no lesson, and in a column beside the lesson when there is one.
import { THREE, mesh, box, ball, tube, group, lit, rbox, shiny, reduced } from "./stage.mjs";
import { shadow } from "./art.mjs";

const SKIN = 0xd69c6e, SARI = 0x8b3fb0, DEEP = 0x6e2c90, GOLD = 0xf6c13d, HAIR = 0x261a14, FRAME = 0x1b2030, LIP = 0xa83a4a;
const skinGlow = { emissive: 0x261109 };
const skin = (geometry, x, y, z) => mesh(geometry, SKIN, x, y, z, skinGlow);
const orb = (r) => new THREE.SphereGeometry(r, 24, 16);
const vec = (x, y, z) => new THREE.Vector3(x, y, z);
const stroke = (points, r, color) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map((p) => vec(...p))), 24, r, 8), color);

// the loose end of the sari: a band that lies on the body from the hip up to the shoulder
function pallu() {
  const radius = (y) => (y < 0.05 ? 0.4 + (0.05 - y) * 0.27 : y < 0.45 ? 0.4 + Math.sin(((y - 0.05) / 0.4) * Math.PI) * 0.05 : 0.4 - (y - 0.45) * 0.55);
  const positions = [], edge = [], index = [], N = 24;
  for (let i = 0; i <= N; i++) {
    const t = i / N, angle = 0.95 - t * 1.75, y = -0.72 + t * 1.3, wide = 0.2 - t * 0.09;
    for (const [list, a, b] of [[positions, -wide, wide], [edge, wide - 0.01, wide + 0.05]]) {
      for (const offset of [a, b]) {
        const yy = y + offset, r = radius(yy) + 0.035;
        list.push(Math.sin(angle) * r, yy, Math.cos(angle) * r);
      }
    }
    if (i < N) index.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3);
  }
  return [[positions, DEEP], [edge, GOLD]].map(([list, color]) => {
    const geometry = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(list, 3));
    geometry.setIndex(index);
    geometry.computeVertexNormals();
    return mesh(geometry, color, 0, 0, 0, { side: THREE.DoubleSide });
  });
}

function makeArm(side) {
  const shoulder = group(side * 0.44, 0.4, 0.02, ball(0.15, SARI, 0, 0, 0), tube(0.14, 0.12, 0.42, SARI, 0, -0.2, 0), tube(0.125, 0.125, 0.06, GOLD, 0, -0.41, 0), skin(new THREE.CylinderGeometry(0.095, 0.09, 0.3, 16), 0, -0.56, 0));
  const hand = group(0, -0.6, 0);
  const palm = skin(orb(0.13), 0, -0.07, 0); palm.scale.set(0.9, 1.05, 0.55);
  hand.add(palm);
  // one finger points, the others are curled; a thumb on the body side
  const finger = (x, y, length, turn) => {
    const f = group(x, y, 0.005, skin(new THREE.CylinderGeometry(0.032, 0.036, length, 10), 0, -length / 2, 0), skin(orb(0.032), 0, -length, 0));
    f.rotation.z = turn;
    return f;
  };
  const index = finger(side * 0.055, -0.15, 0.2, side * 0.05);
  hand.add(index, finger(-side * 0.005, -0.17, 0.12, 0), finger(-side * 0.065, -0.16, 0.1, -side * 0.08), finger(side * 0.09, -0.06, 0.11, side * 0.85));
  const elbow = group(0, -0.68, 0, ball(0.092, SKIN, 0, 0, 0, skinGlow), skin(new THREE.CylinderGeometry(0.09, 0.07, 0.6, 16), 0, -0.3, 0),
    tube(0.092, 0.092, 0.045, GOLD, 0, -0.5, 0), tube(0.088, 0.088, 0.035, 0xe0453c, 0, -0.55, 0), hand);
  shoulder.add(elbow);
  return { shoulder, elbow, hand, side };
}

function makeHead() {
  const head = group(0, 1.32, 0);
  const face = skin(orb(0.62), 0, 0, 0); face.scale.set(1, 1.03, 0.94);
  head.add(face);
  const cap = mesh(new THREE.SphereGeometry(0.66, 32, 20, 0, Math.PI * 2, 0, Math.PI * 0.53), HAIR, 0, 0.035, -0.04);
  cap.rotation.x = -0.5;
  head.add(cap, ball(0.33, HAIR, 0, 0.2, -0.6));
  for (let i = 0; i < 11; i++) { // jasmine round the bun
    const a = (i / 11) * Math.PI * 2;
    head.add(ball(0.07, 0xfffaf0, Math.cos(a) * 0.33, 0.2 + Math.sin(a) * 0.33, -0.62, { emissive: 0x555555 }));
  }
  head.add(stroke([[0, 0.66, 0.02], [0, 0.6, 0.27], [0, 0.45, 0.48]], 0.012, 0xc8483c)); // parting
  for (const side of [-1, 1]) {
    const lock = ball(0.19, HAIR, side * 0.52, 0.17, 0.17); lock.scale.set(0.6, 1.5, 0.9); lock.rotation.z = side * 0.25;
    const ear = skin(orb(0.11), side * 0.615, -0.03, 0); ear.scale.set(0.6, 1, 0.8);
    head.add(lock, ear, ball(0.05, GOLD, side * 0.66, -0.13, 0.03, { emissive: 0x553300 }), ball(0.06, GOLD, side * 0.66, -0.23, 0.03, { emissive: 0x553300 }));
  }
  const brows = [];
  const eyes = [-1, 1].map((side) => {
    const white = ball(0.1, 0xffffff, 0, 0, 0, { emissive: 0x555555 }); white.scale.set(1, 0.95, 0.4);
    const iris = ball(0.058, 0x3a2416, 0, -0.005, 0.038); iris.scale.z = 0.5;
    const eye = group(side * 0.215, 0.04, 0.565, white, iris, ball(0.019, 0xffffff, 0.022, 0.025, 0.08, { emissive: 0xffffff }));
    eye.rotation.y = side * 0.26;
    const brow = group(side * 0.22, 0.28, 0, stroke([[-side * 0.11, -0.02, 0.575], [0, 0.02, 0.57], [side * 0.11, -0.015, 0.53]], 0.022, HAIR));
    brows.push(brow);
    head.add(eye, brow);
    // glasses: a frame round each eye and an arm back to the ear
    const rim = mesh(new THREE.TorusGeometry(0.172, 0.024, 10, 40), FRAME, side * 0.215, 0.035, 0.655);
    rim.scale.set(1.08, 0.94, 1); rim.rotation.y = side * 0.22;
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.168, 32), new THREE.MeshBasicMaterial({ color: 0xbfe4ff, transparent: true, opacity: 0.14, depthWrite: false }));
    lens.position.copy(rim.position); lens.scale.copy(rim.scale); lens.rotation.y = rim.rotation.y;
    head.add(rim, lens, stroke([[side * 0.385, 0.07, 0.625], [side * 0.56, 0.08, 0.4], [side * 0.645, 0.02, 0.03]], 0.02, FRAME),
      ball(0.015, 0xffffff, side * 0.215 - 0.09, 0.11, 0.69, { emissive: 0xffffff }));
    const blush = ball(0.09, 0xe58070, side * 0.34, -0.2, 0.47, { transparent: true, opacity: 0.55, depthWrite: false }); blush.scale.set(1.2, 0.8, 0.4);
    head.add(blush);
    return eye;
  });
  head.add(stroke([[-0.06, 0.055, 0.69], [0, 0.085, 0.7], [0.06, 0.055, 0.69]], 0.018, FRAME));
  const nose = skin(orb(0.062), 0, -0.1, 0.585); nose.scale.set(0.95, 1.1, 0.9);
  const smile = stroke([[-0.17, -0.245, 0.525], [-0.08, -0.3, 0.55], [0, -0.315, 0.56], [0.08, -0.3, 0.55], [0.17, -0.245, 0.525]], 0.025, LIP);
  const mouth = group(0, -0.29, 0.535);
  const inside = ball(0.11, 0x5c1822, 0, 0, 0); inside.scale.set(1.15, 1, 0.42);
  const tongue = ball(0.065, 0xe06a75, 0, -0.045, 0.028); tongue.scale.set(1.25, 0.55, 0.4);
  const lips = mesh(new THREE.TorusGeometry(0.11, 0.018, 8, 28), LIP, 0, 0, 0.03); lips.scale.x = 1.15;
  const teeth = rbox(0.13, 0.035, 0.02, 0.008, 0xffffff, 0, 0.062, 0.042, { emissive: 0x555555 });
  mouth.add(inside, tongue, lips, teeth);
  mouth.visible = false;
  head.add(nose, smile, mouth, ball(0.042, 0xd63b3b, 0, 0.24, 0.585));
  return { head, eyes, brows, smile, mouth };
}

// ---- how she speaks ----
const SYLLABLES_PER_SECOND = 5.5;
// [how wide, how open] the mouth is for a sound
const AA = [1, 1], A = [0.95, 0.62], EE = [1.3, 0.38], OO = [0.6, 0.8], SHUT = [0.95, 0.06], GAP = [1, 0.1];
export function visemes(text) {
  const out = [];
  const chars = [...text];
  chars.forEach((c, i) => {
    if ("ाआॅऑ".includes(c)) out.push(AA);
    else if ("िीेैइईएऐृ".includes(c)) out.push(EE);
    else if ("ुूोौउऊओऔ".includes(c)) out.push(OO);
    else if (c === "अ") out.push(A);
    else if (c >= "क" && c <= "ह") {
      if ("पफबभम".includes(c)) out.push(SHUT);
      if (!/[\u093e-\u094d]/.test(chars[i + 1] || "")) out.push(A); // the vowel every consonant carries
    } else if (/[\s.,?!]/.test(c)) out.push(GAP);
  });
  return out;
}

// what her face and hands do for a sentence
export function act(text, safety, turn = 0) {
  if (safety) return ["care", "heart"];
  if (/नमस्कार/.test(text)) return ["glad", "namaste"];
  if (/शाब्बास|अगदी बरोबर|छान/.test(text)) return ["glad", "clap"];
  if (/उत्तर माझ्याकडे नाही/.test(text)) return ["think", "chin"];
  if (/\?/.test(text)) return ["ask", "open"];
  if (/(^|\s)(मी|माझे|माझ्याकडे)(\s|$)/.test(text)) return ["warm", "heart"];
  if (/[०-९]|(^|\s)(एक|दोन|पहिल|आधी)/.test(text)) return ["warm", "one"];
  if (/(^|\s)(आपण|सर्व|एकत्र)/.test(text)) return ["glad", "open"];
  return ["warm", ["explain", "open", "explain", "one"][turn % 4]];
}

const MOODS = {
  warm: { brow: 0, tilt: 0, smile: 1, eye: 1 },
  glad: { brow: 0.04, tilt: 0, smile: 1.6, eye: 0.9 },
  ask: { brow: 0.045, tilt: 0, smile: 1, eye: 1.08, one: true },
  think: { brow: 0.02, tilt: 0.12, smile: 0.55, eye: 0.9, one: true },
  care: { brow: 0.015, tilt: 0.24, smile: 0.55, eye: 0.92 },
};
// shoulder forward, shoulder out, elbow forward, elbow out, hand forward, hand out
const POSES = {
  rest: [0, 0.3, -0.12, 0, 0, 0],
  explain: [-0.25, 0.3, -1.25, 0.55, -0.4, 0.3],
  open: [-0.3, 0.42, -0.9, 0.6, -0.3, 0.3],
  one: [-0.3, 0.35, -0.35, 2.35, 0, 0.2],
  namaste: [-0.35, 0.12, -1.15, -1.3, -0.2, -1.5],
  heart: [-0.85, 0.28, -1.35, -1.15, 0, -0.3],
  chin: [-1.1, 0.25, -1.85, -1.25, 0, -0.3],
  clap: [-0.5, 0.2, -1.2, -0.95, -0.2, -0.6],
  point: [0, 1.25, 0, 0.45, 0, 0.05],
  wave: [0, 1.75, 0, 1.15, 0, 0.2],
};
const ONE_ARM = new Set(["one", "heart", "chin"]);
const rest = () => [...POSES.rest];

// corner: true when she stands in a narrow column beside a lesson
export function teacherScene(corner = false) {
  const scene = lit(corner ? 0xece5fb : 0xfdebc8, 1.5, 1.6, 0.5);
  const view = corner ? { scene, dir: [0, 0.06, 1], fit: [[-1.65, -2.12, -0.3], [1.65, 2.08, 0.3]] }
    : { scene, dir: [0, 0.1, 1], fit: [[-2.1, -2.25, -0.3], [2.1, 2.15, 0.3]] };
  if (corner) {
    scene.add(tube(1.15, 1.2, 0.16, 0xb9a7ea, 0, -2.06, -0.1), shadow(2.2, 1.3, 0, -1.975, 0.1, 0.35));
  } else {
    scene.add(box(40, 0.3, 8, 0xc99763, 0, -2.13, -0.5), box(40, 14, 0.2, 0xfbe2b4, 0, 3, -2.4), box(40, 0.16, 0.06, 0xb5793f, 0, -1.3, -2.28));
    scene.add(rbox(6, 2.9, 0.16, 0.1, 0x9a6433, 0, 0.9, -2.2), box(5.7, 2.6, 0.1, 0x2f6b4f, 0, 0.9, -2.1));
    // chalk drawings: a sum and a star
    const chalk = 0xdfeee4;
    for (const [x, y, w, h] of [[-2.1, 1.55, 0.42, 0.07], [-2.1, 1.55, 0.07, 0.42], [1.9, 1.62, 0.5, 0.07], [1.9, 1.42, 0.5, 0.07]]) scene.add(box(w, h, 0.02, chalk, x, y, -2.04));
    for (let i = 0; i < 5; i++) { const ray = box(0.06, 0.42, 0.02, 0xffe27a, 2.1 + Math.sin(i * 1.2566) * 0.17, 0.3 + Math.cos(i * 1.2566) * 0.17, -2.04); ray.rotation.z = -i * 1.2566; scene.add(ray); }
    scene.add(shadow(2.6, 1.6, 0, -1.975, 0.1, 0.4));
  }
  const body = group();
  scene.add(body);
  const sari = new THREE.LatheGeometry([[0.001, -1.78], [0.76, -1.78], [0.74, -1.62], [0.62, -1.1], [0.5, -0.6], [0.4, -0.05], [0.39, 0.0]].map(([x, y]) => new THREE.Vector2(x, y)), 40);
  body.add(mesh(sari, SARI), mesh(new THREE.TorusGeometry(0.75, 0.05, 10, 48), GOLD, 0, -1.72, 0), mesh(new THREE.TorusGeometry(0.715, 0.022, 8, 48), GOLD, 0, -1.57, 0));
  body.children[1].rotation.x = body.children[2].rotation.x = Math.PI / 2;
  for (const [x, turn] of [[-0.16, 0.3], [0.02, 0.05], [0.16, -0.2]]) { // pleats
    const fold = stroke([[x * 0.4, -0.2, 0.41], [x, -0.9, 0.57], [x * 1.9, -1.7, 0.75]], 0.018, DEEP);
    fold.rotation.y = turn * 0.1;
    body.add(fold);
  }
  body.add(tube(0.34, 0.39, 0.34, DEEP, 0, 0.16, 0), tube(0.42, 0.34, 0.24, SARI, 0, 0.42, 0), ball(0.42, SARI, 0, 0.5, 0), ...pallu(), skin(new THREE.CylinderGeometry(0.14, 0.16, 0.3, 18), 0, 0.86, 0));
  body.children.at(-4).scale.y = 0.45;
  const collar = mesh(new THREE.TorusGeometry(0.19, 0.022, 8, 32), GOLD, 0, 0.77, 0.02); collar.rotation.x = Math.PI / 2 - 0.35;
  body.add(collar);
  for (const x of [-0.25, 0.25]) { // feet in sandals
    const foot = skin(orb(0.15), x, -1.86, 0.55); foot.scale.set(0.95, 0.6, 1.55);
    const sole = rbox(0.33, 0.09, 0.52, 0.04, 0x8a4b2b, x, -1.94, 0.55);
    const strap = mesh(new THREE.TorusGeometry(0.11, 0.025, 8, 20, Math.PI), 0x8a4b2b, x, -1.87, 0.62);
    body.add(foot, sole, strap);
  }
  const { head, eyes, brows, smile, mouth } = makeHead();
  const arms = [makeArm(-1), makeArm(1)];
  body.add(head, ...arms.map((a) => a.shoulder));

  let talking = false, pointing = false, born = null, wave = 0, mood = "warm", move = "rest", shapes = [], spot = 0, turn = 0, snap = true;
  const now = { open: 0, wide: 1, brow: 0, tilt: 0, smile: 1, lean: 0, arms: [rest(), rest()] };
  const pose = (t, dt = 0) => {
    const still = reduced.matches;
    const k = snap || still || !dt ? 1 : 1 - Math.exp(-dt * 9); // ease towards the new pose
    snap = false;
    const ease = (from, to, rate = k) => from + (to - from) * rate;
    // the mouth takes the shape of the syllable being said
    spot += talking ? dt * SYLLABLES_PER_SECOND : 0;
    const shape = !talking ? [1, 0] : still ? [1, 0.55] : shapes.length ? shapes[Math.floor(spot) % shapes.length] : [1, 0.5];
    const quick = dt && !still ? 1 - Math.exp(-dt * 22) : 1;
    now.wide = ease(now.wide, shape[0], quick);
    now.open = ease(now.open, shape[1], quick);
    mouth.visible = talking; smile.visible = !talking;
    mouth.scale.set(now.wide, Math.max(0.12, now.open), 1);
    const face = MOODS[mood];
    now.brow = ease(now.brow, face.brow); now.tilt = ease(now.tilt, face.tilt); now.smile = ease(now.smile, face.smile);
    brows.forEach((b, i) => { const side = i ? 1 : -1; b.position.y = 0.28 + now.brow + (face.one && i ? 0.05 : 0); b.rotation.z = -side * now.tilt; });
    smile.scale.set(1 + (now.smile - 1) * 0.35, Math.max(0.35, now.smile), 1);
    smile.position.y = 0.3 * (Math.max(0.35, now.smile) - 1); // keep the smile where the lips are
    now.lean = ease(now.lean, mood === "care" ? 0.09 : mood === "think" ? -0.1 : 0);
    head.rotation.z = now.lean + (still ? 0 : Math.sin(t * 1.3) * 0.035 - (pointing ? 0.05 : 0));
    head.rotation.y = pointing ? 0.2 : still || !talking ? 0 : Math.sin(t * 2.1) * 0.12;
    head.rotation.x = still || !talking ? 0 : Math.max(0, Math.sin(t * 4.7)) * 0.05; // small nods
    const blink = !still && t % 3.4 < 0.13 ? 0.12 : 1;
    eyes.forEach((e) => (e.scale.y = blink * face.eye));
    const greeting = wave > 0 && !still && !pointing && move === "rest";
    arms.forEach(({ shoulder, elbow, hand, side }, i) => {
      let name = move;
      if (ONE_ARM.has(move) && i === 0) name = "rest";
      if (pointing) name = i === 1 ? "point" : "rest";
      else if (greeting && i === 1) name = "wave";
      const goal = POSES[name], cur = now.arms[i];
      goal.forEach((v, n) => (cur[n] = ease(cur[n], v)));
      const beat = still || pointing || move === "rest" ? 0 : Math.sin(t * 3.4 + i * 1.9);
      const extra = name === "wave" ? Math.sin(t * 10) * 0.35 : name === "clap" ? Math.sin(t * 14) * 0.16 : name === "point" && !still ? Math.sin(t * 4) * 0.06 : beat * 0.12;
      shoulder.rotation.set(cur[0], 0, side * (cur[1] + (name === "point" ? extra : 0)));
      elbow.rotation.set(cur[2] + (name === "clap" || name === "wave" || name === "point" ? 0 : extra), 0, side * (cur[3] + (name === "clap" || name === "wave" ? extra : 0)));
      hand.rotation.set(cur[4], 0, side * cur[5]);
    });
  };
  view.tick = (dt, t) => {
    born ??= t;
    const age = reduced.matches ? 9 : t - born, up = Math.min(1, age / 0.7), k = 1 - (1 - up) ** 3;
    body.scale.setScalar(0.6 + 0.4 * k); body.position.y = (1 - k) * -1.2;
    wave = Math.max(0, 2.4 - age);
    pose(t, dt);
    return !reduced.matches; // she breathes and blinks while she is on screen
  };
  view.talk = (on) => { talking = on; if (!on) { move = "rest"; mood = mood === "care" ? "care" : "warm"; } snap = reduced.matches; pose(0); };
  // a new sentence: her face, hands and mouth follow what it says
  view.line = (text, safety = false) => {
    shapes = visemes(text); spot = 0;
    [mood, move] = act(text, safety, turn++);
    pose(0);
  };
  view.seek = (charIndex, text) => { spot = visemes(text.slice(0, charIndex)).length; };
  view.point = (on) => { pointing = on; wave = 0; pose(0); };
  Object.defineProperty(view, "state", { get: () => ({ mood, move, open: now.open, wide: now.wide }) });
  view.arrive = () => { born = null; };
  view.tick(0, 0);
  born = null;
  return view;
}
