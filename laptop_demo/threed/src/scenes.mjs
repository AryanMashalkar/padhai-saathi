// The classroom a child starts in, made of simple shapes.
import { THREE, mesh, box, ball, tube, group, lit, label, rbox } from "./stage.mjs";
import { shadow, steelPlate, laddoo, stick, bundle, child, tree, leaf, flower, earthTexture } from "./art.mjs";

function icon(kind) {
  const g = group();
  const standing = (x, z = 0) => { const st = stick(); st.rotation.x = Math.PI / 2; st.scale.set(1, 1, 0.62); st.position.set(x, 0.48, z); return st; };
  const sticks = (n, x0) => { for (let i = 0; i < n; i++) g.add(standing(x0 + i * 0.15)); };
  const laddooAt = (x, y, z, s = 1) => { const l = laddoo(); l.position.set(x, y, z); l.scale.setScalar(s); g.add(l); };
  if (kind === "m_place_value") { sticks(5, -0.62); g.add(rbox(0.8, 0.16, 0.24, 0.07, 0xe0453c, -0.32, 0.45, 0)); sticks(3, 0.3); }
  else if (kind === "m_add_carry" || kind === "m_sub_borrow") {
    sticks(3, -0.6); sticks(3, 0.3);
    const c = kind === "m_add_carry" ? 0x2fae62 : 0xe0453c;
    g.add(rbox(0.5, 0.15, 0.15, 0.07, c, 0, 1.22, 0));
    if (kind === "m_add_carry") g.add(rbox(0.15, 0.5, 0.15, 0.07, c, 0, 1.22, 0));
  } else if (kind === "m_mul_groups") {
    for (const x of [-0.46, 0.46]) { const p = steelPlate(0.42); p.position.x = x; g.add(p); for (const d of [-0.16, 0.16]) laddooAt(x + d, 0.0, 0, 0.66); }
  } else if (kind === "m_division") {
    for (const x of [-0.42, 0.42]) { const c = child(x < 0 ? 2 : 1); c.scale.setScalar(0.46); c.position.set(x, 0, -0.2); g.add(c); }
    for (const x of [-0.42, 0.42]) laddooAt(x, 0, 0.45, 0.75);
  } else if (kind === "m_fraction") {
    for (let i = 0; i < 4; i++) {
      const p = mesh(new THREE.CylinderGeometry(0.72, 0.72, 0.18, 14, 1, false, (i * Math.PI) / 2, Math.PI / 2 - 0.1), i === 0 ? 0xf4d596 : 0xdcab66, 0, i === 0 ? 0.42 : 0.1, 0);
      if (i === 0) p.position.set(0.1, 0.4, 0.1);
      g.add(p);
    }
  } else if (kind === "d3_area") { for (let i = 0; i < 9; i++) g.add(rbox(0.36, 0.14, 0.36, 0.04, i % 2 ? 0x3163c9 : 0x8fb8f5, ((i % 3) - 1) * 0.4, 0.09, (Math.floor(i / 3) - 1) * 0.4)); }
  else if (kind === "d3_plant") {
    const l1 = leaf(0.7, 0.4), l2 = leaf(0.7, 0.4), bloom = flower();
    l1.position.set(0, 0.62, 0); l1.rotation.z = 0.35; l2.position.set(0, 0.8, 0); l2.rotation.z = Math.PI - 0.35;
    bloom.position.set(0, 1.28, 0.05); bloom.scale.setScalar(0.5);
    g.add(tube(0.34, 0.24, 0.42, 0xc96a32, 0, 0.2, 0), tube(0.37, 0.37, 0.09, 0xd97b3f, 0, 0.42, 0), tube(0.05, 0.06, 0.8, 0x57913c, 0, 0.82, 0), l1, l2, bloom);
  } else if (kind === "d3_daynight") {
    const globe = mesh(new THREE.SphereGeometry(0.55, 32, 20), 0xffffff, 0.22, 0.6, 0, { map: earthTexture() });
    g.add(globe, ball(0.25, 0xffd23f, -0.62, 1.15, 0, { emissive: 0xcc8800 }));
  } else if (kind === "d3_matter") {
    g.add(rbox(0.6, 0.6, 0.6, 0.12, 0xbfe6fb, -0.35, 0.32, 0.1, { transparent: true, opacity: 0.9 }));
    const water = ball(0.3, 0x2b8be0, 0.4, 0.32, 0.1); water.scale.y = 1.05;
    const tip = mesh(new THREE.ConeGeometry(0.24, 0.36, 20), 0x2b8be0, 0.4, 0.66, 0.1);
    g.add(water, tip);
    for (const [x, y, r] of [[-0.1, 1.02, 0.15], [0.16, 1.2, 0.12], [-0.3, 1.3, 0.09]]) g.add(ball(r, 0xffffff, x, y, 0, { emissive: 0x777788 }));
  } else if (kind === "m_count_100") {
    for (const [x, color] of [[-0.45, 0x2b59c3], [0.22, 0xe0453c]]) {
      g.add(rbox(0.6, 0.5, 0.45, 0.1, color, x, 0.42, 0), rbox(0.66, 0.08, 0.5, 0.03, 0x33415c, x, 0.7, 0));
      for (const d of [-0.18, 0.18]) g.add(ball(0.12, 0x2b3040, x + d, 0.13, 0.22));
    }
    g.add(tube(0.09, 0.07, 0.3, 0x33415c, -0.62, 0.84, 0), ball(0.13, 0xffffff, -0.55, 1.16, 0, { emissive: 0x777777 }), ball(0.17, 0xffffff, -0.34, 1.34, 0, { emissive: 0x777777 }));
  } else if (kind === "m_compare") {
    for (const [x, n, color] of [[-0.3, 3, 0x3d8bd9], [0.3, 6, 0x2fae62]]) for (let i = 0; i < n; i++) g.add(rbox(0.34, 0.2, 0.34, 0.05, color, x, 0.11 + i * 0.21, 0));
  } else if (kind === "r_letters") {
    for (const [x, y, color, text] of [[-0.35, 0.85, 0xe0453c, "अ"], [0.38, 1.05, 0x8c5fd0, "क"]]) {
      const skin = ball(0.38, color, x, y, 0); skin.scale.y = 1.15;
      const letter = label(text, 0.4, "#ffffff", null); letter.position.set(x, y, 0.45); letter.userData.label = 0;
      g.add(skin, letter, box(0.025, y - 0.35, 0.025, 0x55607a, x, (y - 0.35) / 2, 0));
    }
  } else if (kind === "d3_living") {
    const t = tree(0.72); t.position.x = -0.3;
    const stone = mesh(new THREE.DodecahedronGeometry(0.34), 0x9aa0ab, 0.48, 0.22, 0.2, { flatShading: true }); stone.scale.y = 0.75;
    g.add(t, stone);
  }
  return g;
}

