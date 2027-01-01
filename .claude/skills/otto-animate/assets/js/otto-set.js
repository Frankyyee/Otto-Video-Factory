/* Il set: un teatro 3D disegnato come il cartone di Otto, dentro HyperFrames.
   Regola unica: ogni fotogramma dipende SOLO da t. Niente Math.random, Date, timer, stato che si accumula.
   I colori sono già quelli finali dello schermo (nessuna conversione): ciò che scrivi è ciò che vedi. */
import * as THREE from "./vendor/three.module.js";
export { THREE };
THREE.ColorManagement.enabled = false;

// ── tempo ───────────────────────────────────────────────────────────────────
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const rnd = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const E = {
  io: (k) => k * k * (3 - 2 * k),
  ioo: (k) => (k < 0.5 ? 8 * k ** 4 : 1 - 8 * (1 - k) ** 4),
  out: (k) => 1 - (1 - k) ** 4,
  in: (k) => k ** 3,
  lin: (k) => k,
  // molla in forma chiusa: arriva, supera di poco, si posa. Smorzamento 0.62: vivo ma non comico.
  spring: (k) => 1 - Math.exp(-6.2 * k) * (Math.cos(7.8 * k) + 0.79 * Math.sin(7.8 * k)) * (1 - k ** 6),
  // carica all'indietro prima di partire
  antic: (k) => (k < 0.22 ? -0.07 * Math.sin((k / 0.22) * Math.PI) : E.spring((k - 0.22) / 0.78)),
};
/** Traccia: valore iniziale, poi [istante di arrivo, valore, durata, curva]. L'arrivo è l'impatto, quindi si aggancia alla parola. */
export function track(v0, ...keys) {
  const K = keys.map(([at, v, d = 0.6, e = E.io]) => ({ a: at - d, d, v, e: typeof e === "string" ? E[e] : e })).sort((x, y) => x.a - y.a);
  return (t) => {
    let v = v0;
    for (const k of K) { if (t < k.a) break; v = lerp(v, k.v, t >= k.a + k.d ? 1 : k.e((t - k.a) / k.d)); }
    return v;
  };
}
/** Colpo che si spegne: 0 prima di at, 1 all'impatto, poi decade. */
export const hit = (t, at, decay = 0.5, rise = 0.05) => (t < at - rise ? 0 : t < at ? (t - at + rise) / rise : Math.exp(-(t - at) / decay * 3));

/** Tempi della voce: at("s05","rises") è l'istante in cui si sente quella parola. */
export function script(S) {
  const by = Object.fromEntries(S.units.map((u) => [u.id, u]));
  const n = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
  const at = (id, word, nth = 0) => {
    const hits = by[id].words.filter((w) => n(w.text) === n(word));
    if (!hits[nth]) throw new Error(`${id}: la parola "${word}" non è nel copione`);
    return hits[nth].start + 0.04;
  };
  return { by, at, start: (id) => by[id].start, end: (id) => by[id].end, key: (id) => at(id, by[id].key_word) };
}

// ── luce e materiali da cartone ─────────────────────────────────────────────
export const light = { // un'unica luce per tutto ciò che sta in scena: è questo che tiene insieme i pezzi
  uKey: { value: new THREE.Vector3(-0.45, 0.8, 0.55) }, uKeyCol: { value: new THREE.Color("#fff1d6") },
  uShade: { value: new THREE.Color("#8d7f92") }, uRim: { value: new THREE.Color("#ffe3b0") }, uRimAmt: { value: 0.5 },
  uAmb: { value: 1 },
};
const VERT = `
  attribute float aTop; attribute float aBot; attribute float aU; attribute float aHot;
  uniform float uOut; uniform float uPill; uniform float uPx;
  varying vec3 vN; varying vec3 vV; varying vec3 vP; varying float vU; varying float vHot; varying float vK;
  void main(){
    vec3 p = position; vec3 n = normal; vU = 0.; vHot = 0.; vK = 0.;
    #ifdef PILL
      vU = aU; vHot = aHot; p.y += position.y > 0. ? aTop : aBot; vK = clamp((p.y - aBot) / max(.001, aTop - aBot), 0., 1.);
    #endif
    #ifdef USE_INSTANCING
      p = (instanceMatrix * vec4(p, 1.)).xyz; n = mat3(instanceMatrix) * n;
    #endif
    vec4 w = modelMatrix * vec4(p, 1.); vec3 wn = normalize(mat3(modelMatrix) * n);
    vec4 mv = viewMatrix * w;
    if (uOut > 0.) { vec3 vn = normalize(mat3(viewMatrix) * wn); mv.xy += normalize(vn.xy + 1e-5) * uOut * uPx * -mv.z; mv.z -= .02; }
    vN = wn; vP = w.xyz; vV = normalize(cameraPosition - w.xyz);
    gl_Position = projectionMatrix * mv;
  }`;
