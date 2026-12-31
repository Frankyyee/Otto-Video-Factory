/* bed-2050: un solo letto che cambia davanti a noi. Tutto si aggancia alle parole con at("scena","parola"). */
import { THREE, track, hit, script, light, toon, ink, solid, box, sheet, cutout, pins, glow, motes, shadow, rnd, smooth, lerp, clamp, E } from "./assets/js/otto-set.js";
import { makeMuseum, LIGHT as MUSEUM, FLOOR, images as museumImages } from "./sets/museum.js";
import { makeBedroom, LIGHT as BEDROOM } from "./sets/bedroom.js";
export const images = { ...museumImages, sleeper: "film/sleeper.webp" };
export const data = { body: "film/sleeper.json" };

const SC = 0.004574, CX = 1015, TOP = -0.62; // scala della dormiente, centro, piano del materasso
const table = (pts) => (x) => { if (x <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [a, p] = pts[i - 1], [b, q] = pts[i]; return lerp(p, q, smooth(a, b, x)); } return pts.at(-1)[1]; };
const bell = (x, c, w) => Math.exp(-(((x - c) / w) ** 2));
const FLAT = table([[-4.3, 0.74], [-3.7, 0.7], [-3.0, 0.34], [-2.2, 0], [-1.5, 0.1], [-0.6, 0.27], [0.3, 0.17], [1.25, 0], [2.3, 0.04], [3.3, 0.05], [3.75, 0], [4.3, 0]]);

