/* Il museo: apertura e chiusura usano la stessa scena, così l'ultimo fotogramma può coincidere col primo. */
(function () {
  const { clamp, ease, lerp, gesture } = Otto;
  // Camera: [tempo, scala, x, y] dove (x,y) è il punto del museo al centro dell'area d'interesse (540,860).
  function camAt(K, t) {
    if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 1; i < K.length; i++) if (t <= K[i][0]) { const k = ease((t - K[i - 1][0]) / (K[i][0] - K[i - 1][0])); return [1, 2, 3].map((j) => lerp(K[i - 1][j], K[i][j], k)); }
    return K[K.length - 1].slice(1);
  }
  const track = (K, t) => camAt(K.map(([a, b]) => [a, b, 0, 0]), t)[0];

  function stage(host, cfg) {
    const svg = host.querySelector("svg[data-stage]"), cam = svg.querySelector('[data-role="cam"]');
    const slot = (n) => [...cam.querySelectorAll("[data-slot]")].find((e) => e.dataset.slot === n);
    const obj = slot("object"), high = Otto.bounds(obj).y0 < 760;
    // Un oggetto alto (porta, ascensore, lampione) coprirebbe Otto: l'inquadratura usa la sua versione "tall".
    const V = high && cfg.variant.tall ? { ...cfg.variant, ...cfg.variant.tall } : cfg.variant;
    const otto = slot("otto"), rig = Otto.ottoRig(otto), acts = Otto.rigActs(cam, { ...cfg, key: 0, words: [], len: cfg.len, pre: cfg.pre });
    if (V.front === "otto") obj.parentNode.insertBefore(obj, otto); // Otto in primo piano
    const deep = [...cam.querySelectorAll("[data-depth]")].map((e) => ({ e, z: +e.dataset.depth }));
    const pillar = slot("pillar"), halo = slot("halo");
    if (pillar && !V.pillar) pillar.style.display = "none";
    const dais = slot("dais");
    if (dais) V.dais ? dais.setAttribute("transform", `translate(${V.otto.x} ${V.otto.y - 26}) scale(${V.dais})`) : (dais.style.display = "none");
    // Se Otto sta più in alto, sotto la pedana serve un secondo gradino: altrimenti resterebbe sospesa.
    if (dais && V.dais && V.otto.y - 26 + 252 * V.dais < 1195) {
      const step = dais.cloneNode(true);
      step.removeAttribute("data-slot");
      step.setAttribute("transform", `translate(${V.otto.x} 960) scale(${1.1 * V.dais} 1)`);
      dais.before(step);
    }
    const lock = [V.object.x + (cfg.lock[0] - 540) * V.object.s, V.object.y + (cfg.lock[1] - 1212) * V.object.s];
    return {
      svg, V, lock,
      draw(t, c, s) { // t: tempo dei movimenti continui; c: camera; s: stato di Otto
        const [k, x, y] = c;
        cam.setAttribute("transform", `translate(540 860) scale(${k.toFixed(5)}) translate(${(-x).toFixed(2)} ${(-y).toFixed(2)})`);
        deep.forEach((d) => d.e.setAttribute("transform", `translate(${((x - 540) * (1 - d.z)).toFixed(2)} ${((y - 860) * (1 - d.z)).toFixed(2)})`));
        acts.forEach((f) => f(t));
        obj.setAttribute("transform", `translate(${V.object.x} ${(V.object.y - (s.lift || 0)).toFixed(2)}) scale(${V.object.s}) translate(-540 -1212)`);
        if (halo) { halo.setAttribute("transform", `translate(${V.object.x} ${V.object.y - 250 * V.object.s}) scale(${V.object.s})`); halo.setAttribute("opacity", (0.55 + 0.45 * (s.key || 0)).toFixed(3)); }
        // Ingresso: Otto si allunga verso la serratura dell'oggetto, prima largo poi sottile, e sparisce dentro.
        const q = s.enter || 0, S = V.otto.s, a = ease(clamp(q / 0.45)), b = ease(clamp((q - 0.3) / 0.7)), nap = s.nap || 0;
        const ox = lerp(V.otto.x, lock[0], b), oy = lerp(V.otto.y, lock[1] + 40 * (1 - b), b), dx = lock[0] - V.otto.x;
        const sx = S * (1 + 0.16 * nap) * (1 - 0.55 * a) * (1 - b) + 0.004, sy = S * (1 - 0.5 * nap) * (1 + 0.22 * Math.sin(Math.PI * a) ) * (1 - 0.97 * b);
        otto.setAttribute("transform", `translate(${ox.toFixed(2)} ${oy.toFixed(2)}) rotate(${(Math.sign(dx || 1) * -10 * Math.sin(Math.PI * clamp(q))).toFixed(2)}) scale(${(sx * (V.otto.flip ? -1 : 1)).toFixed(4)} ${sy.toFixed(4)}) translate(-530 ${-lerp(1240, 900, b).toFixed(1)})`);
        otto.style.visibility = q >= 1 || s.hide ? "hidden" : "visible";
        rig(t, { ...s, squeeze: a });
      },
    };
  }

  function hook(host, cfg) {
    const M = stage(host, cfg), V = M.V, q = (r) => [...M.svg.querySelectorAll("[data-role]")].find((e) => e.dataset.role === r);
    // La prima scena vera, ferma al fotogramma zero, vista attraverso l'iride.
    const world = q("next-world"), next = document.createElement("div");
    const draw0 = Otto.mountStill(world, cfg.next);
    const iris = q("iris"), rim = q("rim"), T = cfg.enter, side = Math.sign(M.lock[0] - V.otto.x) || 0;
    return (t) => {
      const key = clamp((t - T.key) / 0.55), look = ease(clamp((t - T.key) / 0.6)), enter = clamp((t - T.go) / (T.gone - T.go));
      const c = camAt(V.cam, t), z = clamp((t - T.go - 0.1) / (T.end - T.go - 0.1)), dive = z * z;
      const cam = [c[0] * (1 + 1.5 * dive), lerp(c[1], M.lock[0], ease(z)), lerp(c[2], M.lock[1], ease(z))];
      const wake = V.wake ? clamp((t - V.wake) / 0.7) : 1;
      M.draw(t, cam, { key: ease(key) * (1 + 0.12 * Math.sin(t * 9) * key), look: look * side * 0.9, lookY: look * 0.9, lid: 1 - ease(wake), arm: ease(clamp((t - T.key) / 0.8)), armX: 30, armY: -70, enter, nap: (V.nap || 0) * (1 - ease(clamp((t - V.wake + 0.35) / 1.1))) });
      const i = clamp((t - T.iris) / (T.end - T.iris)), R = 1420 * i * i * (3 - 2 * i) * (0.35 + 0.65 * i);
      const cx = 540 + (M.lock[0] - cam[1]) * cam[0], cy = 860 + (M.lock[1] - cam[2]) * cam[0];
      [iris, rim].forEach((e) => { e.setAttribute("cx", cx.toFixed(1)); e.setAttribute("cy", cy.toFixed(1)); e.setAttribute("r", R.toFixed(1)); });
      rim.setAttribute("stroke-width", (44 * (1 - i)).toFixed(1)); rim.setAttribute("opacity", i > 0 && i < 1 ? 1 : 0);
      const s = lerp(1.6, 1, 1 - Math.pow(1 - i, 3));
      world.style.visibility = i > 0 ? "visible" : "hidden";
      draw0(`translate(540 860) scale(${s.toFixed(5)}) translate(-540 -860)`);
    };
  }

  function closing(host, cfg) {
    const M = stage(host, cfg), V = M.V, L = cfg.len, start = V.cam[0].slice(1), O = V.object, c0 = cfg.cam[0];
    // La camera parte da dove l'oggetto si trovava nell'ultima scena: cambia solo il mondo intorno.
    const s0 = c0.s / O.s, match = [s0, O.x - c0.x * O.s, O.y - (1212 - 860 + c0.y) * O.s];
    const K = [[0, ...match], [0.35, ...match], [Math.min(2.6, L * 0.3), ...V.hero], [L * 0.62, V.hero[0] * 1.06, V.hero[1], V.hero[2] - 10], [L - 0.02, ...start]];
    const you = cfg.words.length ? cfg.words[cfg.words.length - 1].start : L - 2;
    return (t) => {
      const back = clamp((t - 0.45) / 1.15), end = clamp((t - (L - 1.5)) / 1.4), gone = V.wake ? ease(end) : 0;
      const glow = ease(clamp((t - 0.7) / 0.6)) * (1 - ease(end)), at = ease(clamp((t - you + 0.5) / 0.6)) * (1 - ease(end));
      const beat = Math.exp(-Math.pow((t - cfg.key) / 0.35, 2));
      M.draw(t - L, camAt(K, t), { key: Math.min(1, glow * 0.75 + 0.35 * beat), look: (1 - at) * 0.5 * (Math.sign(M.lock[0] - V.otto.x) || 0) * (1 - ease(end)), lookY: (1 - at) * 0.6 * (1 - ease(end)), arm: glow, armX: 30, armY: -70, lid: Math.max(0.35 * at, gone), enter: 1 - back, lift: 16 * beat, nap: (V.nap || 0) * ease(end) });
      host.style.opacity = cfg.in.d ? ease(clamp(t / cfg.in.d)) : 1;
    };
  }
  window.OttoMuseum = { hook, closing, camAt };
})();