const FRAG = `
  uniform vec3 uCol, uCol2, uKeyCol, uShade, uRim, uKey, uEmi, uSpecCol; uniform float uRimAmt, uSpec, uEmiAmt, uAlpha, uGradA, uGradB, uSoft, uAmb, uWood, uHatch;
  varying vec3 vN; varying vec3 vV; varying vec3 vP;
  float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
  void main(){
    vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n;
    float d = dot(n, normalize(uKey));
    float k = smoothstep(-uSoft, uSoft, d - .08) * .62 + smoothstep(.45 - uSoft, .45 + uSoft, d) * .38; // due ombre morbide, una luce
    vec3 c = mix(uCol, uCol2, smoothstep(uGradA, uGradB, vP.y));
    if (uWood > 0.) { float g = sin(vP.y * 9. + sin(vP.x * 1.1) * 2.4 + sin(vP.x * 3.7 + vP.y * 2.) * .5); c *= 1. - uWood * smoothstep(.72, .95, g); }
    vec3 lit = c * mix(uShade, uKeyCol, k) * uAmb;
    vec3 r = reflect(-normalize(uKey), n); float s = pow(max(dot(r, vV), 0.), 28.);
    lit = mix(lit, uSpecCol, smoothstep(.28, .5, s) * uSpec);
    float f = pow(1. - max(dot(n, vV), 0.), 2.6);
    lit += uRim * smoothstep(.35, .8, f) * uRimAmt * (1. - .9 * smoothstep(.7, .95, n.y)) * (.35 + .65 * step(0., n.y + .35));
    lit = mix(lit, uEmi, uEmiAmt);
    gl_FragColor = vec4(lit, uAlpha);
  }`;
