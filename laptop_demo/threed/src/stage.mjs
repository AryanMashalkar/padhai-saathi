// One WebGL renderer for every scene. It draws only when something changes, and never while hidden.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export { THREE };
export const reduced = matchMedia("(prefers-reduced-motion: reduce)");
export const mr = (n) => String(n).replace(/\d/g, (d) => "०१२३४५६७८९"[d]);

export function makeStage(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "low-power" });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.5));
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 200);
  const ray = new THREE.Raycaster(), pointer = new THREE.Vector2();
  const guestCamera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  let view = null, frame = 0, last = 0, tweens = [], press = null, lost = false, frames = 0, sized = [0, 0];
  // a second small picture beside the lesson (the teacher), and how wide its column is
  let guest = null, side = 0;

  const invalidate = () => { if (!frame && !document.hidden && !lost) frame = requestAnimationFrame(draw); };
  // at most 30 pictures a second: enough for these scenes, and kind to a small battery
  function draw(time) {
    frame = 0;
    if (!view || document.hidden || !canvas.clientWidth) return;
    if (last && time - last < 1000 / 30 - 4) return invalidate();
    // the panel can change the canvas's height and back again before anyone is told
    if (canvas.clientWidth !== sized[0] || canvas.clientHeight !== sized[1]) frameCamera();
    const dt = Math.min(0.07, last ? (time - last) / 1000 : 0.033);
    last = time;
    let more = false;
    for (const t of [...tweens]) {
      t.at = Math.min(1, t.at + dt / t.seconds);
      const k = 1 - (1 - t.at) ** 3;
      for (const key in t.to) t.target[key] = t.from[key] + (t.to[key] - t.from[key]) * k;
      if (t.at === 1) tweens.splice(tweens.indexOf(t), 1);
    }
    if (tweens.length) more = true;
    if (view.tick && view.tick(dt, time / 1000)) more = true;
    if (guest?.tick && guest.tick(dt, time / 1000)) more = true;
    sizeLabels();
    const w = sized[0], h = sized[1];
    renderer.setViewport(side, 0, w - side, h);
    renderer.setScissor(side, 0, w - side, h);
    renderer.setScissorTest(!!guest);
    renderer.autoClear = true;
    renderer.render(view.scene, camera);
    if (guest) {
      renderer.setViewport(0, 0, side, h);
      renderer.setScissor(0, 0, side, h);
      renderer.autoClear = false;
      renderer.clear();
      renderer.render(guest.scene, guestCamera);
    }
    frames++;
    if (more) invalidate(); else last = 0;
  }

  // Labels are drawn in scene units, which get tiny on a phone: keep each line at least LABEL_PX tall on screen.
  const LABEL_PX = 24, at = new THREE.Vector3();
  function sizeLabels() {
    const perUnit = canvas.clientHeight / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)));
    view.scene.traverse((o) => {
      const h = o.userData.label;
      if (!h) return;
      const k = Math.min(view.labelMax || 2.2, Math.max(1, (view.labelPx || LABEL_PX) / ((o.userData.line * perUnit) / o.getWorldPosition(at).distanceTo(camera.position))));
      o.scale.set(h * k * o.userData.ratio, h * k, 1);
    });
  }

  function tween(target, to, seconds = 0.35) {
    tweens = tweens.filter((t) => t.target !== target);
    if (reduced.matches) Object.assign(target, to);
    else tweens.push({ target, to, from: Object.fromEntries(Object.keys(to).map((k) => [k, target[k]])), seconds, at: 0 });
    invalidate();
  }

  // Places a camera so that the box view.fit = [[x, y, z], [x, y, z]] just fills the picture, seen from view.dir.
  function aim(cam, what, margin = 0.04) {
    const [low, high] = what.fit, back = new THREE.Vector3(...what.dir).normalize();
    const forward = back.clone().negate(), right = forward.clone().cross(cam.up).normalize(), up = right.clone().cross(forward);
    const ty = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) * (1 - margin), tx = ty * cam.aspect;
    const centre = new THREE.Vector3(...low).add(new THREE.Vector3(...high)).multiplyScalar(0.5);
    let right1 = -Infinity, left = -Infinity, top = -Infinity, bottom = -Infinity;
    const p = new THREE.Vector3();
    for (let i = 0; i < 8; i++) {
      p.set((i & 1 ? high : low)[0], (i & 2 ? high : low)[1], (i & 4 ? high : low)[2]).sub(centre);
      const x = p.dot(right), y = p.dot(up), z = p.dot(forward);
      right1 = Math.max(right1, x - tx * z); left = Math.max(left, -x - tx * z);
      top = Math.max(top, y - ty * z); bottom = Math.max(bottom, -y - ty * z);
    }
    const distance = Math.max((right1 + left) / (2 * tx), (top + bottom) / (2 * ty));
    const look = centre.addScaledVector(right, (right1 - left) / 2).addScaledVector(up, (top - bottom) / 2);
    cam.position.copy(look).addScaledVector(back, distance);
    cam.lookAt(look);
    cam.updateProjectionMatrix();
  }

  function frameCamera() {
    if (!view) return;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    sized = [w, h];
    renderer.setSize(w, h, false);
    side = guest ? Math.round(Math.min(w * 0.3, h * 0.58)) : 0;
    camera.aspect = (w - side) / h;
    view.layout?.(camera.aspect, w - side, h);
    aim(camera, view, view.margin);
    if (guest) {
      guestCamera.aspect = side / h;
      aim(guestCamera, guest, 0.02);
    }
    invalidate();
  }

  function setGuest(next) {
    if (guest && guest !== next) dispose(guest.scene);
    guest = next;
    frameCamera();
  }

  function dispose(scene) {
    scene.traverse((o) => {
      o.geometry?.dispose();
      for (const m of [].concat(o.material || [])) { m.map?.dispose(); m.dispose(); }
      o.dispose?.();
    });
    scene.clear();
  }

  // keep: the old view is only set aside (the teacher comes and goes over a lesson)
  function show(next, keep = false) {
    if (view && view !== next && !keep) dispose(view.scene);
    view = next; press = null; last = 0;
    // moves set up before the scene was shown jump straight to their end
    for (const t of tweens) Object.assign(t.target, t.to);
    tweens = [];
    frameCamera();
  }

  // the part of the canvas the lesson is drawn in (the teacher's column is beside it)
  const lessonBox = () => {
    const { left, top, width, height } = canvas.getBoundingClientRect();
    return { left: left + side, top, width: width - side, height };
  };
  function cast(e) {
    const box = lessonBox();
    pointer.set(((e.clientX - box.left) / box.width) * 2 - 1, -((e.clientY - box.top) / box.height) * 2 + 1);
    ray.setFromCamera(pointer, camera);
  }
  function hit(e) {
    cast(e);
    for (const found of ray.intersectObjects(view.scene.children, true)) {
      for (let o = found.object; o; o = o.parent) if (o.userData.tap || o.userData.drop) return { object: o, point: found.point };
    }
    return null;
  }
  canvas.addEventListener("pointerdown", (e) => {
    if (!view || view.locked || press) return; // one finger at a time: a second one must not strand a dragged object
    const found = hit(e);
    press = { id: e.pointerId, x: e.clientX, y: e.clientY, lastX: e.clientX, lastY: e.clientY, moved: false, object: found?.object || null };
    if (press.object?.userData.drop) {
      press.plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -found.point.y);
      press.offset = press.object.position.clone().sub(press.object.parent.worldToLocal(found.point.clone()));
      press.home = press.object.position.clone();
    }
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!press || e.pointerId !== press.id) return;
    if (Math.hypot(e.clientX - press.x, e.clientY - press.y) > 10) press.moved = true;
    const dx = e.clientX - press.lastX;
    press.lastX = e.clientX; press.lastY = e.clientY;
    if (!press.moved) return;
    if (press.plane) {
      cast(e);
      const point = ray.ray.intersectPlane(press.plane, new THREE.Vector3());
      if (point) press.object.position.copy(press.object.parent.worldToLocal(point)).add(press.offset);
    } else if (view.swipe) view.swipe(dx / lessonBox().width);
    else if (view.paint) { const found = hit(e); found?.object.userData.paint?.(); }
    invalidate();
  });
  canvas.addEventListener("pointerup", (e) => {
    const p = press;
    if (!p || e.pointerId !== p.id) return;
    press = null;
    if (!p.moved) p.object?.userData.tap?.();
    else if (p.plane) {
      cast(e);
      const point = ray.ray.intersectPlane(p.plane, new THREE.Vector3());
      if (!point || !p.object.userData.drop(point)) tween(p.object.position, { x: p.home.x, y: p.home.y, z: p.home.z });
    }
    invalidate();
  });
  const cancel = (e) => {
    if (!press || e.pointerId !== press.id) return;
    if (press.plane) press.object.position.copy(press.home);
    press = null; invalidate();
  };
  canvas.addEventListener("pointercancel", cancel);
  canvas.addEventListener("lostpointercapture", cancel); // after a normal pointerup there is no press left
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); lost = true; });
  canvas.addEventListener("webglcontextrestored", () => { lost = false; invalidate(); });
  addEventListener("visibilitychange", () => { last = 0; invalidate(); });
  new ResizeObserver(frameCamera).observe(canvas);

  // where an object is on screen, for tests
  const project = (object) => {
    const p = object.getWorldPosition(new THREE.Vector3()).project(camera), box = lessonBox();
    return { x: box.left + ((p.x + 1) / 2) * box.width, y: box.top + ((1 - p.y) / 2) * box.height };
  };
  return { show, tween, invalidate, frameCamera, setGuest, project, renderer, canvas, get view() { return view; }, get frames() { return frames; }, get moving() { return tweens.length > 0; } };
}

