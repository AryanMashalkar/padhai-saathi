// Celebration, sounds and the pointing hand. All drawn with the page itself, so the 3D picture stays still.
import { reduced } from "./stage.mjs";

let audio = null;
// short notes made on the device, no sound file
export function tones(notes, type = "triangle") {
  try {
    audio ||= new (window.AudioContext || window.webkitAudioContext)();
    audio.resume?.();
    for (const [frequency, start, length] of notes) {
      const gain = audio.createGain(), tone = audio.createOscillator(), t = audio.currentTime + start;
      tone.type = type;
      tone.frequency.setValueAtTime(frequency, t);
      gain.gain.setValueAtTime(0.0001, t);
      gain.gain.exponentialRampToValueAtTime(0.11, t + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, t + length);
      tone.connect(gain).connect(audio.destination);
      tone.start(t);
      tone.stop(t + length + 0.02);
    }
  } catch { /* silent device */ }
}
export const chime = () => tones([[523, 0, 0.25], [659, 0.11, 0.25], [784, 0.22, 0.25], [1047, 0.33, 0.5]]);
export const bell = () => tones([[440, 0, 0.2], [880, 0.14, 0.3]], "sine");

const layer = (id) => {
  let e = document.getElementById(id);
  if (!e) { e = document.createElement("div"); e.id = id; e.setAttribute("aria-hidden", "true"); document.body.append(e); }
  return e;
};

let over = 0;
export function celebrate() {
  const sky = layer("party");
  clearTimeout(over);
  const star = document.createElement("b");
  star.textContent = "⭐";
  const bits = reduced.matches ? [] : [...Array(44)].map((_, i) => {
    const bit = document.createElement("i");
    bit.style.cssText = `left:${(i * 37) % 100}%;background:${["#e0453c", "#ffb52e", "#2fae62", "#3d8bd9", "#e2588c", "#8c5fd0"][i % 6]};animation-delay:${(i % 9) * 0.05}s;--drift:${((i * 53) % 120) - 60}px;--turn:${(i % 2 ? 1 : -1) * (360 + i * 20)}deg`;
    return bit;
  });
  sky.replaceChildren(...bits, star);
  over = setTimeout(() => sky.replaceChildren(), 2100);
}

const HAND = `<svg viewBox="0 0 48 60" width="48" height="60"><path d="M18 3c3 0 5 2.2 5 5v18l2-.3c.4-3 6.6-3.2 7 .6 1.6-2 6.6-1.6 6.6 2.4 2-1.6 6.4-.8 6.4 3.6v10c0 10-7 16-16 16h-4c-6 0-9.500-3-13-8L4 39c-2.500-4 2.500-8 6-4.500l3 3V8c0-2.800 2-5 5-5z" fill="#ffd9ae" stroke="#3b2414" stroke-width="2.600" stroke-linejoin="round"/></svg>`;

// Shows a finger at the point from(), tapping; with to() it slides there; swipe: it slides sideways.
export function hand(from, { to = null, swipe = false } = {}) {
  const h = layer("hand");
  if (!h.firstChild) h.innerHTML = HAND;
  const a = from();
  if (!a) return noHand();
  const b = to?.();
  h.style.left = `${a.x - 18}px`;
  h.style.top = `${Math.min(a.y - 3, innerHeight - 62)}px`; // never cut off at the bottom edge
  h.style.setProperty("--dx", `${b ? b.x - a.x : 70}px`);
  h.style.setProperty("--dy", `${b ? b.y - a.y : 0}px`);
  h.className = b ? "drag" : swipe ? "swipe" : "tap";
}
export function noHand() {
  const h = document.getElementById("hand");
  if (h) h.className = "";
}