const px = { value: 1 }; // un pixel a distanza 1: lo spessore dei contorni non cambia con la camera
const LINE = "#2A1A17";
export function toon(o = {}) {
  const c = (v) => new THREE.Color(v);
  const m = new THREE.ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, transparent: (o.alpha ?? 1) < 1 || !!o.fade, side: o.side ?? THREE.FrontSide,
    uniforms: { ...light, uOut: { value: 0 }, uPx: px, uPill: { value: 0 }, uCol: { value: c(o.color ?? "#fff") }, uCol2: { value: c(o.color2 ?? o.color ?? "#fff") },
      uGradA: { value: o.grad?.[0] ?? -4 }, uGradB: { value: o.grad?.[1] ?? 6 }, uSpec: { value: o.spec ?? 0 }, uSpecCol: { value: c(o.specColor ?? "#fff8ea") },
      uEmi: { value: c(o.glow ?? "#fff3d0") }, uEmiAmt: { value: o.glowAmt ?? 0 }, uAlpha: { value: o.alpha ?? 1 }, uSoft: { value: o.soft ?? 0.16 }, uWood: { value: o.wood ?? 0 }, uHatch: { value: 0 } },
  });
  return m;
}
export function ink(width = 5, color = LINE, pill = false) {
  return new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: VERT, defines: pill ? { PILL: 1 } : {}, transparent: true,
    fragmentShader: "uniform vec3 uCol; uniform float uAlpha; void main(){ gl_FragColor = vec4(uCol, uAlpha); }",
    uniforms: { uOut: { value: width }, uPx: px, uPill: { value: 0 }, uCol: { value: new THREE.Color(color) }, uAlpha: { value: 1 } } });
}
/** Oggetto con contorno d'inchiostro. Restituisce un gruppo: .fill e .line si possono animare. */
export function solid(geo, mat, { line = 5, lineColor = LINE, pos, rot, scale } = {}) {
  const g = new THREE.Group(); g.fill = new THREE.Mesh(geo, mat); g.add(g.fill);
  if (line) { g.line = new THREE.Mesh(smoothNormals(geo), ink(line, lineColor)); g.line.renderOrder = -1; g.add(g.line); }
  if (pos) g.position.set(...pos); if (rot) g.rotation.set(...rot); if (scale) g.scale.set(...(Array.isArray(scale) ? scale : [scale, scale, scale]));
  g.alpha = (a) => { g.visible = a > 0.003; for (const m of [g.fill, g.line]) if (m) { m.material.transparent = true; m.material.uniforms.uAlpha.value = a; m.material.depthWrite = a > 0.5; } };
  return g;
}
/** Ai bordi vivi il contorno si spezzerebbe: le normali vengono fuse per posizione. */
export function smoothNormals(geo) {
  const g = geo.clone(), p = g.attributes.position, n = g.attributes.normal, map = new Map();
  const key = (i) => [p.getX(i), p.getY(i), p.getZ(i)].map((v) => v.toFixed(3)).join();
  for (let i = 0; i < p.count; i++) { const k = key(i), v = map.get(k) ?? map.set(k, new THREE.Vector3()).get(k); v.add(new THREE.Vector3(n.getX(i), n.getY(i), n.getZ(i))); }
  for (let i = 0; i < p.count; i++) { const v = map.get(key(i)).clone().normalize(); n.setXYZ(i, v.x, v.y, v.z); }
  return g;
}
/** Scatola con spigoli morbidi: nel cartone niente è tagliato col coltello. */
export function box(w, h, d, r = 0.12, seg = 4) {
  r = Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3);
  const g = new THREE.BoxGeometry(1, 1, 1, seg * 2 + 1, seg * 2 + 1, seg * 2 + 1), p = g.attributes.position, n = g.attributes.normal, H = [w / 2, h / 2, d / 2];
  const v = new THREE.Vector3(), q = new THREE.Vector3(), N = seg * 2 + 1;
  const remap = (u, half) => { const i = Math.round((u + 0.5) * N); return i <= seg ? -half + (i / seg) * r : half - ((N - i) / seg) * r; };
  for (let i = 0; i < p.count; i++) {
    v.set(remap(p.getX(i), H[0]), remap(p.getY(i), H[1]), remap(p.getZ(i), H[2]));
    q.set(clamp(v.x, -H[0] + r, H[0] - r), clamp(v.y, -H[1] + r, H[1] - r), clamp(v.z, -H[2] + r, H[2] - r));
    v.sub(q); if (v.lengthSq() > 1e-9) v.normalize(); else v.set(n.getX(i), n.getY(i), n.getZ(i));
    n.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, q.x + v.x * r, q.y + v.y * r, q.z + v.z * r);
  }
  return g;
}

