/* Il letto del 2150: base di grafite posata a terra, un migliaio di colonnine d'avorio, finestra con anelli d'oro, piastra ai piedi.
   Coordinate del letto = coordinate del mondo (pavimento a y -3.2). La testa sta a sinistra, chi guarda è a z positivo.
   bed.tilt inclina tutto verso la camera: è il "visto dall'alto" senza spostare il museo dipinto. */
import { THREE, toon, ink, smoothNormals, light, glow, shadow, box, solid, rnd, smooth, lerp, clamp, E } from "../assets/js/otto-set.js";
export const F = -3.2, RIM = -0.62, NX = 51, NZ = 33, STEP = 0.158, X0 = -4.58, Z0 = -2.528, PLATE = 3.42;
export const colX = (i) => X0 + i * STEP, colZ = (j) => Z0 + j * STEP;

// ── l'impronta: una persona su un fianco, fatta di giunture ─────────────────
/* Un solo giro per tutto il film. p 0 = rivolta verso di noi, 1 = rivolta dall'altra parte. Ordine: fianco, spalla, testa, ginocchia. */
const DELAY = { hip: 0, shoulder: 0.13, head: 0.26, knee: 0.42, foot: 0.5 }, SPAN = 0.5;
export function pose(p) {
  const side = (k) => { const q = clamp((p - DELAY[k]) / SPAN); return 1 - 2 * E.io(q); };
  const h = side("hip"), s = side("shoulder"), e = side("head"), k = side("knee"), f = side("foot"), flat = (v) => 1 - v * v;
  const hip = [0.35, -0.55 * h], kn = 1.62 * k, k2 = 0.72 * k;
  const K1 = [hip[0] + Math.sqrt(Math.max(0.2, 2.45 ** 2 - (kn - hip[1]) ** 2)), kn], K2 = [hip[0] + Math.sqrt(Math.max(0.2, 2.2 ** 2 - (k2 - hip[1]) ** 2)), k2 - 0.2 * k];
  const leg = (K, z, L) => [K[0] + Math.sqrt(Math.max(0.1, L * L - (z - K[1]) ** 2)), z];
  const A1 = leg(K1, 0.1 * f, 1.85), A2 = leg(K2, -0.85 * f, 1.5), w = 0.1 * flat(h), v = 0.12 * flat(s);
  const S = [-1.95, -0.22 * s], EL = [-1.55 - 0.1 * flat(s), 1.42 * s + 0.02], HA = [-2.7 + 1.3 * flat(s), 1.5 * s];
  // [a, b, raggio a, raggio b, profondità]
  return [
    [[-3.58, 0.3 * e], [-3.46, 0.28 * e], 0.8, 0.8, 0.5], [[-3.0, 0.1 * e], S, 0.3, 0.4, 0.4],
    [S, [-1.2, -0.3 * s], 0.95 + v, 0.72 + v, 0.6], [[-1.2, -0.3 * s], [-0.5, -0.4 * h], 0.68 + v, 0.5 + w, 0.46], [[-0.5, -0.4 * h], hip, 0.5 + w, 0.95 + w, 0.6],
    [hip, K1, 0.72, 0.44, 0.56], [K1, A1, 0.42, 0.25, 0.5], [A1, [A1[0] + 0.12 + 0.24 * flat(f), A1[1] + 0.42 * f], 0.26, 0.22, 0.48],
    [hip, K2, 0.66, 0.4, 0.52], [K2, A2, 0.38, 0.25, 0.48], [A2, [A2[0] + 0.12 + 0.22 * flat(f), A2[1] + 0.4 * f], 0.25, 0.21, 0.46],
    [S, EL, 0.36, 0.28, 0.46], [EL, HA, 0.27, 0.25, 0.44],
  ];
}
/** Profondità dello scavo in un punto, e quanto è vicino al bordo. */
export function dent(P, x, z) {
  let d = 0, near = 9;
  for (const [a, b, ra, rb, dep] of P) {
    const bx = b[0] - a[0], bz = b[1] - a[1], u = clamp(((x - a[0]) * bx + (z - a[1]) * bz) / (bx * bx + bz * bz + 1e-6)), r = lerp(ra, rb, u), s = Math.hypot(x - a[0] - bx * u, z - a[1] - bz * u) - r;
    near = Math.min(near, s); d = Math.max(d, dep * smooth(0.04, -0.14, s) * (0.8 + 0.2 * smooth(0, -0.5, s)));
  }
  return [d, near];
}