// ---- small building blocks ----
const material = (color, extra) => new THREE.MeshLambertMaterial({ color, ...extra });
export function mesh(geometry, color, x = 0, y = 0, z = 0, extra) {
  const m = new THREE.Mesh(geometry, material(color, extra));
  m.position.set(x, y, z);
  return m;
}
export const shiny = (color, extra) => new THREE.MeshPhongMaterial({ color, shininess: 70, specular: 0x777777, ...extra });
export const box = (w, h, d, color, x, y, z, extra) => mesh(new THREE.BoxGeometry(w, h, d), color, x, y, z, extra);
export const rbox = (w, h, d, r, color, x, y, z, extra) => mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, h / 2, w / 2, d / 2)), color, x, y, z, extra);
export const ball = (r, color, x, y, z, extra) => mesh(new THREE.SphereGeometry(r, 20, 14), color, x, y, z, extra);
export const tube = (top, bottom, h, color, x, y, z, extra) => mesh(new THREE.CylinderGeometry(top, bottom, h, 24), color, x, y, z, extra);
export function group(x = 0, y = 0, z = 0, ...children) {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  if (children.length) g.add(...children);
  return g;
}
export function canvasTexture(width, height, paint) {
  const canvas = document.createElement("canvas");
  canvas.width = width; canvas.height = height;
  paint(canvas.getContext("2d"), canvas);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}