export default function film({ T, D, S }) {
  const { at, start, end, key } = script(S), B = D.body;
  const px = B.x, edge = (arr) => (x) => { const u = x / SC + CX, i = clamp((u - px[0]) / 20, 0, px.length - 1.001), k = Math.floor(i); return lerp(arr[k], arr[k + 1], i - k); };
  const soft = (f) => (x) => (f(x - 0.12) + 2 * f(x) + f(x + 0.12)) / 4;
  const bot = soft(edge(B.bottom)), top = soft(edge(B.top)); // contorni veri della figura, in pixel
  const natural = (x) => -(bot(x) - 450) * SC;               // la sua forma a onda, quella del letto del 2050

  // ── tempi della storia ────────────────────────────────────────────────────
  const H = start("s01"), CLOSE = start("closing"), J = start("s06");
  const w = {
    build: track(0, [at("s01", "bed"), 1, 1.0, E.lin]), lie: () => 1, quilt: track(0, [at("s01", "every"), 1, 0.8, E.out]), bare: track(0, [at("s02", "flat"), 1, 0.7, E.antic], [at("s10", "climbs") + 0.6, 0, 1.4, E.io]),
    xray: track(0, [at("s02", "flat"), 1, 0.45], [at("s03", "melts") + 0.6, 0.0, 0.8]), sink: track(0, [at("s02", "sink"), 1, 0.42, E.spring], [at("s03", "melts") + 0.5, 0.62, 0.9]), waist: track(0, [at("s02", "hangs"), 1, 0.45, E.spring], [at("s03", "melts") + 0.7, 0, 1.0]),
    foam: track(0, [at("s03", "around") + 0.25, 1, at("s03", "around") + 0.25 - at("s03", "pour"), E.io]), deep: track(0, [at("s04", "way") + 0.1, 0.62, 1.2, E.io], [at("s04", "back"), 1, 1.3, E.io], [at("s05", "rises") + 0.5, 0, 0.8]),
    cut: track(0, [at("s05", "columns") + 0.35, 1, 1.25, E.lin]), rise: track(0, [at("s05", "alone") + 0.25, 1, 1.5, E.lin]),
    turn: track(0, [at("s07", "turn") + 0.25, 1, 0.85, E.ioo]), learn: track(0, [at("s08", "bones"), 1, 0.75, E.io]), move: track(0, [at("s08", "before") + 0.35, 1, 1.25, E.io]),
    // si rigira tutta la notte: quattro volte, ognuna su una parola, mentre le colonne restano ferme
    side: track(0, [at("s07", "turn") + 0.25, 1, 0.85, E.ioo], [at("s07", "night") + 0.12, -0.1, 0.6, E.ioo], [at("s07", "columns") + 0.15, 1.1, 0.62, E.ioo], [at("s07", "still") + 0.1, 0.15, 0.6, E.ioo]),
    pearl: track(0, [at("s08", "bones") + 0.5, 1, 1.1]), heat: track(0, [at("s09", "close") + 0.1, 0.4, 0.6], [at("s09", "heat") + 0.15, 1, 0.8, E.io], [at("s10", "climbs") + 0.5, 0, 1.5]),
    open: track(0, [at("s10", "open"), 1, 0.55, E.antic]), air: track(0, [at("s10", "climbs"), 1, 1.4], [at("s11", "feet") + 0.6, 0.55, 1.2]),
    cold: track(0, [at("s11", "cold"), 1, 0.7, E.out], [at("s12", "there") + 0.15, 0, 0.9]), pull: track(0, [at("s11", "feet"), 1, 0.7, E.antic]), warm: track(0, [at("s12", "there"), 1, 0.7, E.out]),
    chill: track(0, [at("s11", "awake") + 0.1, 1, 1.25, E.io], [at("s12", "warmth"), 0, 0.6]), slip: track(0, [at("s13", "away") + 0.35, 1, 1.35, E.in]), base: track(0, [at("s13", "away") + 0.55, 1, 1.25, E.in]), wave: track(1, [at("s01", "bed") + 0.28, 0, 0.42, E.in], [at("s13", "away") + 0.5, 1, 1.6, E.io]), ring: track(0, [end("s13") - 0.05, 1, 0.9]),
    gone: track(0, [at("closing", "itself") + 0.2, 1, 1.3, E.io]),
  };
  const BUILT = { build: 1, lie: 1, quilt: 1 };
  /** Stato del letto in un istante. In apertura il letto è già quello del 2050. */
  const state = (t) => {
    if (t < H - 1e-4 && !state.next) return { ...Object.fromEntries(Object.keys(w).map((k) => [k, 0])), ...BUILT, foam: 1, cut: 1, rise: 1, learn: 0.45 + 0.55 * smooth(at("hook", "bones") - 0.6, at("hook", "bones"), t), move: 1, turn: 0, pearl: 1, open: 1, air: 0.75, warm: 1, slip: 1, base: 1, wave: 1, ring: 1, pull: 1, hook: 1 };
    return Object.fromEntries(Object.entries(w).map(([k, f]) => [k, f(t)]));
  };

  // ── il letto ──────────────────────────────────────────────────────────────
  const bed = new THREE.Group(), X0 = -4.5, X1 = 4.55, N = 30, step = (X1 - X0 - 0.3) / (N - 1), xi = (i) => X0 + 0.15 + i * step;
  const frame = new THREE.Group(); bed.add(frame);
  const wood = () => toon({ color: "#6b3d2f", color2: "#a9633f", grad: [-3, -0.9], wood: 0.12, spec: 0.25 });
  const rail = solid(box(9.6, 0.62, 2.9, 0.16), wood(), { pos: [0, -1.98, -0.35] }), head = solid(box(0.42, 3.3, 3.0, 0.2), wood(), { pos: [-4.92, -1.05, -0.35] }), foot = solid(box(0.36, 1.35, 3.0, 0.17), wood(), { pos: [4.92, -1.75, -0.35] });
  const legs = [-4.3, 4.3].map((x) => solid(new THREE.CylinderGeometry(0.17, 0.11, 0.95, 18), wood(), { pos: [x, -2.72, 0.7] }));
  frame.add(rail, head, foot, ...legs);
  const under = shadow(12.5, 1.7, 0.6, "#140c14"); under.position.set(0, FLOOR + 0.12, -0.6); bed.add(under);

  // materasso in sezione: tessuto trapuntato fuori, molle vere dentro
  const mattress = sheet({ n: 90, z: 0.92, depth: 2.4, order: -2, uniforms: { uX: { value: 0 } }, frag: `uniform float uX; void main(){
    vec3 c = mix(vec3(.80,.83,.90), vec3(.97,.96,.94), smoothstep(.0,.85,vUv.y)); float q = abs(fract(vP.x*1.35)-.5); float dip = smoothstep(.12,.0,q)*(1.-uLid); c *= 1.-.13*dip;
    float seam = smoothstep(.035,.0,abs(vUv.y-.16))+smoothstep(.035,.0,abs(vUv.y-.84)); c = mix(c, vec3(.42,.52,.68), seam*.75*(1.-uLid));
    if(uLid>.5) c = mix(vec3(.90,.90,.93), vec3(.66,.70,.80), vUv.y);
    c *= mix(uShade, uKeyCol, uLid>.5?.95:.70)*uAmb*1.05; float a = mix(1., uLid>.5?.35:.16, uX); gl_FragColor = vec4(c, a*uAlpha); }` });
  mattress.children.forEach((m) => (m.material.depthWrite = false)); bed.add(mattress);
  const coilGeo = (() => { class C extends THREE.Curve { getPoint(u, v = new THREE.Vector3()) { const a = u * Math.PI * 2 * 5, r = 0.2 * (0.82 + 0.18 * Math.cos((u - 0.5) * 6)); return v.set(Math.cos(a) * r, u, Math.sin(a) * r); } } return new THREE.TubeGeometry(new C(), 120, 0.032, 7); })();
  const coils = Array.from({ length: 17 }, (_, i) => { const c = solid(coilGeo, toon({ color: "#8fa0b4", color2: "#d9e2ea", grad: [-1.6, -0.6], spec: 1 }), { line: 2.5 }); c.x = lerp(-4.15, 4.15, i / 16); c.position.set(c.x, -1.62, 0.55); bed.add(c); return c; });
  const pillow = solid(box(1.9, 0.72, 2.0, 0.34, 7), toon({ color: "#c7d3e6", color2: "#fdfaf2", grad: [-0.9, 0.4] }), { line: 5 }); bed.add(pillow);

  // schiuma: si versa, avvolge, cede
  const foam = sheet({ n: 110, z: 0.94, depth: 2.2, order: 1, frag: `float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);} void main(){
    vec3 c = mix(vec3(.93,.72,.50), vec3(1.,.90,.72), smoothstep(0.,1.,vUv.y)); vec2 g = vP.xy*vec2(5.2,6.5); vec2 id=floor(g); vec2 f=fract(g)-.5; f += (vec2(h(id),h(id+7.))-.5)*.55; float r=.10+.13*h(id+3.); float d=length(f);
    c = mix(c, vec3(.83,.58,.38), (smoothstep(r,r-.05,d))*.55*(1.-uLid)); c += .10*smoothstep(r+.02,r-.02,length(f+vec2(.05,-.05)))*(1.-uLid); c = mix(c, vec3(1.,.86,.52), smoothstep(.90,1.,vUv.y)*.8);
    if(uLid>.5) c = mix(vec3(1.,.92,.78), vec3(.86,.72,.60), vUv.y); c *= mix(uShade,uKeyCol,.86)*uAmb*1.06; gl_FragColor=vec4(c,uAlpha); }` });
  bed.add(foam);

  // colonne: capsule, ognuna con la sua altezza. Da schiuma a perla luminosa
  const rows = [[-0.62, 4, 0.9], [0.62, 12, 1]], cap = new THREE.CapsuleGeometry(1, 0.0001, 10, 20); cap.scale(1, 1, 1);
  const PV = `attribute float aTop,aBot,aU,aR,aGlow; uniform float uOut,uPx; varying vec3 vN,vV; varying float vU,vY,vTop,vBot,vG,vW;
    void main(){ vec3 p=position*aR; vN=normal; p.y += position.y>=0. ? aTop-aR : aBot+aR; vU=aU; vG=aGlow; vTop=aTop; vBot=aBot; vec4 w=modelMatrix*instanceMatrix*vec4(p,1.); vY=w.y; vW=w.x; vV=normalize(cameraPosition-w.xyz); vec4 mv=viewMatrix*w; if(uOut>0.){ mv.xy+=normalize(normal.xy+1e-5)*uOut*uPx*-mv.z; mv.z-=.03; } gl_Position=projectionMatrix*mv; }`;
  const PF = `uniform vec3 uKeyCol,uShade; uniform float uAmb,uPearl,uDim,uT,uA; varying vec3 vN,vV; varying float vU,vY,vTop,vBot,vG,vW;
    void main(){ vec3 n=normalize(vN); float k=smoothstep(-.35,.75,dot(n,normalize(vec3(-.5,.45,.7)))); float rim=pow(1.-max(dot(n,vV),0.),1.7);
      vec3 foam=mix(vec3(.90,.68,.47),vec3(1.,.91,.76),k)*mix(uShade,uKeyCol,.85)*uAmb*1.06;
      vec3 cool=vec3(.36,.62,1.), hot=vec3(1.,.70,.28); float u=clamp(vU,0.,1.); vec3 tint=mix(cool,hot,smoothstep(.22,.62,u)); float band=vTop-.52; float fromBand=abs(vY-band);
      vec3 pearl=mix(vec3(1.,.985,.95),tint,clamp(.20+.75*rim+.42*smoothstep(.15,1.0,fromBand),0.,.92)); pearl+=vec3(1.,.95,.82)*exp(-fromBand*5.5)*.28; pearl=mix(pearl,tint*1.1,vG*.38*(.4+.6*rim)); pearl+=tint*vG*.16; pearl*=.90+.16*k; pearl+=.35*smoothstep(.90,.97,dot(n,normalize(vec3(-.55,.35,.75))));
      vec3 c=mix(foam,pearl,uPearl); float g=smoothstep(.062,.05,fromBand)*uPearl; vec3 gold=mix(vec3(.52,.32,.10),vec3(1.,.86,.50),smoothstep(-.6,.7,n.x*-1.+.25*sin(vY*60.))); c=mix(c,gold,g); c*=uDim; gl_FragColor=vec4(c,uA*(uA<.99?smoothstep(-5.4,-3.6,vY)*.0+1.:1.)); }`;
  const pearlU = { ...light, uOut: { value: 0 }, uPx: { value: (2 * 0.32) / 1920 }, uPearl: { value: 0 }, uA: { value: 1 }, uT: { value: 0 } };
  const lineW = { value: 3.6 };
  const pills = rows.map(([z, order, dim]) => {
    const g = cap.clone(), attr = {}; for (const k of ["aTop", "aBot", "aU", "aR", "aGlow"]) g.setAttribute(k, (attr[k] = new THREE.InstancedBufferAttribute(new Float32Array(N), 1)));
    const m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, uniforms: { ...pearlU, uDim: { value: dim } }, transparent: true }), N);
    const l = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, vertexShader: PV, fragmentShader: "uniform float uPearl; varying float vU; void main(){ gl_FragColor=vec4(mix(vec3(.165,.10,.09),mix(vec3(.16,.30,.62),vec3(.62,.36,.12),smoothstep(.22,.62,vU)),uPearl),1.); }", uniforms: { ...pearlU, uOut: lineW } }), N);
    m.frustumCulled = l.frustumCulled = false; m.renderOrder = order + 0.2; l.renderOrder = order; m.attr = attr; m.line = l; m.z = z; bed.add(l, m); return m;
  });
  // lo stesso letto capovolto nel pavimento lucido
  const glass = new THREE.InstancedMesh(pills[1].geometry, new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, transparent: true, depthWrite: false, depthTest: false, uniforms: { ...pearlU, uDim: { value: 0.9 }, uA: { value: 0 } } }), N); glass.instanceMatrix = pills[1].instanceMatrix; glass.frustumCulled = false; glass.renderOrder = -3; glass.scale.y = -0.8; bed.add(glass);
  const halosHot = motes(N, "#ffb04d", () => [0, 0, 0, 0, 0], { order: 3 }), halosCool = motes(N, "#4c97ff", () => [0, 0, 0, 0, 0], { order: 3 }); bed.add(halosHot, halosCool);
  const motorG = box(0.24, 0.34, 0.5, 0.06, 2), motors = Array.from({ length: N }, (_, i) => { const m = solid(motorG, toon({ color: "#2b323a", color2: "#56616b", grad: [-2, -1.3], spec: 0.8 }), { line: 2.5, pos: [xi(i), -1.5, 0.66] }); const r = solid(new THREE.CylinderGeometry(0.1, 0.1, 0.08, 14), toon({ color: "#d9a94e", spec: 1 }), { line: 0, pos: [0, 0.19, 0.05] }); m.add(r); bed.add(m); return m; });

  // riflesso sul pavimento lucido del museo
  const mirror = new THREE.Group(); bed.add(mirror); const refl = motes(N, "#ffd9a0", () => [0, 0, 0, 0, 0], { order: 0 }), reflC = motes(N, "#8fbcff", () => [0, 0, 0, 0, 0], { order: 0 }); refl.scale.y = reflC.scale.y = 1; mirror.add(refl, reflC);
  const ringG = new THREE.Group(), mkRing = (r, tube, c, a) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, tube, 10, 120), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: a, blending: THREE.AdditiveBlending, depthWrite: false })); m.a = a; ringG.add(m); return m; };
  const rings = [mkRing(4.75, 0.035, "#fff0c4", 1), mkRing(4.75, 0.12, "#ffc768", 0.45), mkRing(4.75, 0.34, "#ffb04d", 0.16)]; ringG.rotation.x = -Math.PI / 2; ringG.position.set(0, FLOOR + 0.05, 0.2); bed.add(ringG);

  // ── la dormiente ──────────────────────────────────────────────────────────
  const girl = cutout(T.sleeper, { width: T.sleeper.image.width * SC, cols: 90, rows: 14, anchor: [CX / T.sleeper.image.width, 0], order: 6 }); bed.add(girl);
  const spine = [[587, 209], [663, 240], [735, 273], [786, 301], [847, 306], [918, 296], [980, 273], [1051, 263], [1110, 262]], spineAt = (u) => { const i = clamp(u, 0, 0.9999) * (spine.length - 1), k = Math.floor(i); return [lerp(spine[k][0], spine[k + 1][0], i - k), lerp(spine[k][1], spine[k + 1][1], i - k)]; };
  const dots = motes(18, "#ffcf57", () => [0, 0, 0, 0, 0], { order: 9 }), dotCore = motes(18, "#fff6d8", () => [0, 0, 0, 0, 0], { order: 10 }); bed.add(dots, dotCore);

  const quilt = sheet({ n: 90, z: 0.98, order: 14, frag: `uniform float uPull; void main(){ float y=vUv.y; float x=vP.x; float f=sin(x*5.2+sin(x*1.7)*1.4+(1.-y)*1.6)*.5+.5; f=mix(.7,f,smoothstep(1.,.25,y));
      vec3 c=mix(vec3(.36,.52,.55),vec3(.67,.80,.76),smoothstep(.15,.85,f)); c=mix(c,vec3(.80,.90,.84),smoothstep(.72,1.,y)*.8); float s=smoothstep(.03,.0,abs(y-.13)); c=mix(c,vec3(.95,.80,.50),s); float s2=smoothstep(.018,.0,abs(y-.20)); c=mix(c,vec3(.95,.80,.50),s2*.8);
      vec2 d=vec2(x*1.9+y*1.1,x*1.9-y*1.1); vec2 e=abs(fract(d)-.5); float st=smoothstep(.045,.0,min(e.x,e.y)); c*=1.-.22*st; c+=.05*smoothstep(.12,.05,min(e.x,e.y))*(1.-st); float hem=smoothstep(.115,.10,vUv.x); c=mix(c,vec3(.93,.88,.74)*(.86+.14*f),hem); c*=1.-.35*smoothstep(.015,.0,abs(vUv.x-.115)); c*=.80+.28*smoothstep(0.,.6,y); c*=mix(uShade,uKeyCol,.80)*uAmb*1.08; gl_FragColor=vec4(c,uAlpha); }`, uniforms: { uPull: { value: 0 } } }); bed.add(quilt);

  // segnali: blu = problema, oro = soluzione, aria chiara
  const press = [[-2.25, 1.35], [1.3, 1.7]].map(([x, s]) => { const m = glow("#2f9bff", s, { order: 16 }); m.x = x; m.s = s; bed.add(m); return m; });
  const gapFx = sheet({ n: 40, z: 0.99, line: 0, order: 15, blending: THREE.NormalBlending, frag: `void main(){ float e=smoothstep(0.,.18,vUv.x)*smoothstep(1.,.82,vUv.x); float w=.5+.5*sin(vP.x*9.-uT*5.); vec3 c=mix(vec3(.10,.45,.86),vec3(.52,.84,1.),vUv.y*.7+.3*w); gl_FragColor=vec4(c,uAlpha*e*.9); }` }); bed.add(gapFx);
  const missFx = [[-3.4, -1.9], [-1.7, 0.55], [0.7, 2.4]].map(([a, b]) => { const s = sheet({ n: 40, z: 0.96, line: 0, order: 13, blending: THREE.NormalBlending, frag: `void main(){ float e=smoothstep(0.,.2,vUv.x)*smoothstep(1.,.8,vUv.x); vec3 c=mix(vec3(.12,.47,.88),vec3(.55,.86,1.),.5+.5*sin(vP.x*8.+uT*6.)); gl_FragColor=vec4(c,uAlpha*e*.85); }` }); s.r = [a, b]; bed.add(s); return s; });
  const haze = sheet({ n: 90, z: 1.0, line: 0, order: 17, blending: THREE.NormalBlending, frag: `float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){ vec2 p=vP.xy*vec2(.9,1.5)-vec2(0.,uT*.35); float m=n(p+n(p*1.7+uT*.2)*1.4)*.65+n(p*2.6)*.35; m=smoothstep(.28,.78,m); float e=smoothstep(0.,.1,vUv.x)*smoothstep(1.,.9,vUv.x)*smoothstep(0.,.22,vUv.y)*smoothstep(1.,.35,vUv.y); vec3 c=mix(vec3(.10,.38,.80),vec3(.45,.78,1.),m); gl_FragColor=vec4(c,uAlpha*e*(.28+.62*m)); }` }); bed.add(haze);
  const ribbons = Array.from({ length: 5 }, (_, i) => { const s = sheet({ n: 90, z: 0.4 - i * 0.12, line: 0, order: 8, blending: THREE.AdditiveBlending, frag: `void main(){ vec3 c=mix(vec3(.30,.58,1.),vec3(1.,.70,.30),smoothstep(.25,.62,vUv.x)); float fl=.55+.45*sin(vUv.x*16.-uT*2.6+${i}.*1.7); float e=smoothstep(0.,.06,vUv.x)*smoothstep(1.,.94,vUv.x); float k=smoothstep(.0,.5,vUv.y)*smoothstep(1.,.5,vUv.y); float edge=smoothstep(.80,1.,vUv.y)+smoothstep(.2,0.,vUv.y); gl_FragColor=vec4(c, uAlpha*e*(k*.42*fl+edge*.6)); }` }); bed.add(s); return s; });
  const jets = Array.from({ length: 13 }, (_, i) => { const s = sheet({ n: 6, z: 1.02, line: 0, order: 18, blending: THREE.AdditiveBlending, frag: `void main(){ float f=fract(vUv.y*1.4-uT*.95+${(i * 0.37).toFixed(2)}); float e=smoothstep(0.,.5,vUv.x)*smoothstep(1.,.5,vUv.x); gl_FragColor=vec4(.62,.86,1.,uAlpha*e*smoothstep(0.,.15,vUv.y)*smoothstep(1.,.5,vUv.y)*(.35+.65*smoothstep(.0,.6,f)*smoothstep(1.,.75,f))); }` }); s.i = i; bed.add(s); return s; });
  const gleam = glow("#fff6dc", 5.2, { order: 19, sy: 0.07 }); bed.add(gleam); // "flat": una riga di luce dritta come il materasso
  const footCold = glow("#3f9dff", 2.6, { order: 19 }), footWarm = glow("#ff9d2e", 4, { order: 3 }), flakes = motes(16, "#9fd4ff", (i, t) => { const q = (t * 0.5 + i / 16) % 1; return [3.3 + 1.5 * (rnd(i) - 0.5) + 0.2 * Math.sin(t * 2 + i), TOP + 0.1 + q * 1.8, 1.05, 0.1 + 0.1 * rnd(i + 3), (flakes.a ?? 0) * Math.sin(q * Math.PI)]; }, { order: 20 }); bed.add(footCold, footWarm, flakes);
  const sparks = motes(40, "#ffd873", (i, t) => { const q = (sparks.k ?? 0), a = rnd(i) * 6.283, r = (0.4 + 2.3 * rnd(i + 5)) * E.out(q); return [sparks.x + Math.cos(a) * r * 1.7, sparks.y + Math.sin(a) * r - q * q * 0.6, 1.1, 0.10 + 0.13 * rnd(i + 8), Math.sin(Math.PI * Math.min(1, q * 1.02)) * 0.95]; }, { order: 21 }); sparks.x = 0; sparks.y = 0; bed.add(sparks);
  const dustPuff = motes(18, "#cbbfae", (i) => { const q = dustPuff.k ?? 0, s = i % 2 ? 1 : -1; return [s * (4.4 + 2.2 * E.out(q) * rnd(i)), FLOOR + 0.25 + 0.7 * E.out(q) * rnd(i + 4), 1.2, 0.5 + 1.1 * q, 0.34 * (1 - q) * (q > 0 ? 1 : 0)]; }, { add: false, order: 21 }); bed.add(dustPuff);
  const pour = sheet({ n: 60, z: -0.45, line: 0.05, order: 4, frag: `void main(){ vec3 c=mix(vec3(.95,.74,.50),vec3(1.,.93,.78),smoothstep(.1,.5,vUv.x)*smoothstep(1.,.55,vUv.x)); c+=.14*smoothstep(.12,.0,abs(vUv.y-.32-.03*sin(vP.y*2.+uT*9.))); c*=.96+.05*sin(vP.y*3.+uT*20.); gl_FragColor=vec4(c*mix(uShade,uKeyCol,.92),uAlpha); }` }); bed.add(pour);

  const ripple = (t) => track(0, [at("closing", "never") + 0.4, 1, 1.1])(t);
  const drawBed = (t, q) => {
    const breath = Math.sin(t * 1.35), flo = q.wave; // galleggia solo quando non ha più una base
    // costruzione: ogni pezzo arriva con peso
    const part = (i) => { const k = clamp(q.build * 3.4 - i * 0.55); return [E.out(clamp(k * 1.6)), k < 0.999 ? E.spring(k) : 1]; };
    [[rail, 0, -1.98], [head, 1, -1.05], [foot, 1, -1.75]].forEach(([m, i, y]) => { const [a, k] = part(i); m.position.y = y + 3.2 * (1 - k); m.alpha(a); }); legs.forEach((m) => { const [a, k] = part(0); m.position.y = -2.72 + 3.2 * (1 - k); m.alpha(a); });
    frame.position.y = -7.5 * q.base; frame.rotation.z = 0.10 * q.base; frame.visible = q.base < 0.98; if (q.base > 0) frame.children.forEach((m) => m.alpha(1 - smooth(0.55, 0.95, q.base)));
    under.material.opacity = 0.6 * part(0)[0] * lerp(1, 0.45, q.wave);
    const [mA, mK] = part(2.2), matUp = -3.0 * (1 - mK); dustPuff.k = q.hook ? 0 : clamp((t - at("s01", "bed") - 0.02) / 0.9); dustPuff.draw(t);

    // corpo: dove sta, come si piega
    const deepY = 0.34 * q.deep, lift = q.rise, sag = (x) => 0.36 * q.sink * bell(x, 1.3, 0.85) + 0.30 * q.sink * bell(x, -2.25, 0.75) + 0.02 * q.sink;
    const TOSS = [["night", 0.12, 0.6], ["columns", 0.15, 0.62], ["still", 0.1, 0.6]], roll = q.hook ? 0 : TOSS.reduce((a, [word, d, len], i) => a + Math.sin(Math.PI * clamp((t - at("s07", word) - d + len) / len)) * (i % 2 ? -1 : 1), 0);
    const flat = q.hook ? 0 : hit(t, at("s01", "flat") + 0.02, 0.5, 0.09), shift = 0.85 * q.side * (1 - q.move), hop = 0.40 * Math.abs(roll) - 0.13 * flat + 0.62 * Math.sin(Math.PI * clamp(q.turn)) + 0.40 * q.turn * (1 - q.move);
    const flatY = (x) => TOP + FLAT(x) - sag(x) * (1 - lift) - 0.16 * q.waist * bell(x, -0.5, 0.7) * (1 - lift) - deepY * (0.65 + 0.6 * bell(x, 1.3, 1) + 0.35 * bell(x, -2.25, 0.8)) + 0.26 * lift + 0.018 * breath * bell(x, -1.4, 1);
    const waveY = (x) => -0.52 + natural(x) + 0.09 * Math.sin(t * 0.9 + x * 0.45) + 0.02 * breath * bell(x, -1.4, 1);
    const rest = (x) => lerp(flatY(x), waveY(x), flo), under0 = rest; // forma che le colonne ricordano
    const hang = q.museum ? 0 : 0.95 * q.wave, body = (x) => rest(x) + hop + 0.075 * roll * x + hang;
    const curl = pins([{ px: 1700, py: 440, mask: (x) => smooth(1660, 1800, x), rot: -0.16 * q.cold + 0.02 * q.cold * Math.sin(t * 34) }]), o = [0, 0], squash = 1 - 0.16 * Math.sin(Math.PI * clamp(q.turn)) - 0.20 * Math.abs(roll);
    gleam.position.set(lerp(X0, X1, smooth(at("s01", "flat") - 0.12, at("s01", "flat") + 0.5, t)), TOP + 0.02, 1.05); gleam.set(q.hook ? 0 : 0.95 * smooth(0, 0.12, t - at("s01", "flat") + 0.12) * smooth(0.55, 0.3, t - at("s01", "flat")));
    const place = (ix, iy, out) => { o[0] = ix; o[1] = iy; curl(ix, iy, o); const x = (o[0] - CX) * SC; const y = body(x) + (bot(x) - o[1]) * SC * squash + 0.012 * breath * bell(x, -1.6, 0.8) * (iy < 300 ? 1 : 0); out[0] = o[0] + shift / SC; out[1] = -y / SC; };
    girl.warp((x, y, r) => place(x, y, r)); girl.position.set(0, 0, 0); const ga = q.lie > 0.02 ? smooth(0.0, 0.3, q.lie) * (1 - q.gone) : 0; girl.visible = ga > 0; girl.u.uAlpha.value = ga;
    const m = q.museum; girl.u.uTint.value.set(m ? "#fff6ee" : "#c9d0e6"); girl.u.uAdd.value.set(m ? "#000" : "#0a0806"); girl.u.uL.value.setRGB(0.02, 0.12, 0.3).multiplyScalar(q.pearl * q.open * 0.8); girl.u.uR.value.setRGB(0.13, 0.05, -0.04).multiplyScalar(q.warm); if (!m) girl.u.uL.value.setRGB(0.32, 0.17, 0.02);
    girl.u.uSpotCol.value.set("#2f8dff"); girl.u.uSpot.value.set(lerp(0.94, 0.10, q.chill), lerp(0.26, 0.60, q.chill), 0.10 + 0.05 * Math.sin(Math.PI * q.chill), (0.2 + 0.18 * q.chill) * q.cold); girl.u.uFlat.value = 0.8 * smooth(0.1, 0.9, q.gone); girl.u.uFlatCol.value.set("#fff0c8");

    // materasso, molle, schiuma
    const core = (x) => TOP - 0.02 - sag(x) * 1.02 - 0.55 * q.foam * (1 - q.xray * 0) * 0.9, solidM = 1 - smooth(0.0, 0.35, q.cut);
    mattress.position.y = matUp; mattress.set(X0, X1, core, () => -1.66, t, mA * solidM); mattress.u.uX.value = q.xray; mattress.lid.material.uniforms.uX = mattress.u.uX; if (mattress.lid) mattress.lid.material.uniforms.uAlpha.value = mA * solidM;
    coils.forEach((c) => { const h = core(c.x) + 1.62 - 0.1; c.scale.set(1, Math.max(0.12, h), 1); c.rotation.y = 0.2; c.alpha(q.xray * solidM); });
    pillow.position.set(-3.62, TOP + 0.33 + matUp * 1.25 - 0.5 * q.slip - 0.28 * lift, 0.05); pillow.rotation.z = -0.06; pillow.scale.set(1, 1 - 0.18 * q.lie, 1); pillow.alpha(mA * (1 - smooth(0.35, 0.8, q.cut)));
    const front = lerp(X0, X1, q.foam), touch = (x) => Math.max(core(x) + 0.03, body(x) + 0.1 * (1 - q.deep) * 0 + 0.05 + 0.16 * bell(x, -0.5, 1.1) * (1 - q.lie * 0) - 0.07 * smooth(X0 + 1.6, X0, x) - (x < -2.9 ? 0.55 * smooth(-2.7, -3.6, x) : 0));
    const fTop = (x) => lerp(core(x) + 0.02, touch(x), smooth(0, 0.8, (front - x) + 0.4) * smooth(0, 0.25, q.foam)); foam.set(X0, Math.max(X0 + 0.02, front), fTop, (x) => core(x) - 0.01, t, q.foam > 0.01 ? 1 - smooth(0.02, 0.2, q.cut) : 0); if (foam.lid) foam.lid.material.uniforms.uAlpha.value = foam.u.uAlpha.value; foam.position.z = q.cut > 0.01 ? -1.3 : 0; // mentre svanisce sta dietro alle colonne, che ne prendono il posto
    const pa = q.foam > 0.01 && q.foam < 0.97 ? smooth(0.01, 0.06, q.foam) * (1 - smooth(0.9, 0.97, q.foam)) : 0; const wob = (y) => 0.05 * Math.sin(y * 1.1 + t * 9);
    pour.rotation.z = Math.PI / 2; pour.position.set(front - 0.15, 0, 0); pour.set(fTop(front - 0.2), 11, (y) => 0.24 + wob(y) + 0.03 * Math.max(0, y) + 0.75 * bell(y, -0.9, 0.55), (y) => -0.24 + wob(y) * 0.6 - 0.03 * Math.max(0, y) - 0.75 * bell(y, -0.9, 0.55), t, pa);

    // colonne
    const show = smooth(0.0, 0.25, q.cut), M4 = new THREE.Matrix4(); pearlU.uPearl.value = q.pearl; lineW.value = lerp(3.6, 2, q.pearl); glass.position.y = 1.8 * FLOOR - 0.15; glass.material.uniforms.uA.value = 0.30 * q.pearl * flo * show; glass.visible = glass.material.uniforms.uA.value > 0.01; pearlU.uT.value = t;
    const tops = [], bots = [];
    pills.forEach((p, r) => {
      p.visible = p.line.visible = show > 0; if (!p.visible) return; const A = p.attr;
      for (let i = 0; i < N; i++) {
        const x = xi(i), u = i / (N - 1), c = clamp(q.cut * 1.7 - u * 0.7), pop = E.spring(clamp(c)), up = E.spring(clamp(q.rise * 2.3 - ((i * 7) % N) / N * 1.3)), rad = lerp(step * 0.52, step * 0.40, pop) * lerp(1, 0.86, q.open);
        const want = rest(x) - 0.03 + (r ? -0.05 : 0.05), low = Math.min(want, fTop(x) - 0.07 - 0.05 * Math.sin(i * 1.9)); let y = lerp(lerp(fTop(x) - 0.03, low, pop), want, up) - 0.15 * Math.sin(Math.PI * clamp(c * 1.5)) * (1 - up); // la schiuma si divide dove sta: ogni colonna scatta giù e torna a reggerla
        y += 0.34 * q.learn * (1 - q.move) * Math.max(0, Math.sin(6.5 * u - (t - at("s08", "bones")) * 7)) * smooth(0, 0.15, t - at("s08", "bones") + 0.3); // l'onda corre prima di lei
        y += 0.10 * q.heat * (1 - q.open); y += 0.26 * ripple(t) * Math.sin(Math.PI * ripple(t)) * Math.sin(u * 9 - t * 5) * (q.gone > 0.5 ? 1 : 0);
        const b = lerp(-1.6, want - 1.22 + 0.06 * Math.sin(u * 9), smooth(0.05, 0.9, flo * 1.25 - 0.25 * Math.abs(u - 0.5))), warmFoot = q.warm * smooth(0.76, 0.86, u), g = Math.max(warmFoot, q.hook || flo > 0 ? 0.35 * flo : 0, 0.7 * hit(t, at("s08", "bones") + u * 0.5, 0.6) * (q.hook ? 0 : 1));
        M4.setPosition(x, 0, p.z + (r ? 0 : -0.1)); p.setMatrixAt(i, M4); p.line.setMatrixAt(i, M4); A.aTop.setX(i, y); A.aBot.setX(i, b); A.aR.setX(i, rad * (r ? 1 : Math.max(0.01, 1 - 1.3 * flo)) * (show < 1 ? 0.9 + 0.1 * show : 1)); A.aU.setX(i, lerp(0.42 + 0.1 * u, u, Math.max(q.warm, 0) * 1) * 1 - 0.32 * (1 - q.warm) * q.open * smooth(0, 1, 1 - u)); A.aGlow.setX(i, g); if (r) { tops[i] = y; bots[i] = b; }
      }
      for (const k in A) A[k].needsUpdate = true; p.instanceMatrix.needsUpdate = p.line.instanceMatrix.needsUpdate = true;
    });
    const ha = q.pearl * show; halosHot.visible = halosCool.visible = ha > 0;
    if (ha > 0) { const f = (hot) => (i) => { const u = i / (N - 1), k = hot ? smooth(0.3, 0.7, u) * lerp(0.25, 1, Math.max(q.warm * smooth(0.6, 0.9, u), flo)) : smooth(0.6, 0.25, u) * q.open; return [xi(i), (tops[i] + bots[i]) / 2 + 0.1, 0.1, 2.0, 0.24 * k * ha]; }; halosHot.draw(0, 0); redraw(halosHot, f(true)); redraw(halosCool, f(false)); }
    mirror.visible = flo > 0.05; if (mirror.visible) { const f = (hot) => (i) => { const u = i / (N - 1), k = hot ? smooth(0.3, 0.7, u) : smooth(0.6, 0.25, u); return [xi(i) * 1.02, 2 * FLOOR - bots[i] + 0.1, 0.3, 1.3, 0.26 * k * flo]; }; redraw(refl, f(true)); redraw(reflC, f(false)); }
    motors.forEach((mo, i) => { const k = E.spring(clamp(q.cut * 1.7 - (i / N) * 0.7 - 0.1)); mo.position.y = -1.5 - 6 * q.base; mo.scale.setScalar(Math.max(0.001, k)); mo.alpha(show * (1 - smooth(0.0, 0.5, q.base)) * (1 - 0.0 * q.pearl)); });
    rings.forEach((r) => { r.material.opacity = r.a * q.ring * (0.85 + 0.15 * Math.sin(t * 1.7)); }); ringG.visible = q.ring > 0; ringG.scale.setScalar(lerp(0.2, 1, E.out(q.ring)));

    // coperta: sulle gambe, poi tirata ai piedi, poi scivola via
    const qa = q.quilt * (1 - smooth(0.62, 1, q.slip)); const a0 = lerp(0.35, 2.15, q.bare) + shift, a1 = 4.62 - 1.55 * q.pull + shift, over = (x) => body(clamp(x - shift, -4.3, 4.3)) + (bot(clamp(x - shift, -4.3, 4.25)) - top(clamp(x - shift, -4.3, 4.25))) * SC * squash + 0.09 + 0.07 * q.pull * (1 + Math.sin(x * 5));
    quilt.position.set(4.6 * q.slip, -3.2 * q.slip * q.slip + 2.8 * (1 - q.quilt), 0); quilt.rotation.z = -0.42 * q.slip;
    quilt.set(a0, a1, (x, u) => over(x) + 0.04 * Math.sin(x * 2.3 + t * 0.9) * (q.slip > 0 ? 1 : 0.3) - 0.62 * (1 - Math.sqrt(1 - clamp(1 - u * (a1 - a0) / 0.42) ** 2)) - 0.62 * (1 - Math.sqrt(1 - clamp(1 - (1 - u) * (a1 - a0) / 0.42) ** 2)), (x, u) => Math.min(over(x) - 0.75, lerp(TOP - 0.95, TOP - 0.55, q.rise)) - 0.10 * Math.sin(x * 5.2 + Math.sin(x * 1.7) * 1.4 + 1.6) - 0.05 * Math.sin(t * 1.1 + x), t, qa);

    // segnali
    const pr = q.museum ? 0 : q.xray * q.sink; press.forEach((m, i) => { m.position.set(m.x, TOP - 0.62 - 0.05 * Math.sin(t * 5 + i), 1.05); m.set(0.75 * pr * (0.8 + 0.2 * Math.sin(t * 6)), m.s * (1.5 + 0.5 * hit(t, at("s02", "sink"), 0.6))); });
    gapFx.set(-1.65, 0.62, (x) => body(x) - 0.03, (x) => core(x) + 0.03, t, q.museum ? 0 : smooth(0, 0.5, q.xray) * smooth(at("s02", "waist") - 0.1, at("s02", "hangs"), t) * (1 - smooth(0.25, 0.6, q.foam)));
    if (!q.museum && q.deep > 0.02) { press[1].position.set(1.3, TOP - 0.55, 1.05); press[1].set(0.7 * q.deep * (1 - q.cut), 2.6); press[0].set(0.45 * q.deep * (1 - q.cut), 2.0); }
    const miss = q.turn * (1 - q.move) * smooth(0.85, 1, q.turn); missFx.forEach((s) => s.set(...s.r, (x) => body(clamp(x - shift, -4.3, 4.3)) + 0.02, (x) => { const i = clamp(Math.round((x - X0 - 0.15) / step), 0, N - 1); return Math.min(tops[i] ?? -1, body(clamp(x - shift, -4.3, 4.3))); }, t, miss * 0.95));
    haze.set(-4.2, 4.6, (x) => body(x) + (bot(clamp(x, -4.2, 4.2)) - top(clamp(x, -4.2, 4.2))) * SC * 0.62 + 0.35 + 2.4 * smooth(0, 1, q.air) * (1 - q.heat), (x) => TOP - 0.75, t, q.hook ? 0 : q.heat * 0.95);
    const air = q.air; ribbons.forEach((s, i) => { const h = 0.42 + i * 0.30, amp = 0.22 + 0.05 * i; const f = (x) => lerp(TOP, body(x) + (bot(x) - top(x)) * SC + h, air) + amp * Math.sin(x * 0.8 - t * 0.9 + i * 0.7) * 0.6 + 0.9 * bell(x, -3.6, 1.6) * 0.35; s.set(-4.5, 4.55, (x) => f(clamp(x, -4.25, 4.2)) + 0.15 + 0.03 * i, (x) => f(clamp(x, -4.25, 4.2)) - 0.13, t, air * (q.cold > 0 ? 1 - 0.3 * q.cold : 1) * 0.8); });
    const ja = q.hook ? 0 : q.open * (1 - smooth(at("s11", "feet"), at("s11", "cold"), t)); jets.forEach((s) => { const x = xi(2 + s.i * 2) + step / 2; s.set(x - 0.09, x + 0.09, () => 1.9 + 0.5 * Math.sin(s.i * 2.1), () => -1.35, t, ja * 0.85); });
    footCold.position.set(3.75, body(3.6) + 0.25, 1.05); footCold.set(0.38 * q.cold * (0.85 + 0.15 * Math.sin(t * 9))); footWarm.position.set(3.6, body(3.6) - 0.3, 0.05); footWarm.set(0.8 * q.warm * (1 - 0.6 * flo), 3.2 + 2.2 * hit(t, at("s12", "there"), 0.8)); flakes.a = q.cold; flakes.draw(t);
    // vertebre d'oro
    const da = q.learn * (1 - q.gone); const P = [0, 0]; redraw(dots, (i) => { const u = i / 17, k = clamp(q.learn * 1.6 - u * 0.6), [x, y] = spineAt(u); place(x, y, P); return [(P[0] - CX) * SC, -P[1] * SC, 0.1, 0.30, 0.8 * k * da * (0.75 + 0.25 * Math.sin(t * 4 - u * 9))]; }); redraw(dotCore, (i) => { const u = i / 17, k = clamp(q.learn * 1.6 - u * 0.6), [x, y] = spineAt(u); place(x, y, P); return [(P[0] - CX) * SC, -P[1] * SC, 0.1, 0.13 * (0.6 + 0.4 * k), k * da]; });
    // scintille d'oro quando una soluzione si aggancia
    const fix = [[at("s03", "around") + 0.25, 0, -0.5], [at("s05", "alone") + 0.2, 0, -0.4], [at("s08", "before") + 0.35, 0, 0.1], [at("s12", "there"), 3.5, -0.4]].find(([a]) => t >= a && t < a + 0.8); sparks.visible = !!fix && !q.hook; if (fix) { sparks.k = (t - fix[0]) / 0.8; sparks.x = fix[1]; sparks.y = fix[2]; sparks.draw(t); }
  };
  const redraw = (m, fn) => { const A = m.geometry.attributes.aA, M = new THREE.Matrix4(); for (let i = 0; i < m.count; i++) { const [x, y, z, s, a] = fn(i); M.makeScale(s, s, 1).setPosition(x, y, z); m.setMatrixAt(i, M); A.setX(i, a); } m.instanceMatrix.needsUpdate = true; A.needsUpdate = true; m.visible = true; };

  // ── mondi ─────────────────────────────────────────────────────────────────
  const museum = makeMuseum(T), room = makeBedroom(), Smus = new THREE.Scene(), Sroom = new THREE.Scene(); Smus.add(museum); Sroom.add(room);
  const setLight = (L) => { light.uKey.value.set(...L.key); light.uKeyCol.value.set(L.keyCol); light.uShade.value.set(L.shade); light.uRim.value.set(L.rim); light.uRimAmt.value = L.rimAmt; light.uAmb.value = L.amb; };
  const LOCK = [0.2, -0.35], keyOn = at("hook", "knows");
  const enter = track(0, [H + 0.05, 1, 1.35, E.io]), hookKey = track(0.35, [keyOn, 0.6, 0.6], [at("hook", "bones") + 0.1, 1.15, 0.5, E.out]);
  const back = track(0, [CLOSE + 1.7, 1, 1.6, E.io]), endKey = track(0.25, [at("closing", "2050,"), 1, 0.7, E.out], [at("closing", "you", 1) + 0.6, 0.45, 0.9], [at("closing", "bone"), 0.9, 0.7], [end("closing") - 0.1, 0.35, 0.8]);
  const museumShot = (mode) => (t) => {
    setLight(MUSEUM); if (bed.parent !== Smus) Smus.add(bed); const q = mode === "hook" ? state(Math.min(t, H - 0.01)) : (state.next = 1, state(t)); state.next = 0; q.museum = true; drawBed(t, q);
    if (mode === "hook") museum.draw(t, { otto: 1, key: hookKey(t), eye: 0.15 + 0.45 * smooth(keyOn - 0.2, keyOn + 0.3, t), gaze: -0.4 + 0.9 * smooth(keyOn - 0.5, keyOn + 0.1, t), narrow: smooth(keyOn, keyOn + 0.4, t), enter: enter(t), lock: LOCK, arm: 0.6 * smooth(keyOn - 0.2, keyOn + 0.7, t), blur: 1.5 });
    else if (mode === "inside") museum.draw(t, { otto: 0.72 * hit(t, at("s06", "remember"), 2.6, 0.35), key: 0.25 + 1.0 * hit(t, at("s06", "remember"), 1.2, 0.12), eye: 1.3 * hit(t, at("s06", "remember"), 1.6, 0.4), blur: lerp(2, 6, smooth(J + 2.6, J + 4.6, t)), dusk: smooth(at("s06", "only"), at("s06", "remember") + 1.1, t) * (1 - smooth(end("s13") - 0.6, CLOSE + 0.6, t)) });
    else museum.draw(t, { otto: 1, key: endKey(t), eye: 0.15 + 0.4 * hit(t, at("closing", "bone"), 2, 0.4), gaze: 0.5 - 0.9 * smooth(end("closing") - 1.4, end("closing") - 0.3, t), narrow: 0.6 * hit(t, at("closing", "never"), 2, 0.4), enter: 1 - back(t), lock: LOCK, blur: 1.5 });
  };
  const roomShot = (t) => { setLight(BEDROOM); if (bed.parent !== Sroom) Sroom.add(bed); state.next = 1; const q = state(t); state.next = 0; q.museum = false; drawBed(t, q); room.draw(t); };

  // camera: [x, y, zoom, inclinazione, giro]. Un'idea per frase, mai ferma, mai due movimenti insieme
  const cams = {
    x: track(0, [at("s02", "sink"), 1.0, 0.7], [at("s02", "hangs"), -0.75, 0.8], [at("s03", "pour") + 0.45, 0, 1.0], [at("s04", "way"), 1.0, 1.4], [at("s04", "back"), 0.6, 1.2], [at("s05", "thousand"), -1.5, 1.0], [at("s05", "alone"), -0.3, 1.5], [J + 1.4, 0, 1.4], [at("s07", "turn"), 0.15, 1.1], [at("s08", "bones"), -1.3, 0.9], [at("s08", "do"), 0, 1.0], [at("s09", "heat"), -0.7, 1.9], [at("s10", "open"), -1.6, 0.9], [at("s10", "between") + 0.3, -0.2, 1.5], [at("s11", "cold"), 3.1, 0.9, E.ioo], [at("s11", "awake") + 0.1, -2.4, 1.35, E.ioo], [at("s12", "there"), 2.9, 1.1, E.ioo], [at("s13", "nothing"), 0.4, 1.4], [end("s13"), 0, 1.4]),
    y: track(0.9, [at("s01", "bed") + 0.3, 0.45, 1.3], [at("s02", "sink"), -0.75, 0.7], [at("s02", "hangs"), -0.85, 0.8], [at("s03", "pour") + 0.45, 0.2, 1.0], [at("s04", "way"), -0.75, 1.4], [at("s05", "thousand"), -1.05, 1.0], [at("s05", "alone"), -0.4, 1.4], [J + 1.4, 0.7, 1.4], [at("s07", "turn"), -0.1, 1.1], [at("s08", "bones"), -0.35, 0.9], [at("s08", "do"), 0, 1.0], [at("s09", "heat"), -0.35, 1.9], [at("s10", "open"), -0.7, 0.9], [at("s10", "climbs") + 0.8, 0.3, 1.6], [at("s11", "cold"), -0.85, 0.9, E.ioo], [at("s11", "awake") + 0.1, -0.1, 1.35, E.ioo], [at("s12", "there"), -0.95, 1.1, E.ioo], [at("s13", "nothing"), 0.1, 1.4], [end("s13"), 0.9, 1.6]),
    z: track(1.0, [at("s01", "body"), 1.1, 3.0], [at("s02", "sink"), 2.15, 0.7], [at("s02", "hangs"), 2.45, 0.8], [at("s03", "pour") - 0.55, 2.7, 0.7, E.lin], [at("s03", "pour") + 0.45, 1.22, 1.0], [at("s03", "around"), 1.4, 1.2], [at("s04", "way"), 1.95, 1.4], [at("s04", "back"), 2.1, 1.2], [at("s05", "thousand"), 1.95, 1.0], [at("s05", "alone"), 1.36, 1.5], [J + 1.4, 1.0, 1.4], [at("s07", "turn"), 1.24, 1.1], [at("s07", "still"), 1.4, 1.5], [at("s08", "bones"), 2.0, 0.9], [at("s08", "do"), 1.2, 1.0], [at("s09", "heat"), 1.62, 1.9], [at("s10", "open"), 2.6, 0.9], [at("s10", "between") + 0.3, 1.25, 1.5], [at("s11", "cold"), 2.6, 0.9, E.ioo], [at("s11", "awake") + 0.1, 2.3, 1.35, E.io], [at("s12", "there"), 2.45, 1.1, E.io], [end("s12") - 0.1, 1.9, 1.5], [at("s13", "nothing"), 1.15, 1.4], [end("s13"), 0.98, 1.6]),
    tilt: track(3, [at("s02", "sink"), 1.5, 1], [at("s03", "melts"), 6, 1.4], [at("s04", "way"), 3, 1.5], [at("s05", "thousand"), 7, 1.3], [J + 1.4, 3, 1.6], [at("s08", "bones"), 7, 1.2], [at("s10", "open"), 4, 1.1], [at("s13", "nothing"), 4, 1.6], [end("s13"), 3, 1.6]),
    pan: track(-5, [at("s01", "body"), 4, 3.6], [at("s02", "hangs"), 0, 1.5], [at("s03", "around"), -7, 2.4], [at("s04", "back"), 3, 3], [at("s05", "alone"), 9, 3.4], [end("s06"), 0, 2.6], [at("s07", "still"), -5, 2.6], [at("s08", "do"), 6, 2.6], [at("s10", "open"), -5, 2.6], [at("s11", "cold"), 5, 1.4], [at("s12", "only"), 0, 2], [at("s13", "away"), -4, 2.6], [end("s13") + 0.4, 0, 1.4]),
  };
  const shake = (t) => 0.10 * (hit(t, at("s01", "bed"), 0.35) + hit(t, at("s02", "sink"), 0.4) + 0.6 * hit(t, at("s02", "hangs"), 0.35) + 0.6 * hit(t, at("s11", "cold"), 0.35));
  const camIn = (t) => [cams.x(t) + shake(t) * Math.sin(t * 61), cams.y(t) + shake(t) * Math.sin(t * 73 + 1), cams.z(t), cams.tilt(t), cams.pan(t)];
  const A0 = [0, 1.15, 1.0, 2.5, 0], hz = track(1.0, [keyOn, 1.05, 2.4], [H + 0.05, 1.32, 1.3, E.in]), hy = track(1.15, [keyOn, 1.05, 2.4], [H + 0.05, 0.3, 1.3, E.in]), hp = track(0, [keyOn, 1.5, 2.6], [H, 0, 1.2]);
  const cz = track(0.96, [CLOSE + 3, 1.06, 2.6], [at("closing", "you", 1), 1.12, 3], [end("closing"), 1.0, 2.6]), cy = track(1.05, [CLOSE + 3, 0.95, 2.6], [end("closing"), 1.15, 2.6]);
  return {
    shots: [
      { from: 0, scene: Smus, draw: museumShot("hook"), cam: (t) => [0, hy(t), hz(t), 2.5, hp(t)] },
      { from: H, scene: Sroom, draw: roomShot, cam: camIn },
      { from: J + 1.15, scene: Smus, draw: museumShot("inside"), cam: camIn },
      { from: CLOSE + 0.2, scene: Smus, draw: museumShot("end"), cam: (t) => [0, cy(t), cz(t), 2.8, 0] },
    ],
    cuts: [{ at: H, d: 0.75, pre: 0.72, kind: "iris", origin: [...LOCK, 0] }, { at: J + 1.15, d: 1.5, kind: "light" }],
    tags: [["TODAY", H + 0.5, end("s01") - 0.2], ["BUILT IN A LAB", at("s05", "Each"), J + 0.2], ["IMAGINED", at("s07", "turn"), end("s08") - 0.2]],
  };
}
