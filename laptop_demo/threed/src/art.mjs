// Shared props: soft contact shadows, rimmed plates, laddoos, children, trees and other small models.
// Everything is built from code: no downloaded models or pictures.
import { THREE, mesh, box, ball, tube, group, rbox, canvasTexture, shiny } from "./stage.mjs";

const SKIN = [0xd9a06f, 0xc98e63, 0xb67c52];

// ---- soft shadows (a painted blur, far cheaper on a small phone than real shadow maps) ----
let blurs = {};
function blur(square) {
  return (blurs[square] ||= canvasTexture(96, 96, (ctx) => {
    if (square) {
      ctx.shadowColor = "#000"; ctx.shadowBlur = 14; ctx.shadowOffsetX = 200;
      ctx.fillStyle = "#000"; ctx.fillRect(-200 + 14, 14, 68, 68);
    } else {
      const g = ctx.createRadialGradient(48, 48, 6, 48, 48, 47);
      g.addColorStop(0, "rgba(0,0,0,1)"); g.addColorStop(0.55, "rgba(0,0,0,.65)"); g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g; ctx.fillRect(0, 0, 96, 96);
    }
  }));
}
export function shadow(w, d, x = 0, y = 0, z = 0, opacity = 0.32, square = false) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d),
    new THREE.MeshBasicMaterial({ map: blur(square), transparent: true, depthWrite: false, opacity, color: 0x2a1c0c }));
  m.rotation.x = -Math.PI / 2;
  m.position.set(x, y, z);
  m.renderOrder = -1;
  m.raycast = () => {};
  return m;
}

// ---- things on the table ----
const lathe = (points, segments = 40) => new THREE.LatheGeometry(points.map(([x, y]) => new THREE.Vector2(x, y)), segments);

// A steel plate with a raised rim. Its floor is at y = 0.07.
export function steelPlate(scale = 1) {
  const g = group();
  const dish = new THREE.Mesh(lathe([[0, 0], [0.82, 0], [0.98, 0.05], [1.12, 0.22], [1.1, 0.26], [1.04, 0.25], [0.92, 0.11], [0.8, 0.07], [0, 0.07]]),
    shiny(0xc9d2e0, { side: THREE.DoubleSide }));
  const ring = mesh(new THREE.TorusGeometry(1.085, 0.035, 8, 48), 0xf4f7fc, 0, 0.255, 0);
  ring.rotation.x = Math.PI / 2;
  g.add(dish, ring, shadow(2.7, 2.7, 0, -0.005, 0, 0.3));
  g.scale.setScalar(scale);
  return g;
}

// Where each of n laddoos rests in a plate, so that few sit in the middle and many stay inside the rim.
export function plateLayout(n) {
  const ring = (count, r, turn = 0) => [...Array(count)].map((_, i) => {
    const a = turn + (i * Math.PI * 2) / count;
    return [Math.sin(a) * r, Math.cos(a) * r];
  });
  const spots = n <= 1 ? [[0, 0]] : n === 2 ? ring(2, 0.3, Math.PI / 2) : n === 3 ? ring(3, 0.36) : n === 4 ? ring(4, 0.42, Math.PI / 4)
    : n <= 6 ? [[0, 0], ...ring(n - 1, 0.56)] : [[0, 0], ...ring(n - 1, 0.62)];
  return spots.map(([x, z]) => [x, 0.05, z]);
}

let grains = null;
export function laddoo() {
  grains ||= canvasTexture(128, 64, (ctx) => {
    ctx.fillStyle = "#f2a52c"; ctx.fillRect(0, 0, 128, 64);
    let seed = 5;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 420; i++) {
      ctx.fillStyle = ["#ffc14d", "#e08a16", "#ffd27a", "#d97f10"][i % 4];
      ctx.beginPath(); ctx.arc(random() * 128, random() * 64, 1.2 + random() * 1.8, 0, 7); ctx.fill();
    }
  });
  const sweet = mesh(new THREE.SphereGeometry(0.25, 20, 14), 0xffffff, 0, 0.27, 0, { map: grains, emissive: 0x2a1500 });
  const nut = mesh(new THREE.SphereGeometry(0.06, 8, 6), 0x7faa3c, 0.02, 0.515, 0);
  nut.scale.set(1.3, 0.5, 0.8);
  return group(0, 0, 0, sweet, nut); // the first child is the sweet itself
}

