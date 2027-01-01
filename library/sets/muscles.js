/* Il muscolo del letto 2150, ripetuto mille volte: tubo di gel chiaro, anello d'oro cavo che si riempie d'ambra come una tazza, colonnina d'avorio in cima.
   Una sola fisica: carico = gel schiacciato e panciuto; tazza piena = anello che stringe, gel alto; tazza vuota = gel afflosciato.
   Tutto in istanze: ogni muscolo ha posizione, altezza del gel e livello propri. Il raggio del gel vale 1, poi si scala con s. */
import { THREE, light, motes, lerp, clamp } from "../assets/js/otto-set.js";
export const SEAT = 0.3; // quanto sta sopra il gel la sede della colonnina
const HEAD = `attribute vec3 iP; attribute vec4 iA; attribute vec4 iB; uniform float uOut,uPx,uT; varying vec3 vN,vV,vQ; varying vec4 vA,vB; varying float vD,vU;
  float cupR(){ return 1.-.16*iA.y+.05*iA.z; }
  void put(vec3 p, vec3 n){ vA=iA; vB=iB; vN=n; vec4 w=modelMatrix*vec4(p*iB.w+iP,1.); vV=normalize(cameraPosition-w.xyz); vec4 mv=viewMatrix*w; if(uOut>0.){ vec3 q=normalize(mat3(viewMatrix)*mat3(modelMatrix)*n); mv.xy+=normalize(q.xy+1e-5)*uOut*uPx*-mv.z; mv.z-=.02; } vD=-mv.z; gl_Position=projectionMatrix*mv; if(iB.w<.001) gl_Position=vec4(2.,2.,2.,1.); }`;
const GEL = HEAD + `float rad(float y){ float d=y-.5*iA.x, u=clamp(y/iA.x,0.,1.); return (1.-.34*iA.y*exp(-d*d/.62))*(1.-.10*pow(abs(u*2.-1.),6.))+.46*iA.z*(exp(-pow((d-1.35)/.85,2.))+exp(-pow((d+1.35)/.85,2.)))*(1.-pow(abs(u*2.-1.),4.)); }
  void main(){ float y=position.y*iA.x, r=rad(y), dr=(rad(y+.03)-rad(y-.03))/.06; vec3 n=normalize(vec3(normal.x,-dr,normal.z)); vQ=vec3(position.x,y,position.z); vU=y-.5*iA.x; put(vec3(position.x*r,y,position.z*r),n); }`;
const CUP = HEAD + `void main(){ float k=cupR(); vQ=position; vU=0.; vec3 p=position; p.xz*=k; p.y+=.5*iA.x; put(p,normal); }`;
const LID = HEAD + `void main(){ float k=cupR(); vQ=position; vU=0.; vec3 p=position; p.xz*=k; p.y=.5*iA.x+mix(-.84,.86,iA.w)-.02*(1.-iA.w)+.03*sin(atan(position.z,position.x)*2.+uT*4.); put(p,vec3(0.,1.,0.)); }`;
const COL = HEAD + `uniform float uSeat; void main(){ vQ=position; vU=position.y; vec3 p=position; p.y=iA.x+${SEAT}+(position.y>.5?iB.z+(position.y-1.):position.y*(position.y<0.?uSeat:1.)); if(iB.z<.01) p=vec3(0.); put(p,normal); }`;
const CAP = HEAD + `void main(){ vQ=position; vU=9.; vec3 p=position; float r=.80; p.xz*=r; p.y=iA.x+.06*(1.-dot(position.xz,position.xz)); put(p,normalize(vec3(position.x*.5,1.,position.z*.5))); }`;
const F0 = `uniform vec3 uKeyCol,uShade,uFogCol; uniform vec2 uFog; uniform vec3 uK; uniform float uAmb,uT; varying vec3 vN,vV,vQ; varying vec4 vA,vB; varying float vD,vU;
  float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5);} float kl(vec3 n){ float d=dot(n,normalize(uK)); return smoothstep(-.25,.15,d)*.55+smoothstep(.42,.80,d)*.45; }
  void done(vec3 c){ c*=vB.y; c=mix(c,uFogCol,smoothstep(uFog.x,uFog.y,vD)); gl_FragColor=vec4(c,1.); }
  const vec3 A0=vec3(.74,.25,.02), A1=vec3(1.,.60,.10), A2=vec3(1.,.90,.52);`;