// ── superfici che si piegano ────────────────────────────────────────────────
/** Lastra 2D tra due curve top(x) e bottom(x), con contorno. Per materassi in sezione, coperte, liquidi, aria. */
export function sheet({ n = 80, z = 0, depth = 0, line = 0.045, frag, uniforms = {}, blending, transparent = true, order = 0, lineColor = LINE }) {
  const mk = (rows) => {
    const g = new THREE.BufferGeometry(), idx = [];
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array((n + 1) * rows * 3), 3));
    g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array((n + 1) * rows * 2), 2));
    for (let r = 0; r < rows - 1; r++) for (let i = 0; i < n; i++) { const a = r * (n + 1) + i, b = a + n + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    g.setIndex(idx); return g;
  };
  const G = new THREE.Group(), face = mk(2), rim = line ? mk(2) : null, lid = depth ? mk(2) : null;
  const U = { ...light, uT: { value: 0 }, uAlpha: { value: 1 }, uLid: { value: 0 }, uSpan: { value: new THREE.Vector2(0, 1) }, ...uniforms };
  const V = "varying vec2 vUv; varying vec3 vP; void main(){ vUv = uv; vP = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*viewMatrix*vec4(vP,1.); }";
  const F = "uniform float uT,uAlpha,uLid,uAmb; uniform vec2 uSpan; uniform vec3 uKeyCol,uShade; varying vec2 vUv; varying vec3 vP;\n" + frag;
  const m = new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: F, uniforms: U, transparent, side: THREE.DoubleSide, blending: blending ?? THREE.NormalBlending, depthWrite: !blending });
  if (rim) { G.rim = new THREE.Mesh(rim, new THREE.MeshBasicMaterial({ color: lineColor, side: THREE.DoubleSide, transparent: true })); G.rim.renderOrder = order; G.add(G.rim); }
  if (lid) { const lm = m.clone(); lm.uniforms = { ...U, uLid: { value: 1 } }; G.lid = new THREE.Mesh(lid, lm); G.lid.renderOrder = order; G.add(G.lid); }
  G.face = new THREE.Mesh(face, m); G.face.renderOrder = order + 1; G.add(G.face); G.u = U;
  for (const c of G.children) c.frustumCulled = false;
  G.set = (x0, x1, top, bottom, t = 0, alpha = 1) => {
    G.visible = alpha > 0.003 && x1 - x0 > 1e-3; if (!G.visible) return;
    U.uT.value = t; U.uAlpha.value = alpha; U.uSpan.value.set(x0, x1); if (G.rim) G.rim.material.opacity = alpha;
    const P = face.attributes.position, Q = face.attributes.uv, R = rim?.attributes.position, L = lid?.attributes.position, LU = lid?.attributes.uv;
    for (let i = 0; i <= n; i++) {
      const u = i / n, x = lerp(x0, x1, u), a = top(x, u), b = bottom(x, u);
      P.setXYZ(i, x, b, z); P.setXYZ(i + n + 1, x, a, z); Q.setXY(i, u, 0); Q.setXY(i + n + 1, u, 1);
      if (R) { const e = i === 0 ? -line : i === n ? line : 0; R.setXYZ(i, x + e, b - line, z - 0.012); R.setXYZ(i + n + 1, x + e, a + line, z - 0.012); }
      if (L) { L.setXYZ(i, x, a, z); L.setXYZ(i + n + 1, x, a, z - depth); LU.setXY(i, u, 0); LU.setXY(i + n + 1, u, 1); }
    }
    for (const g of [face, rim, lid]) if (g) { g.attributes.position.needsUpdate = true; g.attributes.uv.needsUpdate = true; }
  };
  return G;
}

