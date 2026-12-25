// Shared toon toolkit (same look as novy-god-video): materials with ink outlines, bones, hands with fingers, characters.
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const V = (x, y, z) => new T.Vector3(x, y, z), PI = Math.PI, sin = Math.sin, cos = Math.cos, exp = Math.exp;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = x => (x = cl(x), x * x * (3 - 2 * x)), mix = (a, b, u) => a + (b - a) * u;
const PX = window.PX || 1, WW = (window.OUTW || 720) * PX, HH = (window.OUTH || 1280) * PX;
const R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(WW, HH, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap;
const S = new T.Scene(); S.background = new T.Color('#2b2140'); const cam = new T.PerspectiveCamera(50, WW / HH, .05, 60);
// ---- materials
const ramp = new T.DataTexture(new Uint8Array([178, 178, 215, 255, 255, 255]), 6, 1, T.RedFormat); ramp.minFilter = ramp.magFilter = T.NearestFilter; ramp.needsUpdate = true;
const mats = {}, toon = c => mats[c] || (mats[c] = new T.MeshToonMaterial({ color: c, gradientMap: ramp })), flat = c => mats['f' + c] || (mats['f' + c] = new T.MeshBasicMaterial({ color: c }));
const ink = new T.ShaderMaterial({ side: T.BackSide, uniforms: { w: { value: new T.Vector2(2.7 * PX / WW * 2, 2.7 * PX / HH * 2) } },
  vertexShader: 'uniform vec2 w;void main(){vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);vec3 n=normalize(normalMatrix*normal);vec2 q=normalize((projectionMatrix*vec4(n,0.)).xy+1e-5);p.xy+=q*w*p.w;gl_Position=p;}',
  fragmentShader: 'void main(){gl_FragColor=vec4(.115,.06,.09,1.);}' });
function M(geo, color, par, { out = true, sh = true, basic = false } = {}) {
  const m = new T.Mesh(geo, color.isMaterial ? color : basic ? flat(color) : toon(color)); m.castShadow = sh && !basic; m.receiveShadow = !basic;
  if (out) m.add(new T.Mesh(geo, ink)); par && par.add(m); return m;
}
const G = p => { const g = new T.Group(); p && p.add(g); return g; }, at = (m, x, y, z) => (m.position.set(x, y, z), m);
const ball = (r, c, p, o) => M(new T.SphereGeometry(r, 24, 16), c, p, o), box = (x, y, z, r, c, p, o) => M(r ? new RoundedBoxGeometry(x, y, z, 4, r) : new T.BoxGeometry(x, y, z), c, p, o);
const cyl = (a, b, h, c, p, o) => M(new T.CylinderGeometry(a, b, h, 28), c, p, o), lathe = (pts, c, p, o) => M(new T.LatheGeometry(pts.map(q => new T.Vector2(...q)), 32), c, p, o);
function sup(rx, ry, rz, e, taper = 0, f) {
  const g = new T.SphereGeometry(1, 48, 32), a = g.attributes.position, pw = v => Math.sign(v) * Math.abs(v) ** e;
  for (let i = 0; i < a.count; i++) { const y = pw(a.getY(i)), k = 1 + taper * y; let q = [pw(a.getX(i)) * rx * k, y * ry, pw(a.getZ(i)) * rz * k]; if (f) q = f(...q); a.setXYZ(i, ...q); }
  g.computeVertexNormals(); return g;
}
const boneG = {};
function bone(r1, r2, c, p) { const k = r1 + '_' + r2, g = boneG[k] || (boneG[k] = new T.CylinderGeometry(r2, r1, 1, 20).translate(0, .5, 0)); const m = M(g, c, p), e = ball(r2, c, p); m.end = e; return m; }
const UP = V(0, 1, 0);
function setBone(m, a, b) { const d = b.clone().sub(a), l = d.length() || 1e-3; m.position.copy(a); m.quaternion.setFromUnitVectors(UP, d.divideScalar(l)); m.scale.set(1, l, 1); m.end.position.copy(b); }
// ---- hand: palm + thumb + four fingers with two joints each. Fingers along +y, palm looks to +z.
function hand(side, skin, par) {
  const h = G(par), p = M(sup(.082, .085, .046, .7), skin, h); p.position.y = .06; h.f = [];
  const dig = (x, y, l, r, z) => { const a = G(h); at(a, x, y, 0); a.rotation.order = 'ZXY'; a.rz = z; const q = M(new T.CapsuleGeometry(r, l, 5, 12).translate(0, l / 2, 0), skin, a), b = G(a); b.position.y = l; M(new T.CapsuleGeometry(r * .95, l * .85, 5, 12).translate(0, l * .42, 0), skin, b); a.k = b; h.f.push(a); };
  dig(-side * .075, .03, .06, .027, side * .75);
  [[.055, .125, .062, .16], [.019, .135, .07, .04], [-.018, .132, .066, -.06], [-.054, .118, .052, -.18]].forEach(([x, y, l, z]) => dig(-side * x, y, l, .0235, side * z));
  h.set = (pos, f, n, curl, spread = 1) => {
    const y = f.clone().normalize(), z = n.clone().addScaledVector(y, -n.dot(y)).normalize(), x = y.clone().cross(z); h.position.copy(pos); h.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z));
    h.f.forEach((a, i) => { const c = curl[i]; if (i) { a.rotation.set(c * 1.55, 0, a.rz * spread * (1 - c * .8)); a.k.rotation.x = c * 1.7; } else { a.rotation.set(c * .9, 0, a.rz * (1 - c * .55)); a.k.rotation.set(c * .5, 0, -side * c * .9); } });
  }; return h;
}
// ---- people
const HZ = 2.03, FZ = .335;
function person(o) {
  const p = { o }, root = p.root = G(S); p.body = G(root); p.body.position.y = .75; const B = G(p.body); B.position.y = -.75;
  p.leg = [-1, 1].map(s => ({ s, a: bone(.15, .135, o.pants, root), b: bone(.135, .12, o.pants, root), f: M(sup(.13, .09, .22, .7), o.shoe || '#2a2230', root) }));
  M(sup(.37 * (o.fat || 1), .46, .24 * (o.fat || 1), .62, -.06), o.top, B).position.y = 1.15;
  if (o.collar) for (const s of [-1, 1]) { const c = box(.17, .075, .035, .014, o.collar, B); at(c, s * .085, 1.545, .25); c.rotation.z = -s * .45; }
  if (o.stripe) for (const y of [1.02, 1.2, 1.38]) { const c = M(sup(.378 * (o.fat || 1), .035, .248 * (o.fat || 1), .62), o.stripe, B, { out: false }); c.position.y = y; }
  if (o.apron) { at(box(.42, .5, .03, .014, o.apron, B), 0, 1.08, .245); }
  if (o.beads) for (let i = -4; i <= 4; i++) at(ball(.032, o.beads, B), i * .055, 1.5 - .1 * cos(i / 4 * 1.45), .235 - Math.abs(i) * .006);
  if (o.shawl) { const c = M(sup(.45, .2, .31, .75, -.25), o.shawl, B); c.position.y = 1.43; }
  p.arm = [-1, 1].map(s => ({ s, sh: V(s * (o.sw || .33), 1.45, 0), a: bone(.125, .11, o.top, B), b: bone(o.long ? .11 : .088, o.long ? .085 : .066, o.long ? o.top : o.skin, B), j: at(ball(.13, o.top, B), s * (o.sw || .33), 1.45, 0), h: hand(s, o.skin, B) }));
  if (o.watch) { p.watch = G(p.arm[1].b); const w = cyl(.088, .088, .05, '#22222c', p.watch); }
  const H = p.head = G(p.body); H.position.y = .8; const F = G(H); F.position.y = -1.55; p.F = F;
  M(sup(.45, .5, .33, .5, .03), o.skin, F).position.y = HZ; for (const s of [-1, 1]) { const e = ball(.085, o.skin, F); e.scale.set(.7, 1.15, .8); at(e, s * .455, HZ - .02, 0); }
  o.hair(F, o); at(M(new T.SphereGeometry(.052, 20, 14), o.nose || o.skin, F), 0, HZ - .05, FZ + .035);
  p.eye = [-1, 1].map(s => {
    const g = G(F); at(g, s * .178, HZ + .085, FZ - .003); const w = M(sup(.116, .1, .025, .75), '#ffffff', g, { sh: false }), pu = G(g); pu.position.z = .02;
    const d = (r, c, z) => { const m = M(new T.CircleGeometry(r, 28), c, pu, { out: false, basic: true }); m.position.z = z; return m; }; d(.064, o.iris || '#5a3a22', .008); d(.037, '#160d12', .011); at(d(.017, '#ffffff', .014), -.022, .026, .014);
    const lid = M(sup(.126, .1, .034, .75), o.lid || o.skin, g); const bg = G(F), b = M(new T.CapsuleGeometry(.021, .13, 4, 10).rotateZ(PI / 2), o.brow || o.hc, bg); return { s, g, w, pu, lid, b: bg };
  });
  for (const s of [-1, 1]) { const m = M(new T.CircleGeometry(.058, 24), '#ef8a78', F, { out: false, basic: true }); m.scale.y = .62; at(m, s * .31, HZ - .125, FZ + .004); m.rotation.y = s * .25; }
  if (o.glasses) for (const s of [-1, 1]) { const m = M(new T.TorusGeometry(.135, .013, 8, 36), o.glasses, F, { out: false }); at(m, s * .178, HZ + .08, FZ + .05); if (s > 0) { const c = cyl(.012, .012, .1, o.glasses, F, { out: false }); c.rotation.z = PI / 2; at(c, 0, HZ + .09, FZ + .05); } }
  if (o.freckles) for (const s of [-1, 1]) for (const [x, y] of [[.27, -.06], [.32, -.075], [.295, -.1]]) at(M(new T.CircleGeometry(.009, 10), '#b9693f', F, { out: false, basic: true }), s * x, HZ + y, FZ + .008);
  const mk = c => { const g = new T.BufferGeometry(), n = 25; g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 2 * 3), 3)); const ix = []; for (let i = 0; i < n - 1; i++) ix.push(i, i + n, i + 1, i + 1, i + n, i + n + 1); g.setIndex(ix); const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: c, side: T.DoubleSide })); m.frustumCulled = false; F.add(m); return m; };
  p.mouth = [mk('#1d0f17'), mk('#6d1826'), mk('#ffffff'), mk('#e8707a')]; if (o.extra) o.extra(F, p);
  if (o.scale) root.scale.setScalar(o.scale); return p;
}
function drawMouth(p, o, sm, w) { // o open 0..1, sm smile -1..1, w width
  const W = .155 * w, y0 = HZ - .185, n = 25, Z = FZ + .012, arch = Math.max(0, -sm) * .05;
  const top = u => y0 + sm * .045 * u * u + arch * (1 - u * u) + .045 * o * (1 - u * u), bot = u => y0 + sm * .045 * u * u + arch * (1 - u * u) - (.17 * o + .012) * (1 - Math.abs(u) ** 2.5);
  const put = (m, f, z, vis = true) => { m.visible = vis; const a = m.geometry.attributes.position; for (let i = 0; i < n; i++) { const u = i / (n - 1) * 2 - 1, [x, t, b] = f(u); a.setXYZ(i, x, t, z); a.setXYZ(i + n, x, b, z); } a.needsUpdate = true; };
  put(p.mouth[0], u => [u * (W + .014), top(u) + .013, bot(u) - .013], Z); put(p.mouth[1], u => [u * W, top(u), bot(u)], Z + .004, o > .05);
  put(p.mouth[2], u => [u * W * .86, top(u * .86), Math.max(bot(u * .86), top(u * .86) - .034)], Z + .008, o > .18); put(p.mouth[3], u => [u * W * .55, Math.min(top(u), bot(u * .55) + .06 * o * (1 - u * u)), bot(u * .55)], Z + .007, o > .3);
}
const hairCap = (F, o, w = .475, back = .34) => { M(sup(w, .2, .36, .5, 0, (x, y, z) => [x, y + (y < 0 ? .018 * sin(x * 14) : .02 * sin(x * 9)), z]), o.hc, F).position.set(0, HZ + .37, -.035); M(sup(w, back, .23, .5), o.hc, F).position.set(0, HZ + .13, -.16); };
const spikes = (F, o, L) => L.forEach(([x, z, h, a]) => { const m = M(new T.ConeGeometry(.07, h, 12), o.hc, F); at(m, x, HZ + .6 + h * .42, z); m.rotation.z = a; });
const santa = (F, tilt = .12) => { const g = G(F); at(g, 0, HZ + .44, -.02); g.rotation.z = tilt; const b = M(sup(.49, .085, .4, .6), '#fbf6ee', g); const c = M(new T.ConeGeometry(.42, .62, 28), '#d8343c', g); c.position.y = .33; c.scale.z = .82; const k = M(new T.ConeGeometry(.17, .42, 20), '#d8343c', g); at(k, .2, .62, 0); k.rotation.z = -1.75; at(ball(.1, '#fbf6ee', g), .44, .56, 0); };
export { T, V, PI, sin, cos, exp, cl, ss, mix, R, S, cam, WW, HH, PX, ramp, toon, flat, ink, M, G, at, ball, box, cyl, lathe, sup, bone, setBone, UP, hand, HZ, FZ, person, drawMouth, hairCap };
