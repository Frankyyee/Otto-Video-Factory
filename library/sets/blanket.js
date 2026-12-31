/* Coperta vera: una superficie che si appoggia su ciò che trova sotto, scende dal bordo e, se scivola, finisce a terra a pieghe. */
import { THREE, light, smooth, lerp, clamp } from "../assets/js/otto-set.js";
export function makeBlanket({ nu = 110, nv = 72 } = {}) {
  const n = (nu + 1) * (nv + 1), g = new THREE.BufferGeometry(), P = new THREE.BufferAttribute(new Float32Array(n * 3), 3), U = new THREE.BufferAttribute(new Float32Array(n * 4), 4), idx = [];
  g.setAttribute("position", P); g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute("aU", U);
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + nu + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); } g.setIndex(idx);
  const uSeam = { value: 1e5 }, uGlow = { value: new THREE.Color("#000") }, uHem = { value: 0 }, uTone = { value: 0 }; // uHem: luce calda sul bordo e sul profilo; uTone: stoffa spenta, che non ruba lo sguardo
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...light, uSeam, uGlow, uHem, uTone },
    vertexShader: "attribute vec4 aU; varying vec4 vU; varying vec3 vN,vV; void main(){ vU=aU; vN=normalize(normal); vec4 w=modelMatrix*vec4(position,1.); vV=normalize(transpose(mat3(modelMatrix))*(cameraPosition-w.xyz)); gl_Position=projectionMatrix*viewMatrix*w; }",
    fragmentShader: `uniform vec3 uKeyCol,uShade,uRim,uGlow; uniform float uAmb,uSeam,uRimAmt,uHem,uTone; varying vec4 vU; varying vec3 vN,vV; void main(){ if(gl_FragCoord.x>uSeam) discard; vec3 n=normalize(vN); vec3 v=normalize(vV); if(dot(n,v)<0.) n=-n;
      float d=dot(n,normalize(vec3(-.5,.75,.38))); float k=smoothstep(-.15,.2,d)*.55+smoothstep(.45,.85,d)*.45; vec2 e=abs(fract(vec2(vU.x*1.15+vU.y*1.15,vU.x*1.15-vU.y*1.15))-.5); float st=smoothstep(.05,.0,min(e.x,e.y));
      vec3 c=mix(vec3(.13,.29,.33),vec3(.38,.62,.60),k); c=mix(c,c*.62,st); c+=.07*smoothstep(.10,.25,min(e.x,e.y))*k;
      c=mix(c,mix(vec3(.235,.225,.225),vec3(.47,.44,.42),k)*(1.-.16*st),uTone); float ed=min(min(vU.z,vU.w),1.); if(ed<.26){ c=mix(vec3(.60,.34,.15),vec3(.93,.70,.38),k); if(ed>.225) c*=.45; c=mix(c,mix(vec3(.36,.27,.21),vec3(.60,.47,.35),k),uTone); c+=vec3(1.,.62,.24)*uHem*(.35+.65*k); } if(ed<.035) c=vec3(.165,.10,.09);
      c*=mix(uShade,uKeyCol,.35+.65*k)*uAmb*1.12; float f=1.-max(dot(n,v),0.); c+=uRim*uRimAmt*.30*smoothstep(.55,.85,f); c=mix(c,vec3(.10,.09,.12),smoothstep(.86,.97,f)*.85); c+=uGlow*(.3+.7*k); c+=vec3(1.,.70,.36)*uHem*(.75*smoothstep(.40,.78,f)+.10*k); gl_FragColor=vec4(c,1.); }` }));
  m.frustumCulled = false; m.seam = uSeam; m.hem = uHem; m.tone = uTone; m.glowCol = uGlow.value;
  /** a0,a1 da dove a dove; zb bordo dietro; ze bordo del letto; L lunghezza; slide quanto è scivolata; height(x,z) ciò su cui poggia; floor quota di terra */
  m.set = ({ a0, a1, zb, ze, L, slide = 0, out = 0.16, height, floor = -3.2, t = 0, wob = 0, shift = null, heap = 0 }) => {
    let o = 0; const flat = ze - zb;
    for (let j = 0; j <= nv; j++) { const s0 = (j / nv) * L, s = s0 + slide;
      for (let i = 0; i <= nu; i++, o++) {
        const x = lerp(a0, a1, i / nu), xe = Math.min(x - a0, a1 - x), hang = Math.max(0, s - flat), ye = height(x, ze) + 0.05, wall = ye - floor - 0.1; let y, z, X = x;
        if (hang <= 0) { z = zb + s + (shift ? shift(x, s) : 0); y = height(x, z) + 0.05 + 0.022 * Math.sin(x * 4.1 + z * 2.3) + 0.018 * Math.sin(x * 1.7 - z * 5); y -= 0.05 * smooth(0.18, 0, xe); }
        else if (hang < wall) { const r = Math.min(1, hang / 0.22); y = ye - hang + 0.06 * (1 - r); z = ze + out * Math.sin(r * 1.57) + 0.07 * smooth(0, 0.7, hang) * (1 + Math.sin(x * 5.2 + Math.sin(x * 1.7) * 1.4 + 0.5 * Math.sin(t * 1.3))); }
        else { const q = hang - wall; z = ze + out + 0.19 + q * 0.42 + 0.1 * Math.sin(x * 2.1); y = floor + 0.1 + 0.46 * Math.abs(Math.sin(q * 2.7 + 0.5 * Math.sin(x * 1.3))) * smooth(0, 0.35, q); X = x + 0.1 * Math.sin(q * 3 + x);
          if (heap > 0) { const m = (a0 + a1) / 2, u = (x - m) / (a1 - a0), w = Math.sin(u * 9 + q * 1.9), v = Math.sin(u * 17 - q * 2.6 + 1.3), pull = 0.80 + 0.10 * Math.sin(q * 1.7 + 0.6); X = lerp(X, m - 0.35 + (x - m) * pull + 0.22 * v + 0.35 * Math.sin(q * 1.1) , heap); z = lerp(z, ze + out + 0.25 + q * 0.40 + 0.34 * Math.sin(u * 5.2 + 0.8) + 0.16 * w - 0.5 * u * u, heap); y = lerp(y, floor + 0.09 + (0.30 + 0.16 * Math.sin(u * 4 + 2)) * Math.pow(Math.abs(Math.sin(q * 1.9 + 1.5 * u + 0.6 * w)), 1.3) * smooth(0, 0.3, q) + 0.10 * (1 + v) * smooth(0, 0.4, q), heap); } }
        P.setXYZ(o, X, y + (wob ? wob * Math.sin(x * 7 + z * 5 + t * 71) : 0), z); U.setXYZW(o, x, s0, xe, Math.min(s0, L - s0));
      } }
    P.needsUpdate = U.needsUpdate = true; g.computeVertexNormals();
  };
  return m;
}