// ── immagini approvate, ritagliate e animate come marionette ────────────────
/** Un ritaglio su una griglia. warp(x,y,out) sposta ogni punto: x,y in pixel dell'immagine, origine in alto a sinistra. */
export function cutout(tex, { width, cols = 44, rows = 60, anchor = [0.5, 1], order = 5 }) {
  const w = tex.image.width, h = tex.image.height, s = width / w, g = new THREE.PlaneGeometry(1, 1, cols, rows), uv = g.attributes.uv, p = g.attributes.position;
  const m = new THREE.ShaderMaterial({
    transparent: true, side: THREE.DoubleSide, depthWrite: false,
    uniforms: { map: { value: tex }, uTint: { value: new THREE.Color("#fff") }, uAdd: { value: new THREE.Color("#000") }, uAlpha: { value: 1 }, uFade: { value: new THREE.Vector2(-9, -8) },
      uL: { value: new THREE.Color("#000") }, uR: { value: new THREE.Color("#000") }, uSpot: { value: new THREE.Vector4(0, 0, 0.2, 0) }, uSpotCol: { value: new THREE.Color("#ffb45a") }, uFlat: { value: 0 }, uFlatCol: { value: new THREE.Color("#fff3d0") } },
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }",
    fragmentShader: `uniform sampler2D map; uniform vec3 uTint,uAdd,uL,uR,uSpotCol,uFlatCol; uniform float uAlpha,uFlat; uniform vec2 uFade; uniform vec4 uSpot; varying vec2 vUv;
      void main(){ vec4 c = texture2D(map, vUv); vec3 k = c.rgb*uTint + uAdd + uL*smoothstep(.55,.0,vUv.x)*c.rgb + uR*smoothstep(.5,1.,vUv.x)*c.rgb;
        float d = length((vUv-uSpot.xy)*vec2(1.,${(h / w).toFixed(4)})); k += uSpotCol*uSpot.w*exp(-d*d/(uSpot.z*uSpot.z));
        k = mix(k, uFlatCol, uFlat); gl_FragColor = vec4(k, c.a*uAlpha*smoothstep(uFade.x,uFade.y,vUv.y)); }`,
  });
  const M = new THREE.Mesh(g, m); M.frustumCulled = false; M.renderOrder = order; M.u = m.uniforms; M.px = s;
  const o = [0, 0], base = []; for (let i = 0; i < p.count; i++) base.push([uv.getX(i) * w, (1 - uv.getY(i)) * h]);
  M.warp = (fn) => { for (let i = 0; i < p.count; i++) { const [x, y] = base[i]; o[0] = x; o[1] = y; fn?.(x, y, o); p.setXYZ(i, (o[0] - anchor[0] * w) * s, (anchor[1] * h - o[1]) * s, 0); } p.needsUpdate = true; };
  M.warp(null); return M;
}
/** Perni: ognuno ruota/scala/sposta ciò che gli sta vicino, con influenza che sfuma. follow = quanto la punta arriva in ritardo. */
export function pins(list) {
  return (x, y, o) => {
    for (const p of list) {
      const k = p.mask ? p.mask(x, y) : Math.exp(-(((x - p.x) / p.rx) ** 2 + ((y - p.y) / (p.ry ?? p.rx)) ** 2));
      if (k < 0.004) continue;
      const cx = p.px ?? p.x, cy = p.py ?? p.y, a = (p.rot ?? 0) * k, c = Math.cos(a), s = Math.sin(a), sx = 1 + ((p.sx ?? 1) - 1) * k, sy = 1 + ((p.sy ?? 1) - 1) * k;
      const dx = (o[0] - cx) * sx, dy = (o[1] - cy) * sy; o[0] = cx + dx * c - dy * s + (p.dx ?? 0) * k; o[1] = cy + dx * s + dy * c + (p.dy ?? 0) * k;
    }
  };
}

