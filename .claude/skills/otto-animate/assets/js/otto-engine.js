/* Motore di movimento condiviso. Regola di fondo: tutto ciò che si vede dipende SOLO dal tempo della
   timeline, perché HyperFrames salta da un fotogramma all'altro in ordine qualsiasi. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const TAU = Math.PI * 2;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = (k) => k * k * (3 - 2 * k);
  const norm = (w) => (w || "").toLowerCase().replace(/[^a-z0-9]/g, "");

  // ── tentacoli: dalla spina (pochi punti) a una forma affusolata con ventose ──────────────────
  function sampleSpine(pts, n) {
    const out = [], m = pts.length - 1;
    for (let i = 0; i <= n; i++) {
      const u = (i / n) * m, k = Math.min(m - 1, Math.floor(u)), t = u - k;
      const p0 = pts[Math.max(0, k - 1)], p1 = pts[k], p2 = pts[k + 1], p3 = pts[Math.min(m, k + 2)];
      const f = (a) => 0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t * t * t);
      out.push([f(0), f(1)]);
    }
    return out;
  }
  const fmt = (p) => p[0].toFixed(1) + " " + p[1].toFixed(1);
  function smoothPath(p) {
    let d = "";
    for (let i = 1; i < p.length - 1; i++) d += "Q" + fmt(p[i]) + " " + fmt([(p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2]);
    return d + "L" + fmt(p[p.length - 1]);
  }
  function ribbon(line, w0, w1, a, b) {
    // Bordo tra i lati a e b (da -1 a 1) lungo la linea. a=-1,b=1 dà la sagoma intera.
    const n = line.length - 1, A = [], B = [];
    line.forEach((p, i) => {
      const q0 = line[Math.max(0, i - 1)], q1 = line[Math.min(n, i + 1)];
      let dx = q1[0] - q0[0], dy = q1[1] - q0[1];
      const len = Math.hypot(dx, dy) || 1;
      dx /= len; dy /= len;
      const w = lerp(w0, w1, Math.pow(i / n, 0.8)) / 2;
      A.push([p[0] - dy * w * a, p[1] + dx * w * a]);
      B.push([p[0] - dy * w * b, p[1] + dx * w * b]);
    });
    return { A, B, d: "M" + fmt(A[0]) + smoothPath(A) + "L" + fmt(B[B.length - 1]) + smoothPath(B.slice().reverse()) + "Z" };
  }
  const circle = (x, y, r) => `M${(x - r).toFixed(1)} ${y.toFixed(1)}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0`;

  function buildTentacle(g) {
    const kind = g.dataset.tentacle, mk = (attrs) => {
      const e = document.createElementNS(NS, "path");
      Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v));
      g.appendChild(e);
      return e;
    };
    g.textContent = "";
    const skin = kind === "skin";
    const edge = mk({ fill: "none", stroke: "var(--contorno)", "stroke-width": 22, "stroke-linejoin": "round", "stroke-linecap": "round" });
    const base = mk({ fill: skin ? "var(--rame)" : "var(--grafite)" });
    const shade = mk({ fill: skin ? "var(--rame-scuro)" : "var(--grafite-scura)", opacity: skin ? 0.6 : 0.8 });
    const light = mk({ fill: "none", stroke: skin ? "var(--rame-chiaro)" : "var(--metallo)", "stroke-width": skin ? 10 : 6, "stroke-linecap": "round", opacity: 0.9 });
    const dots = mk(skin ? { fill: "var(--ventose)", stroke: "var(--contorno)", "stroke-width": 5 } : { fill: "none", stroke: "var(--oro)", "stroke-width": 6, "stroke-linecap": "round" });
    const pts = g.dataset.spine.trim().split(/\s+/).map((p) => p.split(",").map(Number));
    const [w0, w1] = g.dataset.w.split(",").map(Number);
    return { pts, w0, w1, side: +g.dataset.side || 1, phase: +g.dataset.phase || 0, lift: +g.dataset.lift || 0, skin, edge, base, shade, light, dots };
  }
  function drawTentacle(T, t, s) {
    const n = T.pts.length - 1;
    // Il movimento nasce alla base e arriva in ritardo alla punta: è ciò che lo fa sembrare vivo.
    let pts = T.pts.map((p, i) => {
      const u = i / n, a = Math.pow(u, 1.5) * (T.lift ? 26 : 13);
      const w = TAU * (t / (T.lift ? 4.6 : 5.6)) - u * 2.4 + T.phase;
      let x = p[0] + Math.sin(w) * a, y = p[1] + Math.cos(w * 0.9 + 1) * a * 0.55;
      if (T.lift && s.arm) { x += s.arm * u * (s.armX || 0); y += s.arm * u * (s.armY || 0); }
      if (s.squeeze) { // si raccoglie in un fascio, la base prima della punta
        const k = ease(clamp(s.squeeze * 1.5 - u * 0.5));
        x = lerp(x, 530 + (x - 530) * 0.10, k); y = lerp(y, 700 + u * 640, k);
      }
      return [x, y];
    });
    const line = sampleSpine(pts, 22), thin = 1 - 0.45 * (s.squeeze || 0);
    const w0 = T.w0 * thin, w1 = T.w1 * thin, full = ribbon(line, w0, w1, -1, 1);
    const root = line[0], r0 = +(w0 / 2).toFixed(1);
    T.base.setAttribute("d", full.d + circle(root[0], root[1], r0));
    const from = 4, tip = full.A.slice(from).concat(full.B.slice(from).reverse());
    T.edge.setAttribute("d", "M" + fmt(tip[0]) + smoothPath(tip));
    const sh = ribbon(line, w0, w1, T.side * 0.15, T.side), sa = sh.A.slice(3), sb = sh.B.slice(3).reverse();
    T.shade.setAttribute("d", "M" + fmt(sa[0]) + smoothPath(sa.concat(sb)) + "Z");
    const hi = ribbon(line, w0, w1, -T.side * 0.52, 0).A.slice(2, 15);
    T.light.setAttribute("d", "M" + fmt(hi[0]) + smoothPath(hi));
    let d = "";
    const inner = ribbon(line, w0, w1, T.side * 0.56, T.side * -0.5);
    if (T.skin) for (let i = 3; i < 21; i += 2) { const r = Math.max(3.5, lerp(w0, w1, i / 22) * 0.17); d += circle(inner.A[i][0], inner.A[i][1], +r.toFixed(1)); }
    else for (let i = 4; i < 20; i += 4) d += `M${fmt(full.A[i])}L${fmt(full.B[i])}`;
    T.dots.setAttribute("d", d);
  }

  /* Otto: riceve l'SVG di brand/otto e restituisce draw(t, stato).
     stato: look [-1..1], key 0..1, lid 0..1 (1 = chiuso), arm 0..1, squeeze 0..1 */
  function ottoRig(svg) {
    const q = (n) => [...svg.querySelectorAll("[data-name]")].find((e) => e.dataset.name === n);
    const T = [...svg.querySelectorAll("[data-tentacle]")].map(buildTentacle);
    const E = {};
    ["head", "iris", "lid", "ring", "ring-glow", "key-glow", "crystal", "pendant", "siphon", "vapor", "body"].forEach((n) => (E[n] = q(n)));
    const puffs = [];
    if (E.vapor) {
      const [vx, vy] = E.vapor.dataset.at.split(",").map(Number);
      for (let i = 0; i < 4; i++) {
        const c = document.createElementNS(NS, "circle");
        c.setAttribute("fill", "var(--bianco)");
        E.vapor.appendChild(c);
        puffs.push({ c, vx, vy, i });
      }
    }
    const set = (e, k, v) => e && e.setAttribute(k, v);
    return function draw(t, s) {
      T.forEach((x) => drawTentacle(x, t, s));
      const br = Math.sin((TAU * t) / 4.2), key = s.key || 0, flick = 0.94 + 0.06 * Math.sin(t * 7.3) * Math.sin(t * 3.1);
      set(E.head, "transform", `translate(0 ${(-4 * br).toFixed(2)}) rotate(${((s.look || 0) * -3.5 + 0.7 * Math.sin(t * 0.9)).toFixed(3)} 530 650)`);
      set(E.body, "transform", `translate(530 1120) scale(${(1 + 0.007 * br).toFixed(4)} ${(1 - 0.006 * br).toFixed(4)}) translate(-530 -1120)`);
      set(E.iris, "transform", `translate(${((s.look || 0) * -24 + 1.5 * Math.sin(t * 1.3)).toFixed(2)} ${((s.lookY || 0) * 14).toFixed(2)})`);
      const blink = Math.exp(-Math.pow((((((t + 1.1) % 4.7) + 4.7) % 4.7) - 2.35) / 0.09, 2));
      set(E.lid, "transform", `translate(0 ${(Math.max(s.lid || 0, blink * 0.95) * 82).toFixed(2)})`);
      set(E.ring, "stroke-width", (8 + 2.5 * Math.sin(t * 2.1) + key * 3).toFixed(2));
      set(E["ring-glow"], "opacity", (0.35 + 0.15 * Math.sin(t * 2.1) + 0.3 * key).toFixed(3));
      set(E["key-glow"], "opacity", ((0.16 + 0.84 * key) * flick).toFixed(3));
      set(E["key-glow"], "r", (140 + 150 * key + 8 * Math.sin(t * 3)).toFixed(1));
      set(E.pendant, "transform", `rotate(${(2.2 * Math.sin((TAU * t) / 3.4)).toFixed(3)} 516 816)`);
      puffs.forEach((p) => {
        const u = (((t / 3.2 + p.i / 4) % 1) + 1) % 1;
        set(p.c, "cx", (p.vx - 26 * u - 16 * Math.sin(u * 5 + p.i)).toFixed(1));
        set(p.c, "cy", (p.vy - 150 * u).toFixed(1));
        set(p.c, "r", (7 + 24 * u).toFixed(1));
        set(p.c, "opacity", (0.5 * Math.sin(Math.PI * u) * (1 - (s.squeeze || 0))).toFixed(3));
      });
    };
  }

  // ── geometria: serve a pieghe, fusioni e punti di rotazione, senza dipendere dal layout ──────
  function parsePath(d) {
    const out = []; let x = 0, y = 0;
    for (const m of d.matchAll(/([MLHVCQZ])([^A-Za-z]*)/g)) {
      const n = (m[2].match(/-?\d*\.?\d+(?:e-?\d+)?/g) || []).map(Number), c = m[1];
      if (c === "Z") { out.push(["Z", []]); continue; }
      if (c === "H") { n.forEach((v) => { x = v; out.push(["L", [x, y]]); }); continue; }
      if (c === "V") { n.forEach((v) => { y = v; out.push(["L", [x, y]]); }); continue; }
      const size = { M: 2, L: 2, C: 6, Q: 4 }[c];
      for (let i = 0; i + size <= n.length; i += size) out.push([c === "M" && i ? "L" : c, n.slice(i, i + size)]);
      x = n[n.length - 2]; y = n[n.length - 1];
    }
    return out;
  }
  const writePath = (p) => p.map(([c, n]) => c + n.map((v) => v.toFixed(1)).join(" ")).join("");
  function matrixTo(el, top) { // matrice da el fino a top, letta dagli attributi
    let m = new DOMMatrix();
    for (let e = el; e && e !== top; e = e.parentNode) {
      const l = e.transform && e.transform.baseVal;
      if (l && l.numberOfItems) {
        let own = new DOMMatrix();
        for (let i = 0; i < l.numberOfItems; i++) { const q = l.getItem(i).matrix; own = own.multiply(new DOMMatrix([q.a, q.b, q.c, q.d, q.e, q.f])); }
        m = own.multiply(m);
      }
    }
    return m;
  }
  const num = (e, k) => parseFloat(e.getAttribute(k) || 0);
  function bounds(g) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    g.querySelectorAll("path,rect,circle,ellipse").forEach((e) => {
      if (e.closest("clipPath,defs,mask")) return;
      const m = matrixTo(e, g.parentNode), P = [];
      if (e.tagName === "path") parsePath(e.getAttribute("d") || "").forEach(([, n]) => { for (let i = 0; i < n.length; i += 2) P.push([n[i], n[i + 1]]); });
      else if (e.tagName === "rect") { const x = num(e, "x"), y = num(e, "y"), w = num(e, "width"), h = num(e, "height"); P.push([x, y], [x + w, y + h], [x, y + h], [x + w, y]); }
      else { const x = num(e, "cx"), y = num(e, "cy"), a = num(e, "rx") || num(e, "r"), b = num(e, "ry") || num(e, "r"); P.push([x - a, y], [x + a, y], [x, y - b], [x, y + b]); }
      P.forEach(([x, y]) => { const q = m.transformPoint({ x, y }); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); });
    });
    return { x0, y0, x1, y1, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 };
  }

  // ── curve di movimento ───────────────────────────────────────────────────────────────────────
  // k vale 1 al momento "hit"; prima c'è un piccolo caricamento, dopo un assestamento smorzato.
  function gesture(t, hit, dur, over = 0.07) {
    const a = hit - dur, pre = 0.11;
    if (t <= a - pre) return 0;
    if (t < a) return -0.035 * Math.sin((Math.PI / 2) * ((t - a + pre) / pre));
    if (t < hit) { const k = (t - a) / dur; return -0.035 + 1.035 * (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2); }
    const u = t - hit;
    return 1 + over * Math.sin(u * 17) * Math.exp(-u * 13);
  }
  const plain = (t, hit, dur) => ease(clamp((t - hit + dur) / dur));

  // ── azioni scritte negli SVG: data-act="drop@key; bob(6,3); out(fade)@end-0.3" ───────────────
  function parseActs(s) {
    return (s || "").split(";").map((x) => x.trim()).filter(Boolean).map((x) => {
      const m = x.match(/^([a-z]+)(?:\(([^)]*)\))?(?:@([^~]+))?(?:~([\d.]+))?$/);
      if (!m) throw new Error("data-act non valido: " + x);
      return { verb: m[1], args: (m[2] || "").split(",").map((v) => v.trim()).filter(Boolean), at: m[3] && m[3].trim(), dur: m[4] && +m[4] };
    });
  }
  function timeOf(expr, cfg) {
    if (expr == null) return cfg.key;
    const m = String(expr).match(/^(key|start|end|word:[a-z0-9']+|[\d.]+%|[\d.]+)\s*([+-]\s*[\d.]+)?$/i);
    if (!m) throw new Error("tempo non valido: " + expr);
    const plus = m[2] ? parseFloat(m[2].replace(/\s/g, "")) : 0, b = m[1];
    if (b === "key") return cfg.key + plus;
    if (b === "start") return plus;
    if (b === "end") return cfg.len + plus;
    if (b.startsWith("word:")) {
      const w = cfg.words.find((x) => norm(x.text) === norm(b.slice(5)));
      if (!w) throw new Error(`parola "${b.slice(5)}" assente nella scena ${cfg.id}`);
      return w.start + plus;
    }
    return (b.endsWith("%") ? (parseFloat(b) / 100) * cfg.len : parseFloat(b)) + plus;
  }
  const ENTER = { drop: 0.42, rise: 0.45, slide: 0.45, pop: 0.32, grow: 0.45, growx: 0.45, draw: 0.6, fade: 0.35, wipe: 0.6 };
  let uid = 0;

  function makeAct(el, act, cfg) {
    // Ogni azione vive nel suo gruppo contenitore: così due movimenti sullo stesso pezzo non si annullano mai.
    const wrap = document.createElementNS(NS, "g");
    const B = bounds(el);
    el.parentNode.insertBefore(wrap, el);
    wrap.appendChild(el);
    const n = act.args.map(Number), piv = el.dataset.pivot && el.dataset.pivot.split(",").map(Number);
    const px = piv ? piv[0] : B.cx, bottom = piv ? piv[1] : B.y1, mid = piv ? piv[1] : B.cy;
    const at = timeOf(act.at, cfg), dur = act.dur || ENTER[act.verb] || 0.5;
    const tf = (s) => wrap.setAttribute("transform", s), op = (o) => wrap.setAttribute("opacity", clamp(o).toFixed(3));
    const show = (t, t0) => (wrap.style.visibility = t >= t0 ? "visible" : "hidden");
    const about = (x, y, sx, sy, r = 0) => `translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${r.toFixed(3)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(${(-x).toFixed(2)} ${(-y).toFixed(2)})`;
    const from = at - dur - 0.02, W = act.at ? (t) => clamp((t - at) / 0.5) : () => 1;
    switch (act.verb) {
      case "drop": {
        const h = n[0] || Math.max(520, B.y1 - 160);
        return (t) => { show(t, from); const k = clamp((t - at + dur) / dur), u = Math.max(0, t - at), s = t < at ? 0 : 0.10 * Math.exp(-u * 11) * Math.cos(u * 24); tf(`translate(0 ${(-h * (1 - k * k)).toFixed(2)}) ` + about(px, bottom, 1 + s * 0.7, 1 - s)); };
      }
      case "rise": return (t) => { show(t, from); tf(`translate(0 ${((n[0] || 320) * (1 - gesture(t, at, dur))).toFixed(2)})`); op((t - from) / 0.12); };
      case "slide": return (t) => { show(t, from); const k = 1 - gesture(t, at, dur, 0.04); tf(`translate(${((n[0] || 0) * k).toFixed(2)} ${((n[1] || 0) * k).toFixed(2)})`); };
      case "pop": return (t) => { show(t, from); const k = Math.max(0.001, gesture(t, at, dur, 0.16)); tf(about(px, mid, k, k)); };
      case "grow": return (t) => { show(t, from); tf(about(px, bottom, 1, Math.max(0.001, gesture(t, at, dur, 0.12)))); };
      case "growx": return (t) => { show(t, from); tf(about(piv ? px : B.x0, mid, Math.max(0.001, gesture(t, at, dur, 0.05)), 1)); };
      case "fade": return (t) => { show(t, from); op(plain(t, at, dur)); };
      case "wipe": {
        const c = document.createElementNS(NS, "clipPath"), r = document.createElementNS(NS, "rect"), id = "wipe-" + cfg.pre + uid++;
        c.id = id; c.appendChild(r); wrap.parentNode.insertBefore(c, wrap); wrap.setAttribute("clip-path", `url(#${id})`);
        const m = 40, x = B.x0 - m, y = B.y0 - m, w = B.x1 - B.x0 + 2 * m, h = B.y1 - B.y0 + 2 * m, dir = act.args[0] || "up";
        return (t) => {
          show(t, from); const k = plain(t, at, dur);
          r.setAttribute("x", dir === "left" ? x + w * (1 - k) : x); r.setAttribute("y", dir === "up" ? y + h * (1 - k) : y);
          r.setAttribute("width", dir === "left" || dir === "right" ? w * k : w); r.setAttribute("height", dir === "up" || dir === "down" ? h * k : h);
        };
      }
      case "draw": {
        const P = [...el.querySelectorAll("path,circle,ellipse"), ...(el.matches("path,circle,ellipse") ? [el] : [])];
        P.forEach((p) => { p.setAttribute("pathLength", "1"); p.setAttribute("stroke-dasharray", "1 1.2"); });
        return (t) => { show(t, from); P.forEach((p, i) => { const lag = P.length > 1 ? 0.5 / P.length : 0, k = clamp((clamp((t - at + dur) / dur) - i * lag) / (1 - (P.length - 1) * lag)); p.setAttribute("stroke-dashoffset", (1.08 * (1 - ease(k))).toFixed(4)); }); };
      }
      case "move": return (t) => { const k = gesture(t, at, dur, 0.05); tf(`translate(${((n[0] || 0) * k).toFixed(2)} ${((n[1] || 0) * k).toFixed(2)})`); };
      case "rot": return (t) => tf(about(px, mid, 1, 1, n[0] * gesture(t, at, dur, 0.08)));
      case "scale": return (t) => { const k = gesture(t, at, dur, 0.08), y = n.length > 1 ? n[1] : n[0]; tf(about(px, bottom, 1 + (n[0] - 1) * k, 1 + (y - 1) * k)); };
      case "dim": return (t) => op(lerp(1, n[0] || 0, plain(t, at, dur)));
      case "out": {
        const kind = act.args[0] || "fade";
        return (t) => {
          const k = plain(t, at, dur); wrap.style.visibility = k >= 1 ? "hidden" : "visible";
          if (kind === "drop") tf(`translate(0 ${(1100 * k * k).toFixed(1)}) ` + about(px, mid, 1, 1, 14 * k));
          else if (kind === "rise") { tf(`translate(0 ${(-320 * k).toFixed(1)})`); op(1 - k); }
          else if (kind === "pop") tf(about(px, mid, 1 - k + 0.001, 1 - k + 0.001));
          else op(1 - k);
        };
      }
      case "morph": {
        const P = [...el.querySelectorAll("[data-to]"), ...(el.dataset.to ? [el] : [])].map((p) => {
          const a = parsePath(p.getAttribute("d")), b = parsePath(p.dataset.to);
          if (a.length !== b.length || a.some((c, i) => c[0] !== b[i][0])) throw new Error(`morph: d e data-to hanno comandi diversi in ${el.id}`);
          return { p, a, b };
        });
        return (t) => { const k = gesture(t, at, dur, 0.08); P.forEach(({ p, a, b }) => p.setAttribute("d", writePath(a.map(([c, v], i) => [c, v.map((q, j) => lerp(q, b[i][1][j], k))])))); };
      }
      case "bend": { // bend(x0,x1,profondità) oppure bend(x0,x1,da,a): piega verso il basso tutto ciò che sta tra x0 e x1
        const [x0, x1] = n, [d0, d1] = n.length > 3 ? [n[2], n[3]] : [0, n[2]], f = (x) => (x <= x0 || x >= x1 ? 0 : Math.pow(Math.sin((Math.PI * (x - x0)) / (x1 - x0)), 2));
        const items = [...el.querySelectorAll("path,circle,ellipse,rect")].filter((e) => !e.closest("defs")).map((e) => {
          const m = matrixTo(e, wrap), inv = m.inverse(), v = (d) => [inv.c * d, inv.d * d];
          if (e.tagName === "path") return { e, v, seg: parsePath(e.getAttribute("d")).map(([c, q]) => [c, q, q.map((_, i) => (i % 2 ? 0 : f(m.transformPoint({ x: q[i], y: q[i + 1] }).x)))]) };
          const c = bounds(e), base = e.getAttribute("transform") || "", pm = matrixTo(e.parentNode, wrap).inverse();
          return { e, base, pm, k: f(m.transformPoint({ x: num(e, "cx") || num(e, "x") + num(e, "width") / 2, y: 0 }).x) };
        });
        return (t) => {
          const d = d0 + (d1 - d0) * gesture(t, at, dur, 0.12);
          items.forEach((i) => {
            if (i.seg) i.e.setAttribute("d", writePath(i.seg.map(([c, q, w]) => [c, q.map((z, j) => { const o = i.v(d * w[j - (j % 2)]); return z + o[j % 2]; })])));
            else i.e.setAttribute("transform", `translate(${(i.pm.c * d * i.k).toFixed(2)} ${(i.pm.d * d * i.k).toFixed(2)}) ${i.base}`);
          });
        };
      }
      // movimenti continui; con @tempo iniziano da lì, dolcemente
      case "bob": return (t) => tf(`translate(0 ${(W(t) * (n[0] || 8) * Math.sin((TAU * t) / (n[1] || 3.4) + (n[2] || 0))).toFixed(2)})`);
      case "drift": return (t) => tf(`translate(${(n[0] * (t / 5)).toFixed(2)} ${((n[1] || 0) * (t / 5)).toFixed(2)})`);
      case "breathe": return (t) => { const s = (n[0] || 0.03) * W(t) * Math.sin((TAU * t) / (n[1] || 3.6)); tf(about(px, bottom, 1 - s * 0.25, 1 + s)); };
      case "sway": return (t) => tf(about(px, mid, 1, 1, W(t) * (n[0] || 3) * Math.sin((TAU * t) / (n[1] || 3) + (n[2] || 0))));
      case "jitter": return (t) => tf(`translate(${(W(t) * (n[0] || 4) * Math.sin(t * 47)).toFixed(2)} ${(W(t) * (n[0] || 4) * 0.6 * Math.sin(t * 61 + 1)).toFixed(2)})`);
      case "turn": return (t) => { const k = Math.cos((TAU * t) / (n[0] || 4) + TAU * (n[1] || 0)); tf(about(px, mid, Math.abs(k) < 0.03 ? 0.03 : k, 1)); }; // gira su sé stesso attorno a un asse verticale
      case "spin": return (t) => tf(about(px, mid, 1, 1, (360 * t) / (n[0] || 6)));
      case "pulse": { const a = n.length ? n[0] : 0.4, b = n.length > 1 ? n[1] : 1; return (t) => op(lerp(b, lerp(a, b, 0.5 + 0.5 * Math.sin((TAU * t) / (n[2] || 1.6) - Math.PI / 2 - TAU * (n[3] || 0))), W(t))); }
      case "flow": { const P = [...el.querySelectorAll("path"), ...(el.matches("path") ? [el] : [])]; return (t) => P.forEach((p) => p.setAttribute("stroke-dashoffset", (-(n[0] || 60) * t).toFixed(1))); }
      default: throw new Error("azione sconosciuta: " + act.verb);
    }
  }
  function rigActs(scope, cfg) {
    const F = [];
    // Dal più interno al più esterno: le misure di un gruppo si prendono prima di animare chi lo contiene.
    [...scope.querySelectorAll("[data-act]")].reverse().forEach((el) => parseActs(el.dataset.act).forEach((a) => F.push(makeAct(el.__w || el, a, cfg), (el.__w = (el.__w || el).parentNode) && null)));
    return F.filter(Boolean);
  }

  const mk = (parent, tag, attrs) => { const e = document.createElementNS(NS, tag); Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, v)); parent.appendChild(e); return e; };
  const rnd = (seed) => { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

  // ── effetti condivisi dai modelli ────────────────────────────────────────────────────────────
  const FX = {
    ring(p, x, y, color, at, r = 520) { const c = mk(p, "circle", { cx: x, cy: y, fill: "none", stroke: `var(--${color})` }); return (t) => { const k = clamp((t - at) / 0.55); c.setAttribute("r", (60 + r * (1 - Math.pow(1 - k, 3))).toFixed(1)); c.setAttribute("stroke-width", (26 * (1 - k)).toFixed(1)); c.setAttribute("opacity", t < at || k >= 1 ? 0 : (0.8 * (1 - k)).toFixed(3)); }; },
    rays(p, x, y, color, at, r = 330) { const L = Array.from({ length: 12 }, (_, i) => mk(p, "path", { stroke: `var(--${color})`, "stroke-width": 12, "stroke-linecap": "round", "data-a": (TAU * (i + 0.5)) / 12 })); return (t) => { const k = clamp((t - at) / 0.42), a = r * (0.75 + 0.45 * ease(k)), b = r * (0.75 + 0.75 * (1 - Math.pow(1 - k, 3))); L.forEach((l) => { const q = +l.dataset.a; l.setAttribute("d", `M${(x + Math.cos(q) * a * 1.15).toFixed(1)} ${(y + Math.sin(q) * a).toFixed(1)}L${(x + Math.cos(q) * b * 1.15).toFixed(1)} ${(y + Math.sin(q) * b).toFixed(1)}`); l.setAttribute("opacity", t < at || k >= 1 ? 0 : (1 - k * k).toFixed(3)); }); }; },
    dust(p, x, y, color, at, seed) { const R = rnd(seed), D = Array.from({ length: 9 }, (_, i) => ({ c: mk(p, "circle", { fill: `var(--${color})` }), a: Math.PI * (1.05 + 0.9 * (i / 8)), v: 90 + 170 * R(), r: 10 + 16 * R() })); return (t) => { const k = clamp((t - at) / 0.6), e = 1 - Math.pow(1 - k, 3); D.forEach((d) => { d.c.setAttribute("cx", (x + Math.cos(d.a) * d.v * e * 1.7).toFixed(1)); d.c.setAttribute("cy", (y + Math.sin(d.a) * d.v * e * 0.45).toFixed(1)); d.c.setAttribute("r", (d.r * (1 - 0.6 * k)).toFixed(1)); d.c.setAttribute("opacity", t < at || k >= 1 ? 0 : (0.8 * (1 - k)).toFixed(3)); }); }; },
    motes(p, color, count, seed, up = 1) { const R = rnd(seed), M = Array.from({ length: count }, () => ({ c: mk(p, "circle", { fill: `var(--${color})`, r: (3 + 7 * R()).toFixed(1) }), x: 1080 * R(), y: 1300 * R(), v: 26 + 40 * R(), f: TAU * R() })); return (t) => M.forEach((m) => { const y = (((m.y - up * m.v * t) % 1300) + 1300) % 1300; m.c.setAttribute("cx", (m.x + 18 * Math.sin(t * 0.8 + m.f)).toFixed(1)); m.c.setAttribute("cy", y.toFixed(1)); m.c.setAttribute("opacity", (0.55 * Math.sin((Math.PI * y) / 1300)).toFixed(3)); }); },
    tint(p, color, at, max = 0.3, hold = 0.5) { const r = mk(p, "rect", { x: -200, y: -200, width: 1480, height: 2320, fill: `var(--${color})` }); return (t) => r.setAttribute("opacity", (t < at ? 0 : max * Math.exp(-(t - at) / hold)).toFixed(3)); },
  };

  // Movimento predefinito del modello: solo se il disegno non ne ha già uno suo, sul gruppo o sui pezzi che contiene.
  const ENTERS = /\b(drop|rise|slide|pop|growx?|fade|wipe|draw)\b/;
  function actDefault(el, s) {
    if (!el || el.dataset.act) return;
    if ([...el.querySelectorAll("[data-act]")].some((e) => ENTERS.test(e.dataset.act))) return;
    el.dataset.act = s;
  }

  /* Monta una scena. Il modello HTML passa `recipe`, che aggiunge ciò che è tipico di quel modello. */
  function mount(host, cfg, recipe) {
    const svg = host.querySelector("svg[data-stage]"), cam = svg.querySelector('[data-role="cam"]');
    const role = (n) => [...cam.querySelectorAll("[data-name]")].find((e) => e.dataset.name === n), roles = (re) => [...cam.querySelectorAll("[data-name]")].filter((e) => re.test(e.dataset.name));
    const fx = mk(cam, "g", {}), over = mk(svg, "g", {}), F = [], S = { shake: null, punch: null };
    const ctx = { cfg, svg, cam, role, roles, fx, over, FX, mk, add: (f) => f && F.push(f), S, at: (e) => timeOf(e, cfg),
      act: actDefault, bounds, key: cfg.key };
    if (recipe) recipe(ctx);
    rigActs(cam, cfg).forEach((f) => F.push(f));
    const deep = [...cam.querySelectorAll("[data-depth]")].map((e) => ({ e, z: +e.dataset.depth, b: e.getAttribute("transform") || "" }));
    let blur = null;
    if (/left|right|up|down/.test(cfg.in.kind + cfg.out.kind)) {
      const f = mk(svg, "filter", { id: cfg.pre + "mblur", x: "-10%", y: "-10%", width: "120%", height: "120%" });
      blur = mk(f, "feGaussianBlur", { stdDeviation: "0 0" });
    }
    const [c0, c1] = cfg.cam, V = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] };
    return function draw(t) {
      F.forEach((f) => f(t));
      // Camera: sempre in lento movimento, continua da una scena all'altra perché l'arrivo di una è la partenza della successiva.
      const k = clamp(t / cfg.len, 0, 1.2), e = lerp(k, ease(clamp(k)), 0.5);
      let s = lerp(c0.s, c1.s, e), x = lerp(c0.x, c1.x, e), y = lerp(c0.y, c1.y, e), sx = 0, sy = 0;
      if (S.shake != null && t > S.shake) { const u = t - S.shake, a = 16 * Math.exp(-u * 9); sx = a * Math.sin(u * 62); sy = a * 0.7 * Math.cos(u * 51); }
      if (S.punch != null) { const u = t - S.punch; s *= 1 + (u > 0 ? 0.028 * Math.exp(-u * 5) * Math.sin(Math.min(u * 14, Math.PI / 2)) : 0); }
      let dx = 0, dy = 0, o = 1, b = 0;
      const din = cfg.in.d, dout = cfg.out.d;
      if (din && t < din) {
        const q = clamp(t / din), z = ease(q), v = V[cfg.in.kind];
        if (v) { dx = -v[0] * 1080 * (1 - z); dy = -v[1] * 1920 * (1 - z); b = 46 * 4 * q * (1 - q); } else if (cfg.in.kind === "fade") o = z;
      }
      if (dout && t > cfg.len) {
        const q = clamp((t - cfg.len) / dout), z = ease(q), v = V[cfg.out.kind];
        if (v) { dx = v[0] * 1080 * z; dy = v[1] * 1920 * z; b = 46 * 4 * q * (1 - q); }
      }
      cam.setAttribute("transform", `translate(${(540 + sx + dx).toFixed(2)} ${(860 + sy + dy).toFixed(2)}) scale(${s.toFixed(5)}) translate(${(-540 + x).toFixed(2)} ${(-860 + y).toFixed(2)})`);
      deep.forEach((d) => d.e.setAttribute("transform", `translate(${(x * (d.z - 1)).toFixed(2)} ${(y * (d.z - 1)).toFixed(2)}) ${d.b}`));
      over.setAttribute("transform", `translate(${dx.toFixed(1)} ${dy.toFixed(1)})`);
      host.style.opacity = o;
      if (blur) { const v = V[cfg.in.kind] && t < din ? V[cfg.in.kind] : V[cfg.out.kind] || [0, 0]; blur.setAttribute("stdDeviation", v[0] ? `${b.toFixed(1)} 0` : `0 ${b.toFixed(1)}`); if (b > 0.5) cam.setAttribute("filter", `url(#${cfg.pre}mblur)`); else cam.removeAttribute("filter"); }
    };
  }

  // Etichetta breve (data o parola): sempre nello stesso punto, dentro l'area libera.
  function tag(ctx) {
    const { cfg, over } = ctx;
    if (!cfg.tag) return;
    const g = mk(over, "g", {}), w = cfg.tagWidth + 84;
    mk(g, "rect", { x: 540 - w / 2, y: 306, width: w, height: 96, rx: 48, fill: "var(--avorio)", stroke: "var(--contorno)", "stroke-width": 7 });
    const s = mk(g, "text", { x: 540, y: 372, "text-anchor": "middle", class: "otto-tag", fill: "var(--contorno)" });
    s.textContent = cfg.tag;
    const a = 0.45, z = cfg.len - 0.26;
    ctx.add((t) => { const k = Math.max(0, gesture(t, a, 0.32, 0.14)) * (1 - ease(clamp((t - z) / 0.18))); g.setAttribute("transform", `translate(540 354) scale(${Math.max(0.001, k).toFixed(4)}) translate(-540 -354)`); g.style.visibility = k > 0.2 ? "visible" : "hidden"; });
  }

  // Lega draw(t) alla timeline. Un setter viene chiamato anche quando il motore salta a un fotogramma senza eventi.
  function drive(id, dur, draw) {
    const s = { _t: 0, get t() { return this._t; }, set t(v) { this._t = v; draw(v); } };
    const tl = gsap.timeline({ paused: true });
    tl.fromTo(s, { t: 0 }, { t: dur, duration: dur, ease: "none" }, 0);
    draw(0);
    window.__timelines = window.__timelines || {};
    window.__timelines[id] = tl;
    return tl;
  }

  // Una scena ferma al suo primo fotogramma, da mostrare dentro un'altra composizione (l'iride dell'apertura).
  function mountStill(world, cfg) {
    const box = document.createElement("div"), svg = mk(box, "svg", { "data-stage": "" }), cam = mk(svg, "g", { "data-role": "cam" });
    while (world.firstChild) cam.appendChild(world.firstChild);
    const hold = mk(world, "g", {});
    const defs = [];
    const draw = mount(box, { ...cfg, in: { kind: "cut", d: 0 }, out: { kind: "cut", d: 0 } }, RECIPES[cfg.template]);
    draw(0);
    while (svg.firstChild) hold.appendChild(svg.firstChild);
    return (tf) => hold.setAttribute("transform", tf);
  }
  // Azioni predefinite dei modelli, senza effetti: bastano a riprodurre il primo fotogramma.
  const RECIPES = {
    "object-build": (c) => { const P = c.roles(/^part-\d+$/), first = Math.min(0.5, c.key); P.forEach((p, i) => c.act(p, `drop@${(first + ((c.key - first) * i) / Math.max(1, P.length - 1)).toFixed(3)}`)); },
    "problem-hit": (c) => c.act(c.role("threat"), "rise(260)@key"),
    "fix-snap": (c) => { const f = c.role("fix"); if (!f.querySelector("[data-act]")) c.act(f, "rise(420)@key"); },
    cutaway: (c) => c.roles(/^callout-\d+$/).forEach((g) => c.act(g, "pop@key")),
  };

  window.Otto = { mount, mountStill, drive, tag, FX, mk, rnd, gesture, plain, bounds, parsePath, writePath, timeOf, rigActs, NS, TAU, clamp, lerp, ease, norm, ribbon, sampleSpine, smoothPath, fmt, ottoRig };
})();