const fGel = F0 + `void main(){ vec3 N=normalize(vN), V=normalize(vV); float f=1.-max(dot(N,V),0.), k=kl(N); vec3 c=mix(vec3(.50,.46,.45),vec3(.90,.87,.80),k*.7+.3*smoothstep(.9,.1,f)); c=mix(c,vec3(.25,.19,.20),smoothstep(.45,1.,f)*.9);
  vec2 g=vec2(atan(vQ.x,vQ.z)*2.6,vQ.y*1.5-uT*.16), id=floor(g), q=fract(g)-.5; q+=(vec2(h(id),h(id+5.))-.5)*.6; float r=.09+.13*h(id+9.), b=step(.60,h(id+2.))*step(vU,8.), d=length(q); c+=b*(.30*smoothstep(r,r-.03,d)*smoothstep(r-.09,r-.02,d)+.25*smoothstep(.06,.02,length(q+vec2(.06,-.07))))*(1.-f);
  vec3 H=normalize(normalize(uK)+V); c+=vec3(1.,.96,.88)*smoothstep(.965,.985,dot(N,H))*.6; c+=vec3(.9,.85,.75)*smoothstep(.10,.03,abs(N.x+.58))*.28*step(0.,N.z);
  c+=vec3(.42,.20,.05)*vA.z*exp(-pow((abs(vU)-1.35)/.9,2.))*.35; c=mix(c,A1,exp(-vU*vU*.45)*(.18*vA.w+.55*vB.x)); done(c*mix(uShade,uKeyCol,.5+.5*k)*uAmb+A1*vB.x*exp(-vU*vU*.3)*.35); }`;
const fCup = F0 + `void main(){ vec3 N=normalize(vN), V=normalize(vV); if(!gl_FrontFacing) N=-N; float a=atan(vQ.x,vQ.z), L=mix(-.84,.86,vA.w), wl=L+.035*sin(a*2.+uT*4.)*(1.-smoothstep(.97,1.,vA.w)), f=1.-max(dot(N,V),0.), y=vQ.y; float am=smoothstep(.012,-.012,y-wl)*step(.004,vA.w);
  vec3 g=mix(vec3(.13,.085,.085),vec3(.34,.25,.22),kl(N)*.8); g=mix(g,vec3(.42,.36,.33),smoothstep(.55,.95,f)*.6); vec3 m=mix(A0,A1,smoothstep(-1.,.3,y-wl+.6)); vec2 q=vec2(a*3.,y*3.5-uT*.5), id=floor(q); q=fract(q)-.5; float b=step(.72,h(id))*smoothstep(.16,.10,length(q)); m=mix(m,A2,b*.55); m=mix(m,A2,smoothstep(.13,.02,abs(y-wl+.05))*.95); m=mix(m,A2,vB.x*.45); m*=mix(.80,1.10,smoothstep(1.,.2,f));
  vec3 c=mix(g*mix(uShade,uKeyCol,.7)*uAmb,m,am); for(int i=1;i<4;i++){ float ty=mix(-.84,.86,float(i)*.25); float s=smoothstep(.022,.008,abs(y-ty))*step(.35,fract(a*1.592+.1)); c=mix(c,vec3(.86,.60,.24),s*.55); }
  vec3 H=normalize(normalize(uK)+V); c+=vec3(1.,.95,.85)*(smoothstep(.95,.975,dot(N,H))*.55+smoothstep(.07,.02,abs(N.x+.62))*step(0.,N.z)*.28+smoothstep(.05,.01,abs(N.x-.70))*step(0.,N.z)*.16); done(c); }`;
const fLid = F0 + `void main(){ float r=length(vQ.xz); vec3 e=mix(vec3(.07,.04,.045),vec3(.12,.075,.07),smoothstep(1.,1.5,r)); vec3 m=mix(A1,A2,.35+.35*sin(r*18.-uT*5.)*.4+.5*vB.x); done(mix(e,m,step(.02,vA.w))); }`;
const fRim = F0 + `void main(){ vec3 N=normalize(vN), V=normalize(vV); float k=kl(N); vec3 c=mix(vec3(.44,.23,.07),vec3(1.,.78,.36),k); vec3 H=normalize(normalize(uK)+V); c+=vec3(1.,.95,.75)*smoothstep(.90,.97,dot(N,H))*.6; c=mix(c,vec3(.24,.12,.06),smoothstep(.7,.98,1.-max(dot(N,V),0.))*.6); done(c*mix(uShade,uKeyCol,.6+.4*k)*uAmb+A1*vB.x*.30); }`;
const fCol = F0 + `void main(){ vec3 N=normalize(vN), V=normalize(vV); float k=kl(N); float seat=step(vU,.14); vec3 c=mix(vec3(.60,.46,.42),vec3(1.,.955,.86),k); vec3 g=mix(vec3(.44,.23,.07),vec3(1.,.78,.36),k); c=mix(c,g,seat); c=mix(c,c*vec3(.62,.50,.48),smoothstep(.62,1.,1.-max(dot(N,V),0.))*.7); done(c*mix(uShade,uKeyCol,.45+.55*k)*uAmb+A1*vB.x*.16*smoothstep(.6,-.2,N.y)); }`;
const fInk = `uniform vec3 uFogCol; uniform vec2 uFog; varying float vD; void main(){ gl_FragColor=vec4(mix(vec3(.13,.075,.075),uFogCol,smoothstep(uFog.x,uFog.y,vD)),1.); }`;