// ── luce che si vede ────────────────────────────────────────────────────────
const radial = (() => { let t; return () => t ?? (t = canvasTex(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); [[0, 1], [0.12, 0.82], [0.3, 0.42], [0.6, 0.1], [1, 0]].forEach(([p, a]) => r.addColorStop(p, `rgba(255,255,255,${a})`)); g.fillStyle = r; g.fillRect(0, 0, 256, 256); })); })();
export function canvasTex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; return t; }
export function glow(color = "#ffd58a", size = 2, { add = true, order = 20, sy = 1 } = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: radial(), color, transparent: true, depthWrite: false, depthTest: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending }));
  m.scale.set(size, size * sy, 1); m.renderOrder = order; m.set = (a, s) => { m.visible = a > 0.004; m.material.opacity = a; if (s) m.scale.set(s, s * sy, 1); }; return m;
}
export const shadow = (w, h, a = 0.4, color = "#1b1418") => { const m = glow(color, w, { add: false, order: 1, sy: h / w }); m.material.opacity = a; m.material.depthTest = true; return m; };
/** Fascio di luce: trapezio additivo che sfuma. */
export function beam(x0, w0, x1, w1, y0, y1, color, order = 3) {
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array([x0 - w0, y0, 0, x0 + w0, y0, 0, x1 - w1, y1, 0, x1 + w1, y1, 0]), 3)); g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), 2)); g.setIndex([0, 2, 1, 1, 2, 3]);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color(color) }, a: { value: 0.3 } },
    vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "uniform vec3 c; uniform float a; varying vec2 v; void main(){ gl_FragColor=vec4(c, a*smoothstep(0.,.3,v.x)*smoothstep(1.,.7,v.x)*(1.-v.y)*(1.-v.y)); }" }));
  m.renderOrder = order; m.set = (a) => { m.material.uniforms.a.value = a; m.visible = a > 0.003; }; return m;
}
/** Pulviscolo o scintille: posizioni calcolate da t. fn(i,t) -> [x,y,z,dimensione,opacità] */
export function motes(n, color, fn, { add = true, order = 22 } = {}) {
  const g = new THREE.PlaneGeometry(1, 1), m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { map: { value: radial() }, c: { value: new THREE.Color(color) } },
    vertexShader: "attribute float aA; varying float vA; varying vec2 v; void main(){ v=uv; vA=aA; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}", fragmentShader: "uniform sampler2D map; uniform vec3 c; varying float vA; varying vec2 v; void main(){ gl_FragColor=vec4(c, texture2D(map,v).a*vA); }" }), n);
  const A = new THREE.InstancedBufferAttribute(new Float32Array(n), 1); g.setAttribute("aA", A); m.frustumCulled = false; m.renderOrder = order; const M = new THREE.Matrix4();
  m.draw = (t) => { for (let i = 0; i < n; i++) { const [x, y, z, s, a] = fn(i, t); M.makeScale(s, s, 1).setPosition(x, y, z); m.setMatrixAt(i, M); A.setX(i, a); } m.instanceMatrix.needsUpdate = true; A.needsUpdate = true; };
  return m;
}
/** Fondale dipinto. w: larghezza in unità; u.blur 0-6 sfoca ciò che sta lontano, così stacca il primo piano. */
export function plate(tex, w, { z = -20, y = 0, order = -100 } = {}) {
  // la sfocatura si calcola una volta sola, al caricamento: farla a ogni fotogramma costa quasi un secondo
  const im = tex.image, sw = 640, soft = canvasTex(sw, Math.round((sw * im.height) / im.width), (c, a, b) => { c.filter = `blur(${(9 * sw) / 1500}px)`; c.drawImage(im, -6, -6, a + 12, b + 12); }); soft.wrapS = soft.wrapT = THREE.MirroredRepeatWrapping; soft.generateMipmaps = false; soft.minFilter = THREE.LinearFilter;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.6, (w * 1.6 * tex.image.height) / tex.image.width), new THREE.ShaderMaterial({ depthWrite: false, depthTest: false, uniforms: { map: { value: tex }, soft: { value: soft }, sat: { value: 1 }, tint: { value: new THREE.Color("#fff") }, blur: { value: 0 }, px: { value: new THREE.Vector2(1 / tex.image.width, 1 / tex.image.height) } },
    vertexShader: "varying vec2 v; void main(){ v=(uv-.5)*1.6+.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", // oltre i bordi il fondale si specchia: la camera non trova mai il vuoto
    fragmentShader: `uniform sampler2D map; uniform vec3 tint; uniform sampler2D soft; uniform float blur,sat; uniform vec2 px; varying vec2 v; void main(){ vec3 c=vec3(0.); c=blur<.05?texture2D(map,v).rgb:blur>5.95?texture2D(soft,v).rgb:mix(texture2D(map,v).rgb,texture2D(soft,v).rgb,min(1.,blur/6.)); c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,sat); gl_FragColor=vec4(c*tint,1.); }` }));
  tex.wrapS = tex.wrapT = THREE.MirroredRepeatWrapping; tex.needsUpdate = true; m.position.set(0, y, z); m.renderOrder = order; m.u = m.material.uniforms; return m;
}