const CV = `attribute float aTop; attribute vec3 aSh; attribute vec3 aLit; uniform float uBot,uLen; varying vec3 vN,vV,vSh,vLit; varying float vD,vY,vX,vZ;
  void main(){ vec3 p=position; float top=step(0.,position.y); p.y = position.y>=0. ? aTop+position.y : (uLen>0.?aTop-uLen:uBot); vec3 o=vec3(instanceMatrix[3].x,0.,instanceMatrix[3].z); vN=normal; vSh=aSh; vLit=aLit; vD=aTop-p.y; vY=p.y; vX=o.x; vZ=o.z;
    vec4 w=modelMatrix*vec4(p+o,1.); vV=normalize(transpose(mat3(modelMatrix))*(cameraPosition-w.xyz)); gl_Position=projectionMatrix*viewMatrix*w; if(aTop<-3.19) gl_Position=vec4(2.,2.,2.,1.); }`; // negli angoli arrotondati non ci sono colonne
const CF = `uniform vec3 uKeyCol,uShade,uWarm; uniform float uAmb,uCut; varying vec3 vN,vV,vSh,vLit; varying float vD,vY,vX,vZ;
  void main(){ if(gl_FragCoord.x<uCut) discard; vec3 n=normalize(vN); float d=dot(n,normalize(vec3(-.55,.72,-.05)));
    float open=vSh.z; float k=(smoothstep(-.1,.25,d)*.55+smoothstep(.45,.8,d)*.45)*(1.-.92*vSh.x);
    vec3 dark=vec3(.30,.165,.15), mid=vec3(.86,.72,.56), lit=vec3(1.,.935,.79);
    vec3 c = k<.5 ? mix(vec3(.60,.43,.35),mid,k*2.) : mix(mid,lit,k*2.-1.);
    c = mix(c, dark, vSh.y);                                      // dentro lo scavo
    c = mix(c, dark*.62, smoothstep(.02,.62,vD)*(1.-open*.72));    // fra una colonna e l'altra
    float f=pow(1.-max(dot(n,normalize(vV)),0.),2.); c = mix(c, vec3(.20,.115,.10), smoothstep(.55,.95,f)*.8);
    c *= mix(uShade,uKeyCol,.30+.70*k)*uAmb; float in_=smoothstep(-1.42,-1.62,vY); c=mix(c,c*vec3(.62,.50,.46),in_);
    c += vLit*(.35+.65*k)*mix(1.,.55,in_); gl_FragColor=vec4(c,1.); }`;