// sky light from above, a warm sun from the front left and a soft cool light from the other side
export function lit(background, sun = 1.6, sky = 1.5, fill = 0.45) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(background);
  const key = new THREE.DirectionalLight(0xfff0d8, sun);
  key.position.set(-3, 8, 5);
  const back = new THREE.DirectionalLight(0xcfe0ff, fill);
  back.position.set(6, 2, 2);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xa08a70, sky), key, back);
  return scene;
}
// Marathi text drawn with the device's own font; "\n" starts a new line
export function label(text, height = 0.5, color = "#1d2433", background = "#ffffff", edge = "#c9b48f") {
  const lines = text.split("\n"), font = 'bold 56px "Noto Sans Devanagari", system-ui, sans-serif';
  const probe = document.createElement("canvas").getContext("2d");
  probe.font = font;
  const width = Math.ceil(Math.max(...lines.map((l) => probe.measureText(l).width))) + 44, tall = 96 + (lines.length - 1) * 68;
  const map = canvasTexture(width, tall, (ctx) => {
    ctx.font = font;
    if (background) {
      ctx.fillStyle = background; ctx.strokeStyle = edge; ctx.lineWidth = 5;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(3, 3, width - 6, tall - 6, 30); else ctx.rect(3, 3, width - 6, tall - 6);
      ctx.fill(); if (edge) ctx.stroke();
    }
    ctx.fillStyle = color; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    lines.forEach((l, i) => ctx.fillText(l, width / 2, 52 + i * 68));
  });
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map, depthTest: false, transparent: true }));
  const units = (height * tall) / 96;
  sprite.scale.set((units * width) / tall, units, 1);
  sprite.renderOrder = 10;
  sprite.userData = { label: units, line: height, ratio: width / tall };
  sprite.raycast = () => {};
  return sprite;
}