// ── film: inquadrature, transizioni, camera ─────────────────────────────────
const MIX = `
  uniform sampler2D A,B; uniform float k,asp,soft; uniform vec2 o; uniform int kind; uniform vec3 gold; varying vec2 v;
  vec3 smear(sampler2D m, vec2 u, vec2 d){ vec3 c=vec3(0.); for(int i=0;i<14;i++) c+=texture2D(m, clamp(u+d*(float(i)/13.-.5),0.,1.)).rgb; return c/14.; }
  void main(){
    vec2 q=vec2((v.x-o.x),(v.y-o.y)*asp); float r=length(q); vec3 c;
    if(kind==0){ // iride: si apre dal punto d'interesse, con orlo d'oro disegnato
      float a=atan(q.y,q.x); float R=k*k*2.35*(1.+.012*sin(a*7.)); float w=.012+.03*k; vec2 l=v+normalize(q+1e-5)*vec2(1.,1./asp)*.03*smoothstep(R,R+.25,r)*(1.-k);
      vec3 a0=texture2D(A,l).rgb; a0*=1.-.35*smoothstep(R+.3,R,r); vec3 b0=texture2D(B,v+(v-o)*-.10*(1.-k)).rgb; c=mix(b0,a0,smoothstep(R-.002,R+.002,r)); float e=smoothstep(w,0.,abs(r-R-w)); c=mix(c,gold,step(abs(r-R-w*.5),w*.5)*(1.-k*.4)); c+=gold*.35*exp(-abs(r-R)*16.)*(1.-k);
    } else if(kind==1||kind==2||kind==5||kind==6){ // spinta con scia: 1 la camera va a destra, 5 a sinistra, 2 sale, 6 cade
      float e=k<.5?16.*k*k*k*k*k:1.-pow(-2.*k+2.,5.)/2.; float s=sin(k*3.14159); vec2 d=kind==1?vec2(1.,0.):kind==5?vec2(-1.,0.):kind==2?vec2(0.,1.):vec2(0.,-1.); vec2 u=v+d*e; vec2 bl=d*.16*s*s; float pos=kind==1?u.x:kind==5?1.-u.x:kind==2?u.y:1.-u.y, w=soft*s; if(w<.002) c=pos<1.?smear(A,u,bl):smear(B,u-d,bl); else { float m=smoothstep(1.-w,1.+w,pos); c=mix(m<1.?smear(A,u,bl):vec3(0.),m>0.?smear(B,u-d,bl):vec3(0.),m); } // soft: i due mondi si fondono nella scia, senza riga
    } else if(kind==3){ // la luce attraversa e lascia il nuovo mondo
      float y=v.y+.10*sin(v.x*5.+1.)-.0; float R=k*1.5-.2; float m=smoothstep(R-.16,R+.01,y); c=mix(texture2D(B,v).rgb,texture2D(A,v).rgb,m); c+=gold*.55*exp(-pow((y-R+.05)*9.,2.))*sin(clamp(k,0.,1.)*3.14159);
    } else if(kind==7){ // tuffo: si entra nel punto d'interesse e il mondo nuovo viene incontro da lì dentro
      float a=k*k, za=mix(1.,.10,a), zb=mix(1.9,1.,1.-pow(1.-k,3.)), s=sin(k*3.14159); vec3 x=vec3(0.), y=vec3(0.); for(int i=0;i<12;i++){ float j=1.+(float(i)/11.-.5)*.34*s; x+=texture2D(A,clamp(o+(v-o)*za*j,0.,1.)).rgb; vec2 h=vec2(.5)+(v-.5)*zb*j; h=1.-abs(1.-mod(h,2.)); y+=texture2D(B,h).rgb; } x/=12.; y/=12.; float R=smoothstep(.30,.95,k)*1.6; c=mix(y,x,smoothstep(R-.45,R+.02,r+.0)*step(k,.999)); 
    } else { c=mix(texture2D(A,v).rgb,texture2D(B,v).rgb,k*k*(3.-2.*k)); }
    gl_FragColor=vec4(c,1.);
  }`;