/** Geometria di una colonnina: punta tonda, fianchi dritti, senza fondo. */
export function columnGeo(rad, N) {
  const cap = new THREE.SphereGeometry(rad, 12, 4, 0, Math.PI * 2, 0, Math.PI / 2), pos = [], nor = [], idx = [], S = 12, p = cap.attributes.position, n = cap.attributes.normal;
  for (let i = 0; i < p.count; i++) { pos.push(p.getX(i), Math.max(0, p.getY(i)), p.getZ(i)); nor.push(n.getX(i), n.getY(i), n.getZ(i)); } idx.push(...cap.index.array); const o = p.count;
  for (let i = 0; i <= S; i++) { const q = (i / S) * Math.PI * 2, cx = Math.cos(q), sz = Math.sin(q); pos.push(cx * rad, 0, sz * rad, cx * rad, -1, sz * rad); nor.push(cx, 0, sz, cx, 0, sz); } for (let i = 0; i < S; i++) { const e = o + i * 2; idx.push(e, e + 2, e + 1, e + 1, e + 2, e + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
  const A = {}; for (const [k, m] of [["aTop", 1], ["aSh", 3], ["aLit", 3]]) g.setAttribute(k, (A[k] = new THREE.InstancedBufferAttribute(new Float32Array(N * m), m))); return [g, A];
}
export const columnMat = (u) => new THREE.ShaderMaterial({ vertexShader: CV, fragmentShader: CF, side: THREE.DoubleSide, uniforms: { ...light, uBot: { value: -1.6 }, uLen: { value: 0 }, uCut: { value: -1 }, ...u } });

export function makeBed2150() {
  const g = new THREE.Group(), bed = new THREE.Group(); g.position.y = F; bed.position.y = -F; g.add(bed); g.bed = bed;
  const cut = { value: -1 }; g.cut = cut;

  // base di grafite: un pezzo solo, estremità tonde, finestra lunga
  const W = 5.02, D = 2.95, R = 1.35, H = 1.72, bv = 0.3, sh = new THREE.Shape(), w = W - bv, d = D - bv, r = R;
  sh.moveTo(-w + r, -d); sh.lineTo(w - r, -d); sh.absarc(w - r, -d + r, r, -Math.PI / 2, 0); sh.lineTo(w, d - r); sh.absarc(w - r, d - r, r, 0, Math.PI / 2); sh.lineTo(-w + r, d); sh.absarc(-w + r, d - r, r, Math.PI / 2, Math.PI); sh.lineTo(-w, -d + r); sh.absarc(-w + r, -d + r, r, Math.PI, Math.PI * 1.5);
  const geo = smoothNormals(new THREE.ExtrudeGeometry(sh, { depth: H - 2 * bv, bevelThickness: bv, bevelSize: bv, bevelSegments: 7, curveSegments: 20 }).rotateX(-Math.PI / 2).translate(0, F + bv, 0));
  const win = { uWin: { value: new THREE.Vector4(-0.55, -2.28, 3.72, 0.42) }, uCut: cut, uGlow: { value: 0 }, uMir: { value: 0 }, uAlpha: { value: 1 } }; g.win = win.uWin.value; g.winGlow = win.uGlow;
  const BV = "varying vec3 vL,vN,vV; uniform float uOut,uPx; void main(){ vL=position; vN=normal; vec4 w=modelMatrix*vec4(position,1.); vV=normalize(transpose(mat3(modelMatrix))*(cameraPosition-w.xyz)); vec4 mv=viewMatrix*w; if(uOut>0.){ vec3 n=normalize(mat3(viewMatrix)*mat3(modelMatrix)*normal); mv.xy+=normalize(n.xy+1e-5)*uOut*uPx*-mv.z; mv.z-=.02; } gl_Position=projectionMatrix*mv; }";
  const BF = `uniform vec4 uWin; uniform vec3 uKeyCol,uShade,uRim; uniform float uCut,uGlow,uAmb,uMir,uAlpha; varying vec3 vL,vN,vV;
    void main(){ if(gl_FragCoord.x<uCut) discard; float s=9.; if(vL.z>1.4){ vec2 q=abs(vL.xy-uWin.xy)-uWin.zw+min(uWin.w,.40); s=length(max(q,0.))+min(max(q.x,q.y),0.)-min(uWin.w,.40); } if(s<0.) { if(uMir<.5) discard; gl_FragColor=vec4(vec3(.62,.38,.18)*(.6+uGlow),uAlpha*.3); return; }
      vec3 n=normalize(vN); float d=dot(n,normalize(vec3(-.5,.72,.42))); float k=smoothstep(-.12,.2,d)*.6+smoothstep(.55,.8,d)*.4; vec3 c=mix(vec3(.135,.125,.15),vec3(.33,.32,.36),k); c=mix(c,vec3(.50,.48,.52),smoothstep(.72,1.,n.y)*.75);
      c+=vec3(1.,.80,.52)*smoothstep(.86,.97,dot(reflect(-normalize(vec3(-.35,.8,.45)),n),normalize(vV)))*.42; c+=vec3(.55,.33,.18)*smoothstep(-2.2,-3.2,vL.y)*.28*max(0.,n.z); // il pavimento caldo si riflette sotto
      if(n.y>.6&&vL.x<3.52&&vL.x>-4.72&&abs(vL.z)<2.62) c=vec3(.15,.085,.08);
      float f=pow(1.-max(dot(n,normalize(vV)),0.),3.); c+=uRim*f*.22; c*=mix(uShade,uKeyCol,.55+.45*k)*uAmb*1.08;
      if(s<.15){ vec3 gold=mix(vec3(.52,.31,.11),vec3(1.,.83,.46),smoothstep(-.6,.5,sin(vL.x*.9+vL.y*2.)+n.y)); c=s<.028?vec3(.16,.10,.09):s<.10?gold*(1.+.5*uGlow):vec3(.16,.10,.09); }
      gl_FragColor=vec4(c, uAlpha*(uMir>.5?.85*smoothstep(-1.,-3.2,vL.y):1.)); }`;
  const px = { value: (2 * 9.6) / 30 / 1920 };
  const mk = (o, u) => new THREE.ShaderMaterial({ vertexShader: BV, fragmentShader: BF, uniforms: { ...light, ...win, uOut: { value: 0 }, uPx: px, ...u }, ...o });
  const base = new THREE.Mesh(geo, mk({})), line = new THREE.Mesh(geo, new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: BV, fragmentShader: "uniform float uCut; void main(){ if(gl_FragCoord.x<uCut) discard; gl_FragColor=vec4(.165,.10,.09,1.); }", uniforms: { uCut: cut, uOut: { value: 5.5 }, uPx: px } }));
  const mir = new THREE.Mesh(geo, mk({ transparent: true, depthWrite: false }, { uMir: { value: 1 } })); mir.scale.y = -1; mir.position.y = 2 * F; mir.renderOrder = 1; g.mirror = mir;
  const under = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), shadow(1, 1, 0.75, "#2a1512").material); under.rotation.x = -Math.PI / 2; under.scale.set(14.5, 9.2, 1); under.position.set(0.25, F + 0.01, 0.25); under.renderOrder = 2; g.under = under;
  bed.add(line, base, mir, under);

  // piastra ai piedi: lamina liscia incassata nella base
  const plateU = { uHot: { value: 0 }, uCut: cut };
  const psh = new THREE.Shape(), a = 3.56, b = 4.72, zz = 2.25, c = 0.75; psh.moveTo(a, -zz); psh.lineTo(b - c, -zz); psh.absarc(b - c, -zz + c, c, -Math.PI / 2, 0); psh.lineTo(b, zz - c); psh.absarc(b - c, zz - c, c, 0, Math.PI / 2); psh.lineTo(a, zz); psh.closePath();
  const plateY = -0.98, pg = new THREE.ExtrudeGeometry(psh, { depth: 0.5, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 4, curveSegments: 16 }).rotateX(-Math.PI / 2).translate(0, plateY - 0.58, 0);
  const plate = new THREE.Mesh(smoothNormals(pg), new THREE.ShaderMaterial({ vertexShader: BV, uniforms: { ...light, ...plateU, uOut: { value: 0 }, uPx: px }, fragmentShader: `uniform vec3 uKeyCol,uShade; uniform float uHot,uCut,uAmb; varying vec3 vL,vN,vV; void main(){ if(gl_FragCoord.x<uCut) discard; vec3 n=normalize(vN); float k=smoothstep(-.1,.7,dot(n,normalize(vec3(-.5,.8,.2)))); vec3 c=mix(vec3(.42,.30,.22),vec3(.86,.66,.42),k); c+=.16*smoothstep(.96,1.,sin(vL.x*2.2+vL.z*.7))*n.y; c*=mix(uShade,uKeyCol,.4+.6*k)*uAmb; c=mix(c,vec3(1.,.66,.25),uHot*(.35+.4*n.y)); gl_FragColor=vec4(c,1.); }` }));
  const pl = new THREE.Mesh(plate.geometry, ink(3.5)); bed.add(pl, plate); g.plate = plateU.uHot; g.plateLine = pl;

  // le colonnine
  const N = NX * NZ, [cg, { aTop, aSh, aLit }] = columnGeo(0.073, N);
  const cols = new THREE.InstancedMesh(cg, columnMat({ uBot: { value: F + 0.45 }, uCut: cut }), N); cols.frustumCulled = false; bed.add(cols); g.cols = cols;
  const M = new THREE.Matrix4(), dead = new Uint8Array(N), T = new Float32Array(N);
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const x = colX(i), z = colZ(j), qx = -x - (4.72 - 1.2), qz = Math.abs(z) - (2.66 - 1.2); dead[j * NX + i] = qx > 0 && qz > 0 && Math.hypot(qx, qz) > 1.2 ? 1 : 0; M.setPosition(x, 0, z); cols.setMatrixAt(j * NX + i, M); }

  // dietro la finestra: tubi di gel con l'anello d'oro, più grandi delle colonnine perché si leggano
  const NR = 19, ringX = (i) => g.win0 - 3.42 + i * 0.38, RZ = 2.7; g.win0 = win.uWin.value.x; g.NR = NR; g.ringX = ringX;
  const at1 = (n) => new THREE.InstancedBufferAttribute(new Float32Array(n), 1), aOn = at1(NR), aRy = at1(NR), tOn = at1(NR), tRy = at1(NR);
  const uDark = { value: 0 }; g.ringDark = uDark; // 1: anelli spenti, in ombra
  const RV = "attribute float aOn,aRy; varying float vO,vR; varying vec3 vN,vQ; uniform float uTube; void main(){ vO=aOn; vN=normal; vQ=position; vR=aRy; vec3 p=position; if(uTube>.5) p.xz*=1.-(.18+.22*aOn)*exp(-pow((p.y-aRy)/.13,2.)); else { p.xz*=1.-.16*aOn; p.y+=aRy; } p+=vec3(instanceMatrix[3].x,0.,instanceMatrix[3].z); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }";
  const rg = new THREE.TorusGeometry(0.125, 0.05, 10, 22).rotateX(Math.PI / 2).scale(1, 1.7, 1); rg.setAttribute("aOn", aOn); rg.setAttribute("aRy", aRy);
  const rings = new THREE.InstancedMesh(rg, new THREE.ShaderMaterial({ uniforms: { uCut: cut, uDark, uTube: { value: 0 } }, vertexShader: RV,
    fragmentShader: "uniform float uCut,uDark; varying float vO; varying vec3 vN; void main(){ if(gl_FragCoord.x<uCut) discard; vec3 n=normalize(vN); float d=dot(n,normalize(vec3(-.5,.6,.6))), k=smoothstep(-.4,.5,d); vec3 c=mix(vec3(.34,.19,.08),vec3(.86,.60,.26),k)+vec3(.5,.4,.25)*smoothstep(.82,.95,d); vec3 h=mix(vec3(.95,.55,.12),vec3(1.,.93,.62),k); c=mix(c,h,vO)+vec3(.9,.6,.2)*vO*.2; c*=mix(.35,1.,smoothstep(-.1,.35,n.z))*mix(1.,mix(.42,1.,vO),uDark); gl_FragColor=vec4(c,1.); }" }), NR);
  const tg = new THREE.CylinderGeometry(0.125, 0.125, 1.2, 16, 28, true).translate(0, -2.3, 0); tg.setAttribute("aOn", tOn); tg.setAttribute("aRy", tRy);
  const tubes = new THREE.InstancedMesh(tg, new THREE.ShaderMaterial({ uniforms: { uCut: cut, uDark, uTube: { value: 1 } }, vertexShader: RV,
    fragmentShader: "uniform float uCut,uDark; varying float vO,vR; varying vec3 vN,vQ; void main(){ if(gl_FragCoord.x<uCut) discard; vec3 n=normalize(vN); vec3 c=mix(vec3(.38,.33,.32),vec3(.88,.80,.70),smoothstep(-.6,.6,n.x*-.8+.15)); c*=mix(.35,1.,smoothstep(.0,.6,n.z)); c+=.35*smoothstep(.06,.0,abs(n.x+.45)); c*=mix(1.,mix(.40,1.,vO),uDark); c=mix(c,vec3(1.,.72,.32),vO*.75*exp(-abs(vQ.y-vR)*3.)); gl_FragColor=vec4(c,1.); }" }), NR);
  for (const m of [rings, tubes]) { m.frustumCulled = false; bed.add(m); for (let i = 0; i < NR; i++) { M.setPosition(ringX(i), 0, RZ); m.setMatrixAt(i, M); } } g.rings = rings; g.tubes = tubes;
  const dk = new THREE.Mesh(new THREE.PlaneGeometry(7.5, 1.24), new THREE.ShaderMaterial({ uniforms: { uCut: cut }, vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }", fragmentShader: "uniform float uCut; varying vec2 v; void main(){ if(gl_FragCoord.x<uCut) discard; gl_FragColor=vec4(mix(vec3(.21,.12,.09),vec3(.10,.065,.07),v.y),1.); }" })); dk.position.set(-0.55, -2.32, 2.56); bed.add(dk); g.dark = dk; g.open = (k) => { win.uWin.value.set(lerp(-0.55, -0.12, k), lerp(-2.28, -2.29, k), lerp(3.72, 4.3, k), lerp(0.42, 0.64, k)); dk.scale.set(lerp(1, 1.08, k), lerp(1, 1.08, k), 1); dk.position.x = lerp(-0.55, -0.12, k); };
  const halo = Array.from({ length: NR }, (_, i) => { const m = glow("#ffb648", 0.9, { order: 9 }); m.material.depthTest = false; m.position.set(ringX(i), -2.28, 3.0); bed.add(m); return m; });

  /** height(x,z,i,j) → altezza; lit(x,z,i,j) → [r,g,b] luce aggiunta; on(i) → anello acceso 0..1; ao: quanto scurisce lo scavo */
  g.set = ({ height, mark, lit, on, ao = 1, castK = 1, sun = [-0.62, -0.78], slope = 0.62 }) => {
    for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const k = j * NX + i; T[k] = dead[k] ? F : height(colX(i), colZ(j), i, j); aTop.array[k] = T[k]; }
    for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) {
      const k = j * NX + i, y = T[k]; let shd = 0; // ombra portata: cammino verso la luce sopra le altre colonne
      for (let s = 1; s <= 7; s++) { const q = s * 1.05, a = Math.round(i + sun[0] * q), b = Math.round(j + sun[1] * q); if (a < 0 || b < 0 || a >= NX || b >= NZ) break; const over = T[b * NX + a] - (y + q * STEP * slope); if (over > 0) shd = Math.max(shd, clamp(over * 5) * castK); }
      let hi = 0, c = 0; for (const [a, b] of [[-3, 0], [3, 0], [0, -3], [0, 3], [2, 2], [-2, 2], [2, -2], [-2, -2]]) { const A = i + a, B = j + b; if (A < 0 || B < 0 || A >= NX || B >= NZ) continue; hi += clamp((T[B * NX + A] - y) * 1.5); c++; }
      aSh.array[k * 3] = shd; aSh.array[k * 3 + 1] = clamp(Math.max((hi / Math.max(1, c)) * 1.35 * ao + shd * 0.42 * ao, mark ? mark(colX(i), colZ(j), i, j) : 0), 0, 0.97); aSh.array[k * 3 + 2] = j === NZ - 1 || dead[k + NX] ? 1 : clamp((y - T[k + NX]) * 2.2); // quanto fianco si vede
      const L = lit ? lit(colX(i), colZ(j), i, j) : null; aLit.array[k * 3] = L ? L[0] : 0; aLit.array[k * 3 + 1] = L ? L[1] : 0; aLit.array[k * 3 + 2] = L ? L[2] : 0;
    }
    for (let i = 0; i < NR; i++) { const x = ringX(i), o = on ? on(x, i) : 0, y = g.win.y + (g.ringAt ? g.ringAt(x) : 0) + 0.06 * Math.sin(i * 2.4); aOn.array[i] = tOn.array[i] = o; aRy.array[i] = tRy.array[i] = y; halo[i].position.y = y; halo[i].set(0.5 * o); }
    for (const q of [aTop, aSh, aLit, aOn, aRy, tOn, tRy]) q.needsUpdate = true;
  };
  g.topAt = (i, j) => T[j * NX + i];
  g.aim = (tilt = 0, yaw = 0) => g.rotation.set((tilt * Math.PI) / 180, (yaw * Math.PI) / 180, 0);
  return g;
}
