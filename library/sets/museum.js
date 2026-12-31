/* Il museo dipinto e Otto, presi dall'immagine approvata (brand/otto-reference.png) e animati come una marionetta.
   Pavimento a y -3.2. Otto sta in fondo (z -4), l'oggetto davanti (z 0). */
import { THREE, plate, cutout, pins, glow, beam, motes, shadow, rnd, smooth, lerp, clamp, E, hit } from "../assets/js/otto-set.js";
export const FLOOR = -3.2;
export const LIGHT = { key: [-0.45, 0.8, 0.55], keyCol: "#fff3dc", shade: "#a08a8c", rim: "#ffe9bd", rimAmt: 0.55, amb: 1 };
export const images = { museum: "plates/museum.webp", otto: "plates/otto.webp" };
const KEY = [687, 884], EYE = [714, 398], RING = [934, 366], PIPE = [503, 545];

export function makeMuseum(T) {
  const g = new THREE.Group(), W = 20.8, H = (W * T.museum.image.height) / T.museum.image.width;
  const bg = plate(T.museum, W, { z: -14, y: FLOOR + (0.6546 - 0.5) * H }); g.add(bg);
  const beams = [beam(-3.6, 0.5, -7.5, 2.2, 12.4, -3, "#ffdca0"), beam(1.2, 0.7, -0.6, 2.8, 12, -4, "#ffe6b8"), beam(3.8, 0.4, 5.6, 1.8, 12, -3, "#ffdca0")]; beams.forEach((b) => { b.position.z = -9; g.add(b); });
  const dust = motes(46, "#fff0c8", (i, t) => { const s = rnd(i), v = 0.12 + 0.2 * rnd(i + 50); return [lerp(-7, 7, rnd(i + 9)) + 0.5 * Math.sin(t * 0.3 + i), ((rnd(i + 3) * 18 + t * v) % 18) - 7, -6 + 8 * rnd(i + 7), 0.05 + 0.11 * s, 0.22 + 0.4 * Math.abs(Math.sin(t * 0.7 + i))]; }, { order: 24 }); g.add(dust);

  const O = new THREE.Group(); O.position.set(-0.15, FLOOR, -4); g.add(O);
  const ow = 9.3, otto = cutout(T.otto, { width: ow, order: 4 }), mirror = cutout(T.otto, { width: ow, order: 2, cols: 24, rows: 32 }); mirror.u.uFade.value.set(0.42, 0.0); mirror.u.uTint.value.set("#e7c3b0");
  const s = otto.px, at = ([x, y]) => [(x - T.otto.image.width / 2) * s, (T.otto.image.height - y) * s];
  const blob = shadow(12, 2.0, 0.55, "#4a2a22"); blob.position.y = 0.15;
  const kGlow = glow("#ffb648", 3), kCore = glow("#fff6dc", 1), flareH = glow("#ffe6a6", 3, { sy: 0.05 }), flareV = glow("#ffe6a6", 3, { sy: 0.05 }); flareV.rotation.z = Math.PI / 2;
  const eGlow = glow("#ffc93c", 1), rGlow = glow("#ffffff", 1);
  const steam = motes(12, "#fff7ea", (i, t) => { const q = (t * 0.16 + i / 12) % 1, [x, y] = at(PIPE), breath = 0.55 + 0.45 * Math.sin(t * 1.1); return [x - 0.15 - q * 1.5 - 0.25 * Math.sin(q * 5 + i), y - 0.05 + q * q * 2.1, 0.1, 0.35 + q * 1.3, (steam.a ?? 1) * 0.3 * Math.sin(q * Math.PI) * breath]; }, { add: false, order: 6 });
  [blob, mirror, otto, kGlow, kCore, flareH, flareV, eGlow, rGlow, steam].forEach((m) => O.add(m));

  /** st: { otto 0..1 presenza, key 0..1 luce della chiave, gaze -1..1, narrow 0..1 occhio che si stringe, enter 0..1 risucchio, lock [x,y] mondo, arm 0..1, blur, x, y, scale } */
  g.draw = (t, st = {}) => {
    const { otto: pres = 1, key = 0.35, gaze = 0, narrow = 0, enter = 0, lock = [0, -1], arm = 0, blur = 1.2, tint = 1, dusk = 0 } = st;
    bg.u.blur.value = blur; bg.u.tint.value.setRGB(lerp(1, 0.45, dusk) * tint, lerp(1, 0.55, dusk) * tint, lerp(1, 0.78, dusk) * tint); bg.u.sat.value = lerp(1.12, 1.5, dusk); beams.forEach((b, i) => b.set((1 + 0.9 * dusk) * (0.13 + 0.05 * Math.sin(t * 0.4 + i * 2)) * tint)); dust.draw(t);
    O.visible = pres > 0.003; if (!O.visible) return;
    O.position.x = st.x ?? -0.15; O.position.y = st.y ?? FLOOR; const sc = st.scale ?? 1; O.scale.setScalar(sc);
    const br = Math.sin(t * 1.25), slow = Math.sin(t * 0.62), a1 = 0.05 * Math.sin(t * 0.8) + 0.16 * arm, a2 = 0.13 * Math.sin(t * 0.8 - 0.9) + 0.35 * arm, a3 = 0.22 * Math.sin(t * 0.8 - 1.7) + 0.3 * arm;
    const blink = Math.max(narrow * 0.35, ...[2.1, 7.3, 11.9, 17].map((b) => Math.exp(-(((t % 19) - b) ** 2) / 0.006)));
    const P = pins([
      { px: 640, py: 1700, mask: (x, y) => smooth(1500, 700, y) * smooth(230, 380, x), sy: 1 + 0.006 * br, sx: 1 + 0.004 * br },
      { px: 690, py: 640, mask: (x, y) => smooth(700, 420, y) * smooth(285, 330, x), rot: 0.014 * slow + 0.02 * gaze, dx: 7 * gaze },
      { px: 440, py: 760, mask: (x, y) => smooth(470, 250, x) * smooth(900, 780, y), rot: a1 },
      { px: 200, py: 560, mask: (x, y) => smooth(285, 215, x) * smooth(640, 420, y), rot: a2 * 0.55 },
      { px: 90, py: 330, mask: (x, y) => smooth(215, 150, x) * smooth(400, 220, y), rot: a3 * 0.6 },
      { x: 1130, y: 1170, rx: 95, px: 1190, py: 1300, rot: 0.10 * Math.sin(t * 0.9 + 1) },
      { x: 120, y: 1270, rx: 110, px: 150, py: 1440, rot: 0.06 * Math.sin(t * 0.75 + 2) },
      { x: 590, y: 1655, rx: 80, ry: 50, px: 480, py: 1690, rot: 0.05 * Math.sin(t * 0.7 + 3) },
      { x: 1130, y: 1500, rx: 110, ry: 80, dx: 4 * Math.sin(t * 0.9), dy: 3 * Math.cos(t * 0.9) },
      { x: EYE[0] + 12, y: EYE[1], rx: 34, ry: 17, dx: 11 * gaze },
      { x: EYE[0], y: EYE[1] + 12, rx: 92, ry: 42, sy: 1 - 0.72 * blink },
    ]);
    const L = [(lock[0] - O.position.x) / (s * sc) + T.otto.image.width / 2, T.otto.image.height - (lock[1] - O.position.y) / (s * sc)];
    const suck = (x, y, o) => { // come un vero polpo: la parte più vicina entra per prima, il resto si allunga e la segue
      P(x, y, o); if (enter <= 0) return;
      const d = Math.hypot(o[0] - L[0], o[1] - L[1]) / 1500, k = smooth(d * 0.62, d * 0.62 + 0.38, enter), sw = k * (1 - k) * 1.9, dx = (o[0] - L[0]) * (1 - k), dy = (o[1] - L[1]) * (1 - k), pinch = 1 - 0.75 * smooth(0, 1, k);
      o[0] = L[0] + (dx * Math.cos(sw) - dy * Math.sin(sw)) * pinch; o[1] = L[1] + dx * Math.sin(sw) + dy * Math.cos(sw);
    };
    otto.warp(suck); mirror.warp(enter > 0 ? suck : P); mirror.scale.y = -1; mirror.u.uAlpha.value = 0.34 * pres * (1 - smooth(0, 0.35, enter));
    otto.u.uAlpha.value = pres; otto.u.uTint.value.setScalar(lerp(0.96, 1.06, key) * tint);
    otto.u.uFlat.value = 0.75 * smooth(0.55, 1, enter); blob.material.opacity = 0.55 * pres * (1 - smooth(0.1, 0.5, enter));
    const q = [0, 0], spot = (p) => { q[0] = p[0]; q[1] = p[1]; suck(p[0], p[1], q); return at(q); }, v = 1 - smooth(0.5, 0.95, enter), fl = 1 + 0.05 * Math.sin(t * 7) + 0.04 * Math.sin(t * 11.3);
    otto.u.uSpot.value.set(KEY[0] / T.otto.image.width, 1 - KEY[1] / T.otto.image.height, 0.14 + 0.16 * key, 0.42 * key * v * fl);
    const [kx, ky] = spot(KEY); for (const m of [kGlow, kCore, flareH, flareV]) m.position.set(kx, ky, 0.15);
    kGlow.set((0.18 + 0.75 * key) * pres * v * fl, 2.2 + 4.5 * key); kCore.set((0.3 + 0.7 * key) * pres * v, 0.55 + 1.1 * key); flareH.set(key * pres * v, 1.5 + 7 * key); flareV.set(key * 0.7 * pres * v, 1 + 3.5 * key);
    const [ex, ey] = spot(EYE); eGlow.position.set(ex, ey, 0.12); eGlow.set((st.eye ?? 0.12) * pres * v * (1 - blink), 1.1 + 0.5 * (st.eye ?? 0));
    const [rx, ry] = spot(RING); rGlow.position.set(rx, ry, 0.12); rGlow.set((0.3 + 0.12 * Math.sin(t * 2.1) + 0.4 * key) * pres * v, 1.1);
    steam.a = pres * (1 - smooth(0, 0.2, enter)); steam.draw(t);
  };
  g.eyeAt = () => { const [x, y] = at(EYE); return [O.position.x + x * O.scale.x, O.position.y + y * O.scale.y, -4]; };
  return g;
}