// A wooden counting stick and ten of them tied with a band. Loose sticks lie along z.
export function stick() {
  const s = tube(0.075, 0.075, 1.5, 0xe3ae62);
  s.rotation.x = Math.PI / 2;
  const tip = (z) => { const c = mesh(new THREE.SphereGeometry(0.075, 10, 8), 0xf6d9a4, 0, 0, z); c.scale.z = 0.45; return c; };
  return group(0, 0, 0, s, tip(0.75), tip(-0.75));
}
export function bundle() {
  const g = group();
  for (let i = 0; i < 10; i++) {
    const s = stick();
    s.position.set(i < 5 ? (i - 2) * 0.14 : (i - 7) * 0.14, i < 5 ? 0 : 0.13, 0);
    g.add(s);
  }
  g.add(rbox(0.8, 0.34, 0.24, 0.1, 0xe0453c, 0, 0.065, 0), ball(0.07, 0xf6c945, 0, 0.25, 0));
  return g;
}

// ---- people ----
// A child standing with feet at y = 0, about 2 units tall, facing the camera.
export function child(i = 0) {
  const skin = SKIN[i % 3], shirt = [0x3d8bd9, 0xe2588c, 0x3aa86b, 0x8c5fd0, 0xef8a2f, 0x2aa6a6][i % 6];
  const girl = i % 2 === 1, hairColor = 0x2b1d14;
  const g = group();
  for (const x of [-0.17, 0.17]) {
    g.add(tube(0.11, 0.1, 0.55, girl ? skin : 0x34466e, x, 0.34, 0));
    const shoe = ball(0.13, 0x4a2f22, x, 0.09, 0.05); shoe.scale.set(1, 0.7, 1.5); g.add(shoe);
  }
  g.add(tube(0.25, girl ? 0.52 : 0.34, 0.66, shirt, 0, 0.9, 0), tube(0.2, 0.25, 0.14, shirt, 0, 1.29, 0), tube(0.09, 0.09, 0.12, skin, 0, 1.4, 0));
  if (!girl) g.add(tube(0.345, 0.3, 0.2, 0x34466e, 0, 0.62, 0));
  g.add(box(0.14, 0.04, 0.05, 0xffffff, 0, 1.3, 0.24));
  for (const side of [-1, 1]) {
    const arm = group(side * 0.3, 1.22, 0, tube(0.1, 0.09, 0.3, shirt, 0, -0.13, 0), tube(0.075, 0.07, 0.36, skin, 0, -0.43, 0), ball(0.1, skin, 0, -0.64, 0));
    arm.rotation.z = side * 0.42;
    g.add(arm);
  }
  const head = group(0, 1.78, 0);
  head.add(ball(0.42, skin, 0, 0, 0));
  const cap = mesh(new THREE.SphereGeometry(0.45, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.52), hairColor, 0, 0.02, -0.03);
  cap.rotation.x = -0.45;
  head.add(cap);
  for (const x of [-0.14, 0.14]) head.add(ball(0.052, 0x1d150f, x, 0, 0.395), ball(0.017, 0xffffff, x + 0.018, 0.022, 0.44, { emissive: 0x999999 }), ball(0.062, 0xe08a72, x * 1.9, -0.12, 0.34));
  const smile = mesh(new THREE.TorusGeometry(0.11, 0.018, 6, 16, Math.PI * 0.7), 0x8c2f39, 0, -0.09, 0.405);
  smile.rotation.z = -Math.PI * 0.85;
  head.add(smile, ball(0.04, skin, 0, -0.07, 0.42));
  for (const side of [-1, 1]) {
    head.add(ball(0.08, skin, side * 0.42, -0.02, 0));
    if (girl) head.add(ball(0.17, hairColor, side * 0.45, -0.1, -0.12), ball(0.11, hairColor, side * 0.5, -0.33, -0.1), ball(0.075, 0xe0453c, side * 0.45, 0.06, -0.08));
  }
  g.add(head, shadow(1.3, 0.9, 0, 0.012, 0, 0.3));
  return g;
}