const KIND = { iris: 0, left: 1, up: 2, light: 3, blend: 4, right: 5, down: 6, zoom: 7 };
/** def: { shots:[{from,scene,draw(t),cam(t)}], cuts:[{at,d,kind,origin(t)}] } */
export function makeFilm(canvas, W, H, def, { samples = 4 } = {}) {
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
  R.outputColorSpace = THREE.LinearSRGBColorSpace; R.setPixelRatio(1); R.setSize(W, H, false); R.autoClear = true;
  const cam = new THREE.PerspectiveCamera((2 * Math.atan(9.6 / 30) * 180) / Math.PI, W / H, 1, 200), rt = () => new THREE.WebGLRenderTarget(W, H, { samples });
  let A, B; const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: { A: { value: null }, B: { value: null }, k: { value: 0 }, soft: { value: 0 }, asp: { value: H / W }, o: { value: new THREE.Vector2(0.5, 0.5) }, kind: { value: 0 }, gold: { value: new THREE.Color("#F2C766") } }, vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: MIX }));
  const flat = new THREE.Scene(); flat.add(quad); const oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), v3 = new THREE.Vector3();
  px.value = (2 * Math.tan((cam.fov * Math.PI) / 360)) / 1920;
  const shotAt = (t) => { let s = def.shots[0]; for (const x of def.shots) if (t >= x.from - 1e-6) s = x; return s; };
  function aim(s, t) { // [x, y, zoom, inclinazione, giro]: il centro inquadrato. zoom 1 = 19,2 unità di altezza
    const [x, y, z = 1, tilt = 0, pan = 0, roll = 0] = s.cam(t), D = 30 / z, a = (tilt * Math.PI) / 180, b = (pan * Math.PI) / 180;
    // respiro della camera, appena percettibile: la scena non è mai congelata
    const hx = 0.035 * Math.sin(t * 0.83 + 1) + 0.02 * Math.sin(t * 1.71), hy = 0.03 * Math.sin(t * 0.67) + 0.018 * Math.sin(t * 1.37 + 2);
    cam.position.set(x + hx + D * Math.sin(b) * Math.cos(a), y + hy + D * Math.sin(a), D * Math.cos(b) * Math.cos(a)); cam.lookAt(x + hx * 0.4, y + hy * 0.4, 0); cam.rotateZ((roll * Math.PI) / 180); cam.updateMatrixWorld();
  }
  function one(s, t, target) { aim(s, t); s.draw(t, cam); R.setRenderTarget(target); R.render(s.scene, cam); }
  return { R, cam, draw(t) {
    const c = def.cuts.find((c) => t >= c.at - c.d * (c.pre ?? 0.5) && t < c.at + c.d * (1 - (c.pre ?? 0.5)));
    if (!c) { one(shotAt(t), t, null); return; }
    const a = shotAt(c.at - 0.01), b = shotAt(c.at + 0.001); A ??= rt(); B ??= rt();
    let o = [0.5, 0.5]; if (c.origin) { aim(a, t); v3.set(...c.origin).project(cam); o = [v3.x / 2 + 0.5, v3.y / 2 + 0.5]; }
    one(a, t, A); one(b, t, B); const u = quad.material.uniforms; u.A.value = A.texture; u.B.value = B.texture; u.k.value = clamp((t - (c.at - c.d * (c.pre ?? 0.5))) / c.d); u.o.value.set(...o); u.kind.value = KIND[c.kind]; u.soft.value = c.soft ?? 0;
    R.setRenderTarget(null); R.render(flat, oc);
  } };
}
export async function textures(map) {
  const L = new THREE.TextureLoader(), out = {};
  await Promise.all(Object.entries(map).map(async ([k, u]) => { const t = await L.loadAsync(u); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 1; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; out[k] = t; }));
  return out;
}