const inst = (g, N, A) => { const q = new THREE.InstancedBufferGeometry(); q.index = g.index; for (const k of ["position", "normal"]) q.setAttribute(k, g.attributes[k]); for (const k in A) q.setAttribute(k, A[k]); q.instanceCount = N; return q; };
const join = (...L) => { const pos = [], nor = [], idx = []; for (const g0 of L) { const g = g0.index ? g0 : g0, o = pos.length / 3; pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array); for (const i of g.index.array) idx.push(i + o); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g; };

/** Nebbia, luce e tempo in comune per tutti i pezzi di una stessa sala. */
export const hallUniforms = () => ({ ...light, uK: { value: new THREE.Vector3(-0.5, 0.62, 0.62) }, uFogCol: { value: new THREE.Color("#1a1216") }, uFog: { value: new THREE.Vector2(34, 62) }, uT: { value: 0 }, uPx: { value: (2 * 9.6) / 30 / 1920 }, uOut: { value: 0 }, uSeat: { value: 0 } }); // uSeat 1: la sede entra nel gel (per chi guarda di lato, da vicino)

/** N muscoli. fine: tante facce e contorno; altrimenti leggeri, per il fondo. set(i,{x,y,z,H,k,bul,lvl,glow,dim,col,s}), poi commit(t). */
export function makeMuscles(N, U, { fine = true, line = 5 } = {}) {
  const G = new THREE.Group(), at = (n) => new THREE.InstancedBufferAttribute(new Float32Array(N * n), n), A = { iP: at(3), iA: at(4), iB: at(4) }, sg = fine ? 44 : 14, V2 = (a, b) => new THREE.Vector2(a, b);
  const gel = new THREE.CylinderGeometry(1, 1, 1, sg, fine ? 40 : 14, true).translate(0, 0.5, 0);
  const cup = new THREE.LatheGeometry(Array.from({ length: fine ? 9 : 4 }, (_, i, a = fine ? 8 : 3) => { const y = -0.92 + (1.84 * i) / a; return V2(1.44 + 0.12 * (1 - y * y), y); }), sg);
  const rim = join(new THREE.TorusGeometry(1.45, 0.115, fine ? 12 : 6, sg).rotateX(Math.PI / 2).translate(0, 0.95, 0), new THREE.TorusGeometry(1.43, 0.135, fine ? 12 : 6, sg).rotateX(Math.PI / 2).translate(0, -0.95, 0));
  const lid = new THREE.RingGeometry(0.62, 1.46, sg, 1).rotateX(-Math.PI / 2);
  // la sede è un tappo: scende dentro il gel, così fra gel e colonnina non c'è mai aria
  const col = new THREE.LatheGeometry([V2(0.001, -0.5), V2(0.95, -0.5), V2(1.0, -0.42), V2(1.0, 0), V2(1.16, 0), V2(1.2, 0.04), V2(1.2, 0.1), V2(1.1, 0.14), V2(1.08, 0.18), V2(1.08, 0.72), ...Array.from({ length: fine ? 8 : 4 }, (_, i, a = fine ? 7 : 3) => V2(Math.max(0.001, 1.08 * Math.cos((i / a) * Math.PI / 2)), 0.72 + 0.28 * Math.sin((i / a) * Math.PI / 2)))], sg);
  const put = (g, v, f, o = {}) => { const m = new THREE.Mesh(inst(g, N, A), new THREE.ShaderMaterial({ vertexShader: v, fragmentShader: f, uniforms: U, ...o })); m.frustumCulled = false; G.add(m); return m; };
  if (fine) for (const [g, v, w] of [[gel, GEL, line], [cup, CUP, line], [rim, CUP, line], [col, COL, line]]) put(g, v, fInk, { side: THREE.BackSide, uniforms: { ...U, uOut: { value: w } } });
  put(gel, GEL, fGel); put(new THREE.CircleGeometry(1.14, sg).rotateX(-Math.PI / 2), CAP, fGel); put(cup, CUP, fCup, { side: THREE.DoubleSide }); put(rim, CUP, fRim); put(lid, LID, fLid, { side: THREE.DoubleSide }); G.col = put(col, COL, fCol);
  const S = Array.from({ length: N }, () => ({})), halo = motes(N, "#ff9d2e", (i) => { const q = S[i]; return q.glow > 0.01 && q.s ? [q.x, q.y + 0.5 * q.H * q.s, q.z + 1.2 * q.s, 7.5 * q.s, 0.62 * q.glow * q.dim] : [0, 0, 0, 0.001, 0]; }, { order: 14 }); G.add(halo); G.S = S;
  G.set = (i, { x = 0, y = 0, z = 0, H = 5, k = 0, bul = 0, lvl = 0, glow = 0, dim = 1, col: c = 2, s = 1 }) => { A.iP.setXYZ(i, x, y, z); A.iA.setXYZW(i, H, k, bul, clamp(lvl)); A.iB.setXYZW(i, glow, dim, c, s); Object.assign(S[i], { x, y, z, H, s, glow, dim, k }); };
  /** altezza della cima della colonnina, e altezza che deve avere il gel perché la cima stia a quota top */
  G.commit = (t) => { for (const a in A) A[a].needsUpdate = true; halo.draw(t); };
  return G;
}
export const gelFor = (top, y0, col, s = 1) => Math.max(1.6, (top - y0) / s - SEAT - col);