// ---- nature ----
export function tree(scale = 1) {
  const g = group();
  const trunk = tube(0.11, 0.2, 0.85, 0x9a6b3f, 0, 0.42, 0);
  const branch = (x, z) => { const b = tube(0.05, 0.08, 0.5, 0x9a6b3f, x * 0.6, 0.83, 0); b.rotation.z = z; return b; };
  g.add(trunk, branch(-0.3, 0.7), branch(0.3, -0.7));
  [[0, 1.35, 0, 0.48, 0x3f9f4a], [-0.38, 1.12, 0.05, 0.34, 0x4fb257], [0.4, 1.14, 0.02, 0.33, 0x358f42], [0.14, 1.62, 0.05, 0.3, 0x5cbf5f], [-0.2, 1.52, 0.18, 0.28, 0x4aad50], [0.06, 1.15, 0.32, 0.3, 0x46a74e]]
    .forEach(([x, y, z, r, color]) => g.add(mesh(new THREE.IcosahedronGeometry(r, 1), color, x, y, z, { flatShading: true })));
  for (const [x, y, z] of [[-0.3, 1.3, 0.38], [0.28, 1.45, 0.38], [0.45, 1.05, 0.3]]) g.add(ball(0.07, 0xf28c28, x, y, z));
  g.scale.setScalar(scale);
  return g;
}

// A leaf from its stalk at (0, 0) to its tip at (length, 0), with a midrib and side veins.
export function leaf(length, width, color = 0x45a94a) {
  const shape = new THREE.Shape();
  shape.moveTo(0, 0);
  shape.bezierCurveTo(length * 0.2, width * 0.75, length * 0.65, width * 0.65, length, 0);
  shape.bezierCurveTo(length * 0.65, -width * 0.65, length * 0.2, -width * 0.75, 0, 0);
  const blade = mesh(new THREE.ExtrudeGeometry(shape, { depth: 0.04, bevelEnabled: true, bevelSize: 0.025, bevelThickness: 0.02, bevelSegments: 1, curveSegments: 14 }), color);
  const g = group(0, 0, 0, blade, box(length * 0.86, 0.035, 0.02, 0xbfe39a, length * 0.45, 0, 0.075));
  for (const [at, side] of [[0.25, 1], [0.25, -1], [0.45, 1], [0.45, -1], [0.64, 1], [0.64, -1]]) {
    const vein = box(width * 0.42, 0.02, 0.015, 0xa9d884, length * at + width * 0.13, side * width * 0.13, 0.072);
    vein.rotation.z = side * 0.75;
    g.add(vein);
  }
  return g;
}

export function flower() {
  const g = group();
  const petalShape = new THREE.Shape();
  petalShape.moveTo(0, 0);
  petalShape.bezierCurveTo(0.36, 0.14, 0.42, 0.66, 0, 0.74);
  petalShape.bezierCurveTo(-0.42, 0.66, -0.36, 0.14, 0, 0);
  const petal = (color, scale, z, turn) => {
    const p = mesh(new THREE.ExtrudeGeometry(petalShape, { depth: 0.03, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2 }), color, 0, 0, z, { emissive: 0x330816 });
    p.scale.set(scale, scale, 1); p.rotation.z = turn;
    return p;
  };
  for (let i = 0; i < 7; i++) g.add(petal(0xe8508b, 1, -0.04, (i * Math.PI * 2) / 7));
  for (let i = 0; i < 7; i++) g.add(petal(0xff8cb8, 0.68, 0.04, ((i + 0.5) * Math.PI * 2) / 7));
  const middle = ball(0.22, 0xffc928, 0, 0, 0.1, { emissive: 0x553300 }); middle.scale.z = 0.6;
  g.add(middle);
  for (let i = 0; i < 8; i++) g.add(ball(0.04, 0xf59a15, Math.cos(i * 0.785) * 0.12, Math.sin(i * 0.785) * 0.12, 0.23));
  return g;
}