// a long name goes on two lines, broken at the space nearest the middle
function twoLines(name) {
  const spaces = [...name.matchAll(/ /g)].map((m) => m.index);
  if (name.length < 10 || !spaces.length) return name;
  const at = spaces.reduce((a, b) => (Math.abs(b - name.length / 2) < Math.abs(a - name.length / 2) ? b : a));
  return `${name.slice(0, at)}\n${name.slice(at + 1)}`;
}

// lessons: [{id, name, color}]
export function world(ctx, lessons, open) {
  const scene = lit(0xfbe6bd), view = { scene, dir: [0, 0.85, 1], margin: 0.02, labelPx: 20, labelMax: 1.9 };
  const room = group(), stations = [];
  scene.add(room);
  const floor = box(60, 0.2, 40, 0xdca96f, 0, -0.75, 0);
  const rug = rbox(1, 0.08, 1, 0.04, 0xe9785a, 0, -0.64, 0), inner = rbox(1, 0.02, 1, 0.01, 0xf6c58f, 0, -0.59, 0);
  const wall = group(0, 0, -7, box(60, 14, 0.2, 0xfbe6bd, 0, 6, 0), box(60, 0.25, 0.1, 0xc58a4e, 0, -0.55, 0.14));
  const board = group(0, 1.55, 0.2, rbox(6.6, 2.3, 0.16, 0.1, 0x9a6433, 0, 0, 0), box(6.3, 2, 0.1, 0x2f6b4f, 0, 0, 0.06), rbox(2.4, 0.1, 0.24, 0.04, 0x9a6433, 0, -1.17, 0.12),
    box(0.36, 0.09, 0.09, 0xffffff, -0.5, -1.07, 0.18), box(0.3, 0.09, 0.09, 0xffd23f, 0.3, -1.07, 0.18));
  const title = label("पढाई साथी", 1, "#ffffff", null);
  title.position.set(0, 0, 0.3); board.add(title); wall.add(board);
  for (const x of [-5.6, 5.6]) { // windows
    const w = group(x, 1.5, 0.15, rbox(2, 2.1, 0.12, 0.08, 0x9a6433, 0, 0, 0), box(1.75, 1.85, 0.08, 0xaee0ff, 0, 0, 0.05, { emissive: 0x334455 }),
      box(0.08, 1.85, 0.05, 0x9a6433, 0, 0, 0.11), box(1.75, 0.08, 0.05, 0x9a6433, 0, 0, 0.11), ball(0.22, 0xffd23f, -0.45, 0.45, 0.06, { emissive: 0xaa7700 }),
      ball(0.5, 0x6fbf5a, 0.45, -0.72, 0.02), ball(0.4, 0x57a948, -0.4, -0.82, 0.02));
    w.children.slice(-2).forEach((bush) => bush.scale.set(1, 0.55, 0.12));
    wall.add(w);
  }
  for (let i = -16; i <= 16; i++) { // a string of paper flags
    const flag = mesh(new THREE.ConeGeometry(0.24, 0.48, 3), [0xe0453c, 0xffb52e, 0x2fae62, 0x3d8bd9, 0xe2588c][(i + 20) % 5], i * 0.52, 3.3 - Math.abs(Math.sin(i * 0.52)) * 0.22, 0.25);
    flag.rotation.x = Math.PI; flag.scale.z = 0.2;
    wall.add(flag);
  }
  room.add(floor, rug, inner, wall);
  lessons.forEach((lesson) => {
    const color = new THREE.Color(lesson.color), pale = color.clone().lerp(new THREE.Color(0xffffff), 0.72).getHex();
    const station = group(0, 0, 0, tube(1, 1.08, 0.42, lesson.color, 0, -0.34, 0), tube(0.9, 0.9, 0.06, pale, 0, -0.11, 0), shadow(2.9, 2.6, 0, -0.565, 0.22, 0.42));
    const prop = icon(lesson.id); prop.position.y = -0.08; prop.scale.setScalar(1.08);
    station.add(prop, shadow(1.6, 1.2, 0, -0.072, 0.1, 0.28));
    const name = label(twoLines(lesson.name), 0.4); name.position.set(0, -0.3, 1.25);
    station.add(name);
    station.userData.name = name;
    Object.assign(station.userData, { tap: () => open(lesson.id), lesson: lesson.id });
    room.add(station); stations.push(station);
  });
  view.layout = (aspect, width, height) => {
    // on a short, wide screen the wall is left out, so that the names have room between the rows
    const short = height < 420 && width >= 500;
    view.dir = short ? [0, 1, 0.75] : [0, 0.85, 1];
    const n = stations.length, gap = 2.65;
    // as many columns as make each station largest on this screen
    const arrange = (depth) => {
      let best = null;
      for (let columns = width > height * 0.95 ? 4 : 3; columns <= 7; columns++) {
        const rows = Math.ceil(n / columns), scale = Math.min(width / (columns * gap + 0.3), height / (rows * depth * 0.74 + (short ? 0.9 : 2.5)));
        if (!best || scale > best.scale) best = { columns, rows, scale, depth };
      }
      return best;
    };
    let chosen = arrange(3.4); // room for a name under each station
    if (chosen.scale * gap < 96) chosen = arrange(3.3); // too small for names: the buttons below give them
    const { columns, rows, scale } = chosen;
    // spare height goes between the rows, so that names stay clear of the station in front
    const spare = (height / scale - (short ? 0.9 : 2.5)) / (rows * 0.74);
    const depth = Math.max(chosen.depth, Math.min(chosen.depth + 1.1, spare));
    view.labelPx = width >= 700 && height >= 600 ? 26 : 20;
    stations.forEach((s, i) => {
      s.userData.name.visible = scale * gap >= 96;
      const inRow = Math.min(columns, n - Math.floor(i / columns) * columns); // a short last row sits in the middle
      s.position.set(((i % columns) - (inRow - 1) / 2) * gap, 0, (Math.floor(i / columns) - (rows - 1) / 2) * depth);
    });
    const half = (columns * gap) / 2, front = ((rows - 1) / 2) * depth + 1.7, back = -((rows - 1) / 2) * depth - 2;
    wall.position.z = back;
    rug.scale.set(columns * gap + 0.5, 1, rows * depth + 0.2); inner.scale.set(columns * gap + 0.1, 1, rows * depth - 0.2);
    view.fit = short ? [[-half, -0.6, back + 0.8], [half, 0.9, front]] : [[-half, -0.6, back + 0.4], [half, 2.1, front]];
  };
  view.stations = stations;
  return view;
}