/** Fili d'oro tra due tazze. set(i,{a,b,sag,r,head,tail,on}): la luce occupa il tratto tra tail e head (0..1). */
export function makeThreads(N, U, { seg = 28, line = 3 } = {}) {
  const G = new THREE.Group(), at = (n) => new THREE.InstancedBufferAttribute(new Float32Array(N * n), n), A = { iA: at(3), iB: at(3), iF: at(4), iS: at(1) };
  const V = `attribute vec3 iA,iB; attribute vec4 iF; attribute float iS; uniform float uOut,uPx; varying vec3 vN,vV; varying vec4 vF; varying float vU,vD,vG; vec3 c(float u){ return mix(iA,iB,u)-vec3(0.,iS*4.*u*(1.-u),0.); }
    void main(){ float u=position.y; vec3 p=c(u), t=normalize(c(u+.01)-c(u-.01)), a=normalize(cross(t,vec3(.02,1.,.03))), b=cross(a,t); vec3 n=normalize(a*normal.x+b*normal.z); float lit=smoothstep(iF.y-.04,iF.y+.02,u)*smoothstep(iF.x+.01,iF.x-.01,u)*step(iF.y,iF.x-.001); float r=iF.z*(1.+1.5*lit+1.6*lit*exp(-pow((u-iF.x+.05)*14.,2.))); vG=lit; vF=iF; vU=u; vN=n; vec4 w=modelMatrix*vec4(p+n*r,1.); vV=normalize(cameraPosition-w.xyz); vec4 mv=viewMatrix*w; if(uOut>0.){ vec3 q=normalize(mat3(viewMatrix)*mat3(modelMatrix)*n); mv.xy+=normalize(q.xy+1e-5)*uOut*uPx*-mv.z; mv.z-=.02; } vD=-mv.z; gl_Position=projectionMatrix*mv; if(iF.z<.001) gl_Position=vec4(2.,2.,2.,1.); }`;
  const g = new THREE.CylinderGeometry(1, 1, 1, 8, seg, true).translate(0, 0.5, 0), mk = (f, o = {}) => { const m = new THREE.Mesh(inst(g, N, A), new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: f, uniforms: U, ...o })); m.frustumCulled = false; G.add(m); };
  if (line) mk(fInk, { side: THREE.BackSide, uniforms: { ...U, uOut: { value: line } } });
  mk(`uniform vec3 uFogCol; uniform vec2 uFog; uniform float uT; varying vec3 vN,vV; varying vec4 vF; varying float vU,vD,vG; void main(){ vec3 N=normalize(vN); float k=smoothstep(-.3,.7,dot(N,normalize(vec3(-.4,.7,.5)))); vec3 c=mix(vec3(.50,.28,.10),vec3(1.,.80,.42),k); vec3 a=mix(vec3(1.,.55,.08),vec3(1.,.93,.60),.45+.55*sin(vU*30.-uT*24.)); c=mix(c,a,vG); c=mix(c*vF.w,uFogCol,smoothstep(uFog.x,uFog.y,vD)); gl_FragColor=vec4(c,1.); }`);
  G.set = (i, { a = [0, 0, 0], b = [0, 0, 0], sag = 0.3, r = 0, head = 0, tail = 0, on = 1 }) => { A.iA.setXYZ(i, ...a); A.iB.setXYZ(i, ...b); A.iF.setXYZW(i, head, tail, r, on); A.iS.setX(i, sag); }; G.commit = () => { for (const k in A) A[k].needsUpdate = true; }; G.N = N; return G;
}
/** Dove si trova la luce lungo un filo, per scintille e aloni. */
export const alongThread = (a, b, sag, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - sag * 4 * u * (1 - u), lerp(a[2], b[2], u)];