export function mango() {
  const g = group();
  const fruit = mesh(new THREE.SphereGeometry(0.46, 28, 20), 0xffb02e, 0, 0, 0, { emissive: 0x3a1a00 });
  fruit.scale.set(0.95, 1.12, 0.85); fruit.rotation.z = 0.18;
  const blush = ball(0.3, 0xf2673a, 0.14, 0.14, 0.14); blush.scale.set(0.95, 1.05, 0.9);
  const l = leaf(0.55, 0.26); l.position.set(0.02, 0.52, 0); l.rotation.z = 0.35;
  g.add(fruit, blush, tube(0.04, 0.05, 0.18, 0x7a5128, -0.06, 0.55, 0), l, ball(0.07, 0xfff3c4, -0.17, 0.13, 0.4, { emissive: 0x776622 }));
  return g;
}

// A flame: two teardrops, lit from inside.
export function flame() {
  const drop = (r, h, color) => {
    const points = [];
    for (let i = 0; i <= 14; i++) {
      const t = i / 14;
      points.push([Math.max(0.001, r * Math.sin(Math.PI * Math.min(1, t * 0.78 + 0.02)) ** 0.9 * (1 - t ** 3)), h * t]);
    }
    return new THREE.Mesh(lathe(points, 20), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.93 }));
  };
  const outer = drop(0.46, 1.05, 0xff7a18), inner = drop(0.27, 0.68, 0xffd23f), core = drop(0.12, 0.34, 0xfff6c8);
  inner.position.z = 0.1; core.position.z = 0.22;
  outer.material.depthWrite = false; inner.renderOrder = 1; core.renderOrder = 2;
  return group(0, 0, 0, outer, inner, core);
}

export function cloud(x, y, z, s = 1) {
  const g = group(x, y, z);
  for (const [a, b, r] of [[0, 0, 0.45], [0.45, -0.08, 0.33], [-0.45, -0.1, 0.3], [0.16, 0.2, 0.32]]) g.add(ball(r, 0xffffff, a, b, 0, { emissive: 0x666a70 }));
  g.scale.set(s, s * 0.8, s * 0.6);
  return g;
}

// A made-up world map for the globe: sea, a few soft-edged lands and white caps.
export function earthTexture() {
  return canvasTexture(512, 256, (ctx) => {
    const sea = ctx.createLinearGradient(0, 0, 0, 256);
    sea.addColorStop(0, "#5fb4e8"); sea.addColorStop(0.5, "#2b82d6"); sea.addColorStop(1, "#5fb4e8");
    ctx.fillStyle = sea; ctx.fillRect(0, 0, 512, 256);
    let seed = 21;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const lands = [[60, 80, 46], [95, 150, 30], [180, 110, 52], [215, 175, 26], [290, 70, 40], [330, 130, 48], [420, 100, 36], [455, 170, 34], [150, 55, 24], [385, 60, 22]];
    for (const [x, y, r] of lands) {
      for (const [color, grow] of [["#f0dc9a", 5], ["#57b95a", 0]]) {
        ctx.fillStyle = color;
        let s = seed;
        for (let i = 0; i < 14; i++) {
          ctx.beginPath(); ctx.arc(x + (random() - 0.5) * r * 1.7, y + (random() - 0.5) * r, r * (0.22 + random() * 0.28) + grow, 0, 7); ctx.fill();
        }
        if (grow) seed = s;
      }
      ctx.fillStyle = "#3f9e49";
      for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.arc(x + (random() - 0.5) * r, y + (random() - 0.5) * r * 0.6, 3 + random() * 6, 0, 7); ctx.fill(); }
    }
    ctx.fillStyle = "#f4fbff"; ctx.fillRect(0, 0, 512, 12); ctx.fillRect(0, 244, 512, 12);
  });
}
