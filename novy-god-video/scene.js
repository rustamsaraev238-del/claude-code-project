// New Year table scene: 3D models drawn flat (toon shading + ink outlines). window.frame(t) draws the moment t (seconds).
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const V = (x, y, z) => new T.Vector3(x, y, z), PI = Math.PI, sin = Math.sin, cos = Math.cos, exp = Math.exp;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = x => (x = cl(x), x * x * (3 - 2 * x)), mix = (a, b, u) => a + (b - a) * u;
const PX = window.PX || 1, WW = 720 * PX, HH = 1280 * PX;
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
  p.arm = [-1, 1].map(s => ({ s, sh: V(s * .33, 1.45, 0), a: bone(.125, .11, o.top, B), b: bone(o.long ? .11 : .088, o.long ? .085 : .066, o.long ? o.top : o.skin, B), j: at(ball(.13, o.top, B), s * .33, 1.45, 0), h: hand(s, o.skin, B) }));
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
const P = {};
P.son = person({ skin: '#eeb489', top: '#d63a35', collar: '#fff6ea', pants: '#2c3f66', hc: '#33231f', iris: '#3f6f8f', watch: 1, hair: (F, o) => { hairCap(F, o); M(sup(.46, .13, .37, .6, .1, (x, y, z) => [x, y + .03 * sin(x * 7 + 1), z]), o.hc, F).position.set(.02, HZ + .52, 0); spikes(F, o, [[-.27, .08, .24, .55], [-.1, .14, .3, .2], [.09, .14, .27, -.2], [.28, .08, .26, -.6]]); } });
P.dad = person({ skin: '#e8a87c', top: '#3f6f58', long: 1, collar: '#f4ead8', pants: '#4a3b34', hc: '#5a3a28', fat: 1.13, brow: '#4a2d1e', hair: (F, o) => { hairCap(F, o, .47, .26); }, extra: F => { M(sup(.4, .19, .1, .62), '#5a3a28', F).position.set(0, HZ - .36, FZ - .06); for (const s of [-1, 1]) { const m = M(sup(.1, .04, .035, .8), '#5a3a28', F); at(m, s * .085, HZ - .125, FZ + .035); m.rotation.z = -s * .22; } } });
P.mom = person({ skin: '#f3bd98', top: '#a4376b', long: 1, pants: '#5b2446', hc: '#8a4526', beads: '#fff3d8', iris: '#3d7a55', lid: '#c98fb0', hair: (F, o) => { hairCap(F, o, .49, .5); for (const s of [-1, 1]) M(sup(.12, .42, .2, .7), o.hc, F).position.set(s * .46, HZ - .08, -.06); }, extra: F => { for (const s of [-1, 1]) at(ball(.035, '#ffd35c', F), s * .5, HZ - .2, .12); } });
P.bro = person({ skin: '#f2b88f', top: '#3b78c4', stripe: '#f7f3ea', pants: '#3b4a5a', hc: '#c98a3c', scale: .86, freckles: 1, iris: '#4a7fb5', hair: (F, o) => { hairCap(F, o); }, extra: F => santa(F, .1) });
P.sis = person({ skin: '#f6c3a0', top: '#7b58b8', long: 1, pants: '#7b58b8', hc: '#6b3a22', scale: .84, iris: '#7a4a2a', hair: (F, o) => { hairCap(F, o); for (const s of [-1, 1]) { at(ball(.055, '#ff6b8a', F), s * .5, HZ + .2, -.08); const m = M(sup(.12, .27, .12, .9, .3), o.hc, F); at(m, s * .62, HZ - .06, -.08); m.rotation.z = s * .25; } }, extra: F => { for (const s of [-1, 1]) { const a = M(new T.ConeGeometry(.06, .3, 12), '#8a5a34', F); at(a, s * .2, HZ + .68, 0); a.rotation.z = -s * .35; const b = M(new T.ConeGeometry(.035, .15, 10), '#8a5a34', F); at(b, s * .29, HZ + .7, 0); b.rotation.z = -s * 1.2; } } });
P.gran = person({ skin: '#ecb795', top: '#5f8aa8', long: 1, shawl: '#e9dcc6', pants: '#54506b', hc: '#d9d6dc', scale: .92, glasses: '#c79a3a', iris: '#5f7f95', brow: '#c4c0c8', hair: (F, o) => { hairCap(F, o, .48, .36); at(ball(.2, o.hc, F), 0, HZ + .66, -.12); } });
// ---- seats
const RT = 1.32, RS = 1.93, deg = PI / 180, seat = { son: 90, dad: -103, mom: -58, bro: 10, sis: 164, gran: 212 }, WHO = Object.keys(seat), posOf = {}, chairs = {};
for (const k of WHO) {
  const a = seat[k] * deg, r = RS + (k == 'bro' || k == 'sis' ? .05 : 0); posOf[k] = V(cos(a) * r, 0, sin(a) * r); P[k].yaw = Math.atan2(-cos(a), -sin(a)); const c = chairs[k] = G(S);
  at(box(.78, .09, .7, .03, '#9a5f38', c), 0, .6, 0); at(box(.78, 1.0, .08, .035, '#9a5f38', c), 0, 1.12, -.36); at(box(.56, .6, .05, .02, '#c94b45', c), 0, 1.16, -.31); for (const x of [-.32, .32]) for (const z of [-.28, .28]) at(box(.075, .6, .075, 0, '#7d4a2a', c), x, .3, z);
  c.position.copy(posOf[k]); c.rotation.y = P[k].yaw;
}
// ---- table and food
const TY = 1.0, tb = G(S); lathe([[RT + .1, TY - .42], [RT + .07, TY - .16], [RT + .05, TY - .03], [RT + .02, TY], [0, TY]], '#fbf3e6', tb); cyl(.16, .3, .95, '#7d4a2a', tb).position.y = .47;
{ const m = M(new T.RingGeometry(RT - .16, RT - .1, 64).rotateX(-PI / 2), '#d8343c', tb, { out: false }); m.position.y = TY + .004; m.castShadow = false; }
const F0 = (x, z) => { const g = G(tb); at(g, x, TY, z); return g; }, food = {};
for (const k of WHO) { const a = seat[k] * deg, g = F0(cos(a) * .98, sin(a) * .98); lathe([[0, .002], [.17, .002], [.26, .04], [.25, .05], [.17, .018], [0, .018]], '#ffffff', g); for (let i = 0; i < 3; i++) at(ball(.05, ['#7fae4e', '#f0a13c', '#f4e3b0'][i], g), .07 * cos(i * 2.1 + a), .06, .07 * sin(i * 2.1 + a)); }
{ // olivier salad, turkey, mandarins, herring under a fur coat, candles
  let g = F0(-.42, -.28); lathe([[0, .002], [.16, .002], [.29, .16], [.27, .17], [.15, .03], [0, .03]], '#7fc3d8', g); for (let i = 0; i < 26; i++) { const a = i * 2.4, r = .24 * Math.sqrt(i / 26); at(box(.075, .075, .075, .018, ['#f6e6b4', '#8dbb58', '#f08c3a', '#f3b3a0'][i % 4], g, { out: i % 2 == 0 }), r * cos(a), .2 - r * r * .9, r * sin(a)).rotation.set(i, i * 2, i); }
  g = F0(.1, .06); lathe([[0, .002], [.36, .002], [.43, .04], [.41, .05], [.35, .018], [0, .018]], '#e8edf2', g).scale.z = .75; M(sup(.27, .17, .19, .85), '#c9762e', g).position.y = .2; for (const s of [-1, 1]) { const l = M(sup(.13, .07, .07, .95, 0, (x, y, z) => [x, y * (1 - x * 2), z * (1 - x * 2)]), '#b9651f', g); at(l, .22, .2, s * .17); l.rotation.y = -s * .25; at(ball(.032, '#fff6e6', g), .37, .2, s * .21); }
  g = F0(.55, -.42); lathe([[0, .002], [.1, .002], [.24, .11], [.22, .12], [.1, .03], [0, .03]], '#d8a25a', g); for (const [x, y, z] of [[-.1, .13, .05], [.1, .13, .06], [0, .13, -.1], [0, .24, .01], [.02, .13, .13]]) { at(ball(.085, '#ff8f1f', g), x, y, z); at(box(.04, .012, .02, 0, '#4f8a3a', g, { out: false }), x, y + .086, z); }
  g = F0(-.62, .32); lathe([[0, .002], [.24, .002], [.28, .025], [.27, .035], [.23, .018], [0, .018]], '#ffffff', g); cyl(.21, .21, .07, '#f3dfae', g).position.y = .06; cyl(.21, .21, .07, '#b52a5e', g).position.y = .13; for (let i = 0; i < 6; i++) at(ball(.022, '#7fae4e', g, { out: false }), .13 * cos(i), .17, .13 * sin(i));
  food.flame = []; for (const [x, z] of [[-.12, -.62], [.62, .34]]) { g = F0(x, z); cyl(.07, .09, .05, '#d9a93c', g).position.y = .025; cyl(.035, .035, .26, '#d8343c', g).position.y = .17; const f = M(sup(.032, .07, .032, 1, -.4), '#ffc640', g, { out: false, basic: true }); f.position.y = .37; food.flame.push(f); }
}
const bottle = (c, l) => { const g = G(tb); lathe([[0, 0], [.095, .005], [.1, .05], [.1, .3], [.04, .43], [.035, .55], [.045, .56], [.045, .6], [0, .6]], c, g); cyl(.103, .103, .14, l, g, { out: false }).position.y = .19; cyl(.048, .048, .12, '#e4b43f', g).position.y = .55; return g; };
const bot = [at(bottle('#2f6b45', '#f3e3b8'), -.3, TY, .52), at(bottle('#2f6b45', '#f3e3b8'), .32, TY, .56), at(bottle('#8d2f3c', '#fff3e0'), -.86, TY, -.12)];
const glass = () => { const g = new T.Group(); const gl = new T.MeshToonMaterial({ color: '#dff1fb', gradientMap: ramp, transparent: true, opacity: .55, side: T.DoubleSide }); lathe([[0, 0], [.07, .005], [.012, .02], [.012, .13], [.05, .17], [.062, .33]], gl, g, { sh: false }); cyl(.055, .042, .12, '#ffcf55', g, { out: false }).position.y = .235; return g; };
const glassT = {}, glassH = {}, fork = () => { const g = new T.Group(); box(.022, .24, .012, 0, '#c9d2dc', g); at(box(.06, .02, .012, 0, '#c9d2dc', g, { out: false }), 0, .12, 0); for (const x of [-.024, 0, .024]) at(box(.012, .09, .012, 0, '#c9d2dc', g, { out: false }), x, .17, 0); return g; };
for (const k of WHO) { const a = (seat[k] + (k == 'son' ? -17 : 17)) * deg; glassT[k] = at(glass(), cos(a) * 1.02, TY, sin(a) * 1.02); tb.add(glassT[k]); const h = P[k].arm[0].h; glassH[k] = at(glass(), .0, .1, .075); glassH[k].rotation.z = PI / 2; glassH[k].position.x = .2; h.add(glassH[k]); }
const forkBro = at(fork(), .0, .08, .06), forkGran = at(fork(), .0, .08, .06); forkBro.rotation.z = forkGran.rotation.z = -PI / 2; P.bro.arm[0].h.add(forkBro); P.gran.arm[0].h.add(forkGran); const forkFall = fork(); S.add(forkFall);
// ---- room
const RH = 6.3, HR = 6.6, DX = 1.55, room = G(S), winM = new T.MeshBasicMaterial(), wallM = new T.MeshToonMaterial({ color: '#3f6d73', gradientMap: ramp }), plane = (w, h, m, p) => { const q = new T.Mesh(new T.PlaneGeometry(w, h), m); q.receiveShadow = true; p.add(q); return q; };
const walls = [0, 1, 2, 3].map(i => { const g = G(room); g.rotation.y = i * PI / 2; const w = G(g); w.position.z = -RH;
  if (i == 2) { const a = -DX - .75, b = -DX + .75; for (const [x0, x1, y0, y1] of [[-RH, a, 0, HR], [b, RH, 0, HR], [a, b, 3.05, HR]]) { at(plane(x1 - x0, y1 - y0, wallM, w), (x0 + x1) / 2, (y0 + y1) / 2, 0); if (!y0) at(box(x1 - x0, .3, .06, 0, '#f1e4cf', w), (x0 + x1) / 2, .15, .03); } }
  else { at(plane(RH * 2, HR, wallM, w), 0, HR / 2, 0); at(box(RH * 2, .3, .06, 0, '#f1e4cf', w), 0, .15, .03); }
  for (let k = -8; k <= 8; k += 2) if (i != 2 || k != -2) at(plane(.32, HR, toon('#467880'), w), k * .74, HR / 2, .004); return w; }); // 0 back (-z), 1 left (-x), 2 door (+z), 3 right (+x)
{ const f = plane(RH * 2, RH * 2, toon('#a8683d'), room); f.rotation.x = -PI / 2; for (let i = -10; i <= 10; i++) at(box(.025, .004, RH * 2, 0, '#8a5230', room, { out: false }), i * .62, .001, 0); const r = M(new T.CylinderGeometry(3.25, 3.25, .03, 64), '#b9394a', room); r.position.y = .015; const r2 = M(new T.RingGeometry(2.85, 3.0, 64).rotateX(-PI / 2), '#f3dfae', room, { out: false }); r2.position.y = .034; const c = plane(RH * 2, RH * 2, toon('#f3e4cb'), room); c.rotation.x = PI / 2; c.position.y = HR; }
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return [c.getContext('2d'), t]; };
const [wx, wt] = cv(384, 480); winM.map = wt;
function win(w, x) { const g = G(w); at(g, x, 3.35, 0); at(plane(2.0, 2.5, winM, g), 0, 0, .03); for (const [a, b, X, Y] of [[2.3, .16, 0, 1.3], [2.5, .2, 0, -1.32], [.16, 2.6, -1.07, 0], [.16, 2.6, 1.07, 0], [.08, 2.5, 0, 0], [2, .08, 0, .35]]) at(box(a, b, .14, .02, '#fff8ea', g), X, Y, .06); for (const s of [-1, 1]) { const c = M(sup(.36, 1.75, .13, .7, -.12, (X, Y, Z) => [X, Y, Z + .04 * sin(X * 28)]), '#d9a441', g); at(c, s * 1.42, -.1, .16); } }
win(walls[0], 2.75); win(walls[1], 0);
const [cx, ct] = cv(512, 224), clockM = new T.MeshBasicMaterial({ map: ct }), clk = G(walls[0]); at(clk, -.1, 3.72, 0); at(box(2.35, 1.1, .16, .08, '#1c1a26', clk), 0, 0, .08); at(plane(2.1, .88, clockM, clk), 0, 0, .165);
// tree
const tree = G(S), bulbs = []; at(tree, -4.1, 0, -4.3); cyl(.18, .22, .7, '#7d4a2a', tree).position.y = .35; [[1.5, 1.7, 1.25], [1.22, 1.5, 2.15], [.92, 1.3, 2.95], [.6, 1.05, 3.65]].forEach(([r, h, y], j) => { M(new T.ConeGeometry(r, h, 22), ['#2f7d4b', '#348a53'][j % 2], tree).position.y = y; for (let i = 0; i < 9 - j; i++) { const a = i / (9 - j) * 6.283 + j, q = at(ball(.085, ['#e8443f', '#ffce4a', '#4aa3e0', '#f28ac0'][(i + j) % 4], tree), r * .93 * cos(a), y - h / 2 + .1, r * .93 * sin(a)); if (i % 2) { const b = M(new T.SphereGeometry(.05, 10, 8), new T.MeshBasicMaterial({ color: '#fff0a0' }), tree, { out: false }); at(b, r * .6 * cos(a + .3), y - h / 2 + h * .4, r * .6 * sin(a + .3)); bulbs.push(b); } } });
{ const s = new T.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .13 : .3, a = i * PI / 5 + PI / 2; s[i ? 'lineTo' : 'moveTo'](r * cos(a), r * sin(a)); } const m = M(new T.ExtrudeGeometry(s, { depth: .07, bevelEnabled: false }), '#ffd23f', tree); at(m, 0, 4.4, 0); m.rotation.y = .75; }
for (const [x, z, a, c, r] of [[-3, -3.1, .7, '#d8343c', '#ffe08a'], [-4.6, -2.7, .55, '#4a86c9', '#ffffff'], [-2.6, -4.2, .5, '#58a05a', '#d8343c']]) { const g = G(S); at(g, x, a / 2, z); g.rotation.y = x; box(a, a, a, .03, c, g); box(a * 1.02, a * 1.02, a * .16, .01, r, g, { out: false }); box(a * .16, a * 1.02, a * 1.02, .01, r, g, { out: false }); for (const s of [-1, 1]) { const b = M(new T.TorusGeometry(a * .16, a * .05, 8, 16), r, g); at(b, s * a * .15, a * .6, 0); } }
// garland around the walls
walls.forEach((w, j) => { for (let i = 0; i < 26; i++) { const x = -6 + i * .48, y = 5.55 - .28 * Math.abs(sin(i * PI / 6.5)); const b = M(new T.SphereGeometry(.075, 12, 10), new T.MeshBasicMaterial(), w); at(b, x, y, .1); b.c = ['#ff5a52', '#ffd34d', '#59c3ff', '#7be07b', '#ff8fd0'][(i + j) % 5]; bulbs.push(b); if (i < 25) { const y2 = 5.55 - .28 * Math.abs(sin((i + 1) * PI / 6.5)), l = box(.5, .02, .02, 0, '#1d3b33', w, { out: false }); at(l, x + .24, (y + y2) / 2 + .06, .06); l.rotation.z = Math.atan2(y2 - y, .48); } } });
// furniture: shelf (right wall), pictures, floor lamp
{ const w = walls[3], g = G(w); at(g, 0, 0, .3); box(2.6, 2.6, .55, .03, '#8a5230', g).position.y = 1.3; for (const y of [.75, 1.45, 2.1]) at(box(2.4, .55, .06, 0, '#5d3620', g, { out: false }), 0, y, .26); for (let i = 0; i < 18; i++) at(box(.1, .4 - (i % 3) * .04, .2, 0, ['#d8343c', '#e4b43f', '#4a86c9', '#58a05a', '#f3e3c8'][i * 7 % 5], g), -1.05 + (i % 9) * .13 + (i > 8 ? .95 : 0), i > 8 ? 1.42 : 2.08, .3); for (const [x, c] of [[-1.6 + 3.6, '#e9b44c'], [-2.4, '#c96a5a']]) { const q = G(w); at(q, x * 1.15, 3.3, 0); at(box(1.15, .9, .07, .02, '#f3e3c8', q), 0, 0, .04); at(box(.95, .7, .03, 0, c, q, { out: false }), 0, 0, .08); at(M(new T.CircleGeometry(.17, 20), '#fff3d8', q, { out: false, basic: true }), .2, .12, .1); }
  const d = walls[2], s = G(d); at(s, 2.9, 0, .8); at(box(2.7, .55, 1.1, .12, '#4f7fae', s), 0, .45, 0); at(box(2.7, 1.1, .35, .14, '#4f7fae', s), 0, .95, -.45); for (const x of [-1.35, 1.35]) at(box(.32, .85, 1.1, .12, '#456f99', s), x, .55, 0); const p = box(.5, .5, .2, .09, '#ffce4a', s); at(p, -.75, .95, -.12); p.rotation.set(-.25, 0, .3); }
// door in wall 2 (local x is mirrored: world x = -local x)
const door = G(walls[2]); at(door, -DX, 0, 0);
{ // local z < 0 is the hallway: warm wallpaper, runner, coats, mirror, shoes, lamp and the flat's front door at the far end
  const h = G(door), L = 4.4, X0 = -1.25, X1 = 2.3, wp = toon('#e9c98f'), mid = (X0 + X1) / 2; const pl = (w, y, m, x, Y, z, rx, ry) => { const q = at(plane(w, y, m, h), x, Y, z); q.rotation.set(rx, ry, 0); return q; };
  pl(X1 - X0, L, toon('#b97a48'), mid, .002, -L / 2, -PI / 2, 0); pl(X1 - X0, L, toon('#f6ead4'), mid, 3.5, -L / 2, PI / 2, 0); pl(X1 - X0, 3.5, wp, mid, 1.75, -L, 0, 0); pl(L, 3.5, wp, X0, 1.75, -L / 2, 0, PI / 2); pl(L, 3.5, wp, X1, 1.75, -L / 2, 0, -PI / 2);
  for (let k = 0; k < 9; k++) at(plane(.16, 3.5, toon('#dfb978'), h), X0 + .2 + k * .42, 1.75, -L + .004); at(box(X1 - X0, .25, .05, 0, '#fff8ea', h), mid, .125, -L + .03); at(box(1.0, .02, L - .5, .008, '#4a86a8', h), .05, .012, -L / 2);
  const d = G(h); at(d, -.42, 0, -L + .06); at(box(1.5, 2.9, .08, .02, '#5d3620', d), 0, 1.45, 0); at(box(1.28, 2.76, .1, .03, '#8d4a2c', d), 0, 1.38, .03); for (const y of [.8, 1.95]) at(box(.9, .85, .04, .02, '#a65d38', d), 0, y, .09); at(ball(.055, '#e4b43f', d), .48, 1.35, .14); at(ball(.03, '#e4b43f', d), 0, 2.5, .09); at(box(.7, .03, .42, .01, '#6b6f58', d), 0, .02, .4);
  const c = G(h); at(c, 1.02, 0, -L + .1); at(box(1.15, .12, .07, .02, '#8a5230', c), 0, 2.45, 0); for (const [x, col, hh] of [[-.36, '#3b5f9c', 1.15], [0, '#c94b45', .95], [.36, '#6f8f4e', 1.2]]) { M(sup(.19, hh / 2, .12, .6, -.22), col, c).position.set(x, 2.38 - hh / 2, .12); at(ball(.035, '#e4b43f', c), x, 2.42, .08); } at(box(1.1, .42, .34, .03, '#a9683d', c), 0, .23, .14); for (const [x, col] of [[-.36, '#2a2230'], [-.2, '#2a2230'], [.12, '#d8343c'], [.28, '#d8343c']]) M(sup(.065, .06, .14, .7), col, c).position.set(x, .5, .16);
  const m = G(h); at(m, X0 + .05, 1.9, -1.9); m.rotation.y = PI / 2; at(box(.8, 1.5, .06, .03, '#d9a93c', m), 0, 0, 0); at(box(.64, 1.34, .03, 0, '#cfeaf2', m, { out: false }), 0, 0, .04);
  const lp = G(h); at(lp, .3, 3.5, -2.4); cyl(.012, .012, .5, '#5d3620', lp).position.y = -.25; const sh = M(new T.ConeGeometry(.34, .32, 28), '#ff9f43', lp); sh.position.y = -.6; at(M(new T.SphereGeometry(.11, 16, 12), '#fff6c8', lp, { basic: true }), 0, -.78, 0);
}
for (const [w, h, x, y] of [[.16, 3.2, -.82, 1.6], [.16, 3.2, .82, 1.6], [1.8, .18, 0, 3.15]]) at(box(w, h, .16, .02, '#fff8ea', door), x, y, .07);
const leaf = G(door); at(leaf, -.74, 0, .06); { const l = G(leaf); l.position.x = .74; at(box(1.46, 3.04, .09, .02, '#fbf6ec', l), 0, 1.53, 0); for (const y of [.85, 2.2]) at(box(1.0, .95, .03, .01, '#efe5d2', l), 0, y, .05); const k = ball(.06, '#d9a93c', l); at(k, .58, 1.45, .1); const w = M(new T.TorusGeometry(.3, .09, 10, 28), '#2f7d4b', l); at(w, 0, 2.3, .09); for (let i = 0; i < 6; i++) at(ball(.045, '#e8443f', l, { out: false }), .3 * cos(i), 2.3 + .3 * sin(i), .17); }
// lights
S.add(new T.HemisphereLight('#fff1de', '#b08a90', 1.75)); const sun = new T.DirectionalLight('#fff0d8', 2.1); sun.position.set(-3.2, 9, 4.2); sun.target.position.set(0, 0, 0); S.add(sun, sun.target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 22 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 1;
const conf = new T.InstancedMesh(new T.PlaneGeometry(.07, .045), new T.MeshBasicMaterial({ side: T.DoubleSide }), 260), cm = new T.Object3D(); conf.frustumCulled = false; S.add(conf); { const cs = ['#ff5a52', '#ffd34d', '#59c3ff', '#7be07b', '#ff8fd0', '#ffffff']; for (let i = 0; i < 260; i++) conf.setColorAt(i, new T.Color(cs[i % 6])); }
function confetti(t) { const q = t + .66; conf.visible = q > 0; if (q <= 0) return; for (let i = 0; i < 260; i++) { const h = n => { const x = sin(i * 127.1 + n * 311.7) * 43758.5; return x - Math.floor(x); }, a = h(1) * 6.283, d = .4 + 2.9 * Math.sqrt(h(2)), T1 = q - h(6) * .25, up = 1 - exp(-Math.max(0, T1) * 4); const x = cos(a) * d * up, z = sin(a) * d * up, gr = Math.hypot(x, z) < RT ? TY + .012 : .045, y = Math.max(gr, 1.8 + (2.2 + 1.4 * h(3)) * up - (.75 + .35 * h(4)) * Math.max(0, T1 - .35) ** 1.15), fly = y > gr; cm.position.set(x + (fly ? .12 * sin(t * 4 + i) : .12 * sin(i)), y, z); cm.rotation.set(fly ? t * (5 + 4 * h(5)) + i : -PI / 2, fly ? t * 3 + i : 0, i); cm.scale.setScalar(T1 > 0 ? 1 : 0); cm.updateMatrix(); conf.setMatrixAt(i, cm.matrix); } conf.instanceMatrix.needsUpdate = true; }
// ---- key-framed tracks
function track(keys, t) { let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++; const [t0, b, d = .3] = keys[i], g = x => typeof x == 'function' ? x(t) : x; if (!i || t - t0 >= d) return g(b); const a = g(keys[i - 1][1]), c = g(b), u = ss((t - t0) / d); const m = (x, y) => Array.isArray(x) ? x.map((q, j) => m(q, y[j])) : mix(x, y, u); return m(a, c); }
const NC = c => [c, c, c, c, c];
// hand poses, s=-1 right hand, +1 left: [position, finger direction, palm normal, curls, spread]
const H = {
  rest: s => [[s * .3, 1.09, .66], [-s * .35, -.02, 1], [0, -1, .02], NC(.12), 1],
  drum: s => t => [[s * .27, 1.13, .66], [-s * .3, -.12, 1], [0, -1, -.1], [.2, ...[0, 1, 2, 3].map(i => .12 + .42 * Math.max(0, sin(t * 13 - i * 1.1)))], 1],
  lap: s => [[s * .42, 1.06, .52], [-s * .7, -.1, .8], [0, -1, 0], NC(.3), 1],
  glass: s => t => [[s * .44, 1.5 + .28 * ss((t - .9) / .6) * (1 - ss((t - 2.35) / .5)) + .02 * sin(t * 5), .52 + .1 * ss((t - 1.6) / .4)], [-s, 0, .25], [s * .2, 0, 1].map(x => -x), [.55, .62, .62, .64, .66], .3],
  three: s => t => [[s * .57, 1.5 + .03 * sin(t * 9), .5], [s * .12, 1, .05], [0, -.05, 1], [.95, .02, .02, .02, .97], 1.25],
  explain: s => t => [[s * (.48 + .05 * sin(t * 5 + s)), 1.42 + .07 * sin(t * 6.3 + s), .5], [s * .45, .55, .75], [-s * .25, .8, .5], [.1, .15 + .12 * sin(t * 7), .2, .25 + .1 * sin(t * 6), .3], 1.2],
  snap: s => t => [[s * (.1 + .16 * Math.abs(sin(t * 4))), 1.42 + .03 * sin(t * 8), .5], [-s, .15, .25], [0, 0, -1], [.7, .75, .75, .8, .85], .4],
  pullL: t => [[.1, 1.3, .58], [-.35, 1, 0], [0, 0, -1], [.8, .02, .9, .95, .95], 1],
  pullR: t => [[-.12 + .05 * sin(t * 9), 1.46 + .05 * Math.abs(sin(t * 4.5)), .56], [.95, .15, .1], [0, -.1, -1], [.55, .6, .65, .7, .7], .3],
  palm: s => t => [[s * .4, 1.46 + .02 * sin(t * 8), .55], [s * .15, 1, .25], [0, -.2, 1], NC(.03), 1.3],
  watch: t => [[-.12, 1.42, .5], [-1, .08, .1], [0, -.3, -1], NC(.55), .4],
  tapW: t => [[-.02 - .015 * sin(t * 12), 1.33 + .02 * sin(t * 12), .62], [.7, .6, -.2], [.2, 0, -1], [.6, .02, .9, .95, .95], 1],
  thumb: t => [[.42, 1.52 + .03 * exp(-Math.max(0, t - 18.5) * 6) * sin(t * 30), .56], [-1, .1, .2], [0, 0, -1], [0, .92, .95, .95, .95], 0],
  wave: t => [[-.5, 1.75, .4], [.22 * sin(t * 13), 1, .1], [0, 0, 1], [.05, .05 + .1 * sin(t * 13), .04, .06, .08], 1.35],
  shock: s => t => [[s * .55, 1.55 + .012 * sin(t * 26), .45], [s * .35, 1, .15], [0, 0, 1], NC(.04), 1.6],
  cheek: s => t => [[s * .47, 1.83 + .008 * sin(t * 24), .24], [s * .05, 1, .06], [-s, 0, -.1], NC(.06), 1.1],
  mouthH: s => t => [[s * .12, 1.68, .46], [-s * .75, .65, 0], [0, 0, -1], NC(.1), .6],
  cheer: s => t => { const w = .5 + .5 * sin(t * 13 + s); return [[s * (.7 + .05 * w), 1.9 + .16 * w, .12], [s * (.1 + .3 * w), 1, .1], [0, 0, 1], NC(.05 + .5 * (1 - w)), 1.4]; },
  idx: s => t => [[s * .5, 1.52 + .05 * sin(t * 12), .48], [s * .12, 1, .12 + .25 * sin(t * 12)], [0, -.1, 1], [.75, .02, .92, .95, .95], 1],
  tableP: s => t => [[s * .42, 1.12, .62], [-s * .1, .1, 1], [0, -1, 0], NC(.02), 1.7],
  eat: s => t => { const u = Math.max(0, sin(t * 2.1 + 1)) ** 1.5; return [[s * (.3 - .06 * u), 1.16 + .42 * u, .64 - .06 * u], [-s * .9, .12 + .3 * u, .5], [0, -.7 + .3 * u, -.6], [.6, .6, .7, .78, .82], .3]; },
  fist: s => [[s * .3, 1.12, .62], [-s * .2, 0, 1], [-s * .3, -1, 0], NC(.9), .3], point: t => [[-.62, 1.4 + .03 * sin(t * 7), .5], [-.75 + .12 * sin(t * 7), .1, .7], [0, -1, 0], [.7, .02, .92, .95, .95], 1],
  run: s => t => [[s * .4, 1.2 + .14 * sin(t * 18) * s, .14 + .42 * sin(t * 18) * s], [0, .7, .7], [-s, 0, 0], NC(.9), .3], frame: t => [[.42, 1.35, .3], [.2, 1, .1], [-.2, 0, 1], NC(.45), .6],
};
// face: [lid, browHeight, browTilt, smile, mouthOpen, mouthWidth, irisScale]
const FC = { happy: [.12, .15, .1, .9, .1, 1, 1], laugh: [.45, .3, .2, 1, .55, 1.15, 1], talk: [.14, .1, 0, .15, 0, .95, 1], worry: [.1, .35, .9, -.35, 0, .85, 1], bored: [.52, -.05, .1, -.35, 0, .75, 1], side: [.36, .1, -.3, -.15, 0, .8, 1], cool: [.3, .15, -.35, .75, 0, 1, 1], calm: [.18, .05, .05, .35, 0, .85, 1], joy: [.2, .75, .25, 1, .85, 1.2, 1], wait: [.08, .4, .5, .1, .1, .8, 1], shock: [-.12, 1, .35, -.25, .95, .62, .62], shock2: [-.1, .9, .5, -.5, .6, .8, .66], sly: [.32, .4, -.2, .85, 0, 1, 1], hush: [.05, .5, .6, -.5, 0, .7, .85] };
const MID = -.7, SH = 19.35, st = (d, f) => [SH + d, f, .16]; // moment the family is stunned
const A = {
  dad: { R: [[-9, H.rest(-1)], [MID + .05, H.cheer(-1), .18], [1.05, H.glass(-1), .3], [2.75, H.rest(-1)], [3.2, H.three(-1)], [4.9, H.explain(-1)], [7.7, H.rest(-1), .4], st(.05, H.tableP(-1))], L: [[-9, H.rest(1)], [MID + .05, H.cheer(1), .18], [2.5, H.rest(1), .35], [3.9, H.explain(1)], [5.6, H.snap(1)], [6.6, H.explain(1)], [7.7, H.rest(1), .4], st(.05, H.tableP(1))], face: [[-9, FC.wait], [MID, FC.joy, .12], [1.9, FC.laugh], [2.7, FC.talk], [7.7, FC.calm], [13.5, FC.happy], st(0, FC.shock)], look: [[0, 'cam'], [2.6, 'son'], [7.7, 'bro'], [8.8, 'son'], [14.9, 'mom'], [18, 'son']] },
  mom: { R: [[-9, H.rest(-1)], [MID + .05, H.cheer(-1), .18], [1.05, H.glass(-1), .3], [2.75, H.lap(-1)], [9.6, H.explain(-1)], [11.4, H.lap(-1)], st(.1, H.cheek(-1))], L: [[-9, H.rest(1)], [MID + .05, H.cheer(1), .18], [2.5, H.rest(1), .35], [10, H.mouthH(1)], [11.5, H.rest(1)], st(.1, H.cheek(1))], face: [[-9, FC.wait], [MID, FC.joy, .12], [1.9, FC.laugh], [2.8, FC.happy], [9.6, FC.worry], [11.5, FC.calm], [13, FC.happy], st(.05, FC.shock)], look: [[0, 'bro'], [1.4, 'dad'], [7.8, 'bro'], [9, 'son'], [14.9, 'dad'], [18.1, 'son']] },
  bro: { R: [[-9, H.rest(-1)], [MID + .05, H.cheer(-1), .18], [1.05, H.glass(-1), .3], [2.75, H.eat(-1)], [7.5, H.fist(-1)], [9, H.eat(-1)], st(.15, H.fist(-1))], L: [[-9, H.lap(1)], [MID + .05, H.cheer(1), .18], [2.5, H.lap(1), .35], [7.6, H.explain(1), .2], [8.9, H.lap(1)], [12.5, H.idx(1), .2], [14.1, H.lap(1)], st(.1, H.shock(1))], face: [[-9, FC.wait], [MID, FC.joy, .12], [1.9, FC.laugh], [2.7, FC.calm], [7.6, FC.talk], [8.8, FC.worry], [11.4, FC.calm], [12.5, FC.happy, .2], [14.4, FC.calm], st(.1, FC.shock)], look: [[0, 'gran'], [2.8, 'dad'], [8.8, 'son'], [14.9, 'plate'], [18, 'son']] },
  sis: { R: [[-9, H.rest(-1)], [MID + .05, H.cheer(-1), .18], [1.05, H.glass(-1), .3], [2.75, H.rest(-1)], [9.9, H.mouthH(-1)], [11.5, H.rest(-1)], st(.08, H.shock(-1))], L: [[-9, H.rest(1)], [MID + .05, H.cheer(1), .18], [2.5, H.rest(1), .35], [5, H.drum(1)], [9.9, H.rest(1)], st(.08, H.shock(1))], face: [[-9, FC.wait], [MID, FC.joy, .12], [1.9, FC.laugh], [2.8, FC.happy], [9.8, FC.worry], [11.6, FC.happy], st(.08, FC.shock)], look: [[0, 'mom'], [2.8, 'dad'], [7.8, 'bro'], [8.9, 'son'], [14.9, 'gran'], [18, 'son']] },
  gran: { R: [[-9, H.rest(-1)], [MID + .05, H.cheer(-1), .18], [1.05, H.glass(-1), .3], [2.75, H.eat(-1)], [18.4, H.fist(-1)], st(.2, H.shock(-1)), [28.95, H.lap(-1), .3]], L: [[-9, H.rest(1)], [MID + .05, H.cheer(1), .18], [2.5, H.rest(1), .35], st(.12, H.cheek(1)), [28.75, t => [mix3([.3, 1.3, .85], [.05, 1.3, .5], ss((t - 29.05) / .35)), [-.7, .1, .6], [0, 0, -1], [.4, .45, .45, .5, .5], .4], .28]], face: [[-9, FC.wait], [MID, FC.joy, .12], [1.9, FC.laugh], [2.8, FC.calm], st(.15, FC.shock2), [28.9, FC.hush, .3]], look: [[0, 'dad'], [3, 'dad'], [5, 'plate'], [8.8, 'son'], [14.9, 'plate'], [18.6, 'son']] },
  son: { R: [[-9, H.rest(-1)], [MID + .05, H.cheer(-1), .18], [1.05, H.glass(-1), .3], [2.75, H.drum(-1)], [8.7, H.pullR], [11.6, H.palm(-1), .25], [14.9, H.tapW], [16.7, H.fist(-1)], [17.9, H.wave], [19.2, H.run(-1), .2], [24.4, H.point]], L: [[-9, H.rest(1)], [MID + .05, H.cheer(1), .18], [2.5, H.rest(1), .35], [8.7, H.pullL], [11.6, H.rest(1)], [13.4, H.palm(1)], [14.9, H.watch], [16.7, H.fist(1)], [18.05, H.thumb, .25], [19.2, H.run(1), .2], [24.4, H.frame]], face: [[-9, FC.wait], [MID, FC.joy, .12], [1.9, FC.happy], [2.8, FC.bored], [8.6, FC.talk], [11.5, FC.side], [13.6, FC.happy], [14.9, FC.side], [16.85, FC.sly, .2], [24.4, FC.cool], [29.2, FC.cool]], look: [[0, 'dad'], [3.6, 'clock'], [4.6, 'dad'], [7.8, 'bro'], [8.7, 'dad'], [12.55, 'bro'], [13.75, 'dad'], [14.9, 'watch'], [15.9, 'clock'], [17.9, 'cam'], [19.2, 'door'], [24.4, 'dad'], [26.4, 'bottle'], [27.6, 'cam']] },
};
const mix3 = (a, b, u) => a.map((x, i) => mix(x, b[i], u)), PH = { son: 0, dad: 1.3, mom: 2.4, bro: 3.1, sis: 4.2, gran: 5.3 };
const arr = a => V(a[0], a[1], a[2]);
function sonRoot(t) { // position, yaw, standing 0..1, running 0..1, lean
  const y0 = P.son.yaw, p0 = posOf.son;
  if (t < 19.15) return { p: p0.clone(), y: y0, up: 0, run: 0, ln: 0 };
  if (t < 24) { const up = ss((t - 19.15) / .3), u = cl((t - 19.5) / 2.2), pts = new T.CatmullRomCurve3([p0.clone(), V(.75, 0, 2.35), V(1.3, 0, 3.7), V(DX, 0, 5.2), V(DX, 0, 9.0)]), e = u < .15 ? u * u / .3 : u - .075, q = pts.getPoint(cl(e / .925)), d = pts.getTangent(cl(e / .925 + .02)); return { p: q, y: mix(y0, Math.atan2(d.x, d.z) + 2 * PI * (y0 > 1 ? 1 : 0), ss((t - 19.3) / .35)), up, run: ss((t - 19.45) / .2), ln: .22 * ss((t - 19.5) / .3) }; }
  const k = ss((t - 24.75) / .3) * (1 - ss((t - 28.75) / .3)); return { p: V(DX - .2 - .1 * k, 0, 6.95 - .85 * k), y: PI - .12, up: 1, run: 0, ln: .16 * k, side: -.2 * k };
}
const lips = window.LIPS; let camP = V(0, 3, 6);
const targets = { dad: 0, mom: 0, bro: 0, sis: 0, gran: 0 };
function headOf(k, t) { if (k == 'son') { const r = sonRoot(t); return r.p.clone().setY(2.0 + .1 * r.up); } return posOf[k].clone().setY(HZ * (P[k].o.scale || 1)); }
function tgt(n, k, t) { return n == 'cam' ? camP : n == 'clock' ? V(-.1, 3.72, -RH) : n == 'door' ? V(DX, 1.8, 7) : n == 'plate' ? posOf[k].clone().multiplyScalar(.5).setY(1) : n == 'watch' ? posOf[k].clone().multiplyScalar(.72).setY(1.35) : n == 'bottle' ? V(0, 1.1, .5) : headOf(n, t); }
const lookAng = (k, n, t) => { const o = headOf(k, t), d = tgt(n, k, t).clone().sub(o), y = k == 'son' ? sonRoot(t).y : P[k].yaw; let a = Math.atan2(d.x, d.z) - y; a = Math.atan2(sin(a), cos(a)); return [a, Math.atan2(d.y, Math.hypot(d.x, d.z))]; };
function pose(k, t) {
  const p = P[k], a = A[k], ph = PH[k], sc = p.o.scale || 1, r = k == 'son' ? sonRoot(t) : { p: posOf[k], y: p.yaw, up: 0, run: 0, ln: 0 }, sh = k == 'son' ? -9 : t - SH - .1 * ((ph * 7) % 1), jolt = sh > 0 ? exp(-sh * 5) * cos(sh * 22) : 0;
  const br = sin(t * 2.2 + ph), hop = r.run * Math.abs(sin(t * 18)) * .1; p.root.position.copy(r.p); const joy = ss((t - MID) / .15) * (1 - ss((t - 1.6) / .8)); p.root.position.y = hop + joy * .13 * Math.abs(sin(t * 8.5 + ph)) + (sh > 0 ? .1 * exp(-sh * 7) * Math.abs(sin(sh * 14)) : 0); p.root.rotation.set(0, r.y, 0);
  // legs: seated or standing/running
  for (const l of p.leg) { const hip = V(l.s * .17, .78, 0), sw = r.run * sin(t * 18) * l.s, k1 = V(l.s * .19, .75, .46).lerp(V(l.s * .18, .45, .05 + sw * .28), r.up), f = V(l.s * .19, .12, .5).lerp(V(l.s * .19, .12 + r.run * Math.max(0, -sw) * .3, sw * .42), r.up); setBone(l.a, hip, k1); setBone(l.b, k1, f); l.f.position.set(f.x, f.y - .03, f.z + .07); }
  const talk = lips[k] ? (lips[k][Math.round(t * 24)] || 0) : 0; let lk = track(a.look.map(([x, n]) => [x, () => lookAng(k, n, t), .35]), t);
  const tw = cl(lk[0], -2, 2) * .28; p.body.rotation.set(.02 * br * .5 + r.ln - (sh > 0 ? .13 * ss(sh * 6) : 0) + .03 * talk, tw, .025 * sin(t * 1.3 + ph) + (r.side || 0)); p.body.scale.set(1 - .006 * br, 1 + .012 * br + .05 * jolt, 1 - .006 * br);
  const hy = cl(lk[0] - tw, -.85, .85), hx = cl(lk[1], -.5, .5); p.head.rotation.set(-hx * .75 + .05 * talk * sin(t * 11) + .015 * br, hy, .05 * sin(t * 1.7 + ph) + (talk ? .05 * sin(t * 5.2) : 0) - (r.side || 0) * .6, 'YXZ'); if (k == 'bro' && t > 12.6 && t < 13.95) p.head.rotation.x += .13 * Math.max(0, sin((t - 12.62) * 11)); // nods along
  p.head.scale.set(1 - .02 * talk, 1 + .03 * talk + .07 * jolt, 1);
  for (const arm of p.arm) {
    const [ps, f, n, c, sp] = track(arm.s < 0 ? a.R : a.L, t), w = arr(ps), d = w.clone().sub(arm.sh), L1 = .45, L2 = .44, D = Math.min(d.length(), (L1 + L2) * .985), u = d.normalize(); w.copy(arm.sh).addScaledVector(u, D);
    const x = (L1 * L1 - L2 * L2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, L1 * L1 - x * x)), q = V(arm.s * .9, -.75, -.25); q.addScaledVector(u, -q.dot(u)).normalize(); const el = arm.sh.clone().addScaledVector(u, x).addScaledVector(q, h); setBone(arm.a, arm.sh, el); setBone(arm.b, el, w); arm.h.set(w, arr(f), arr(n), c, sp);
    if (p.watch && arm.s > 0) { p.watch.position.y = .84; p.watch.scale.set(1, 1 / arm.b.scale.y, 1); }
  }
  // face
  const fc = track(a.face, t), bl = (t * .31 + ph * .37) % 1, blink = sh > 0 && sh < 5 ? 0 : cl(1 - Math.abs(bl - .5) * 26), lid = Math.max(fc[0], blink), ey = cl(lk[0] - tw - hy, -.6, .6) * .06 + cl(hy, -.5, .5) * .05, ez = cl(hx, -.5, .5) * .06;
  for (const e of p.eye) { const big = fc[6] < .8 ? 1.16 : 1; e.w.scale.set(big, big, 1); e.pu.position.set(cl(ey, -.05, .05) + (sh > 0 ? .004 * sin(t * 40 + e.s) : 0), cl(ez, -.035, .035), .02); e.pu.scale.setScalar(fc[6]); e.lid.visible = lid > .02; const l = cl(lid, 0, 1); e.lid.scale.set(1.0, .12 + .95 * l, 1); e.lid.position.set(0, .108 * big - .1 * (.12 + .95 * l) + .004, .007); e.b.position.set(e.s * .18, HZ + .235 + fc[1] * .085 + .02 * talk, FZ + .012); e.b.rotation.z = -e.s * fc[2] * .3; }
  drawMouth(p, Math.max(fc[4] * (1 + .06 * sin(t * 9 + ph)), talk * .85), fc[3] * (1 - .4 * talk), fc[5] * (1 - .16 * talk));
  const holding = t > 1.12 && t < 2.9; glassH[k].visible = holding; glassT[k].visible = !holding;
}
// ---- camera: [start, end, fn(u,t) -> [pos, target, fov]]
const ang = (a, r, y, tx = 0, ty = 1.35, tz = 0, f = 52) => [V(r * cos(a * deg), y, r * sin(a * deg)), V(tx, ty, tz), f];
const who = (k, back, y, ty, f, side = 0) => { const a = seat[k] * deg, d = V(cos(a), 0, sin(a)), n = V(-sin(a), 0, cos(a)); return [d.clone().multiplyScalar(-back).addScaledVector(n, side).setY(y), d.clone().multiplyScalar(1.95).setY(ty), f]; };
const soft = u => .55 * u + .45 * ss(u); // nearly even speed with a soft start and stop
const SHOTS = [
  [-1.8, -.25, u => [V(-.1, 3.6, mix(-1.3, -1.9, u)), V(-.1, 3.72, -RH), 47]],
  [-.25, 3.0, u => ang(mix(68, 30, soft(u)), mix(5.2, 5.6, ss(u)), 4.2, -.1, 1.6, -.1, 64)],
  [3.0, 5.0, u => who('dad', mix(1.5, 1.3, u), 2.05, 1.58, 53, mix(-.12, .05, u))],
  [5.0, 7.68, u => ang(mix(130, 62, soft(u)), 5.5, 4.2, 0, 1.45, 0, 60)],
  [7.68, 8.74, u => who('bro', mix(1.2, .8, ss(u)), 1.9, 1.5, 45)],
  [8.74, 10.45, u => who('son', mix(1.25, .95, u), 2.05, 1.66, 48, mix(-.35, .35, ss(u)))],
  [10.45, 12.62, u => ang(mix(-132, -72, soft(u)), 5.5, 4.2, 0, 1.45, 0, 60)],
  [12.62, 13.9, u => who('bro', mix(1.15, .85, soft(u)), 1.9, 1.52, 46, .12)], // "да, да, точняк"
  [13.9, 16.25, u => who('son', mix(1.3, .85, soft(u)), 2.08, 1.62, 47, .1)],
  [16.25, 17.75, u => [V(-.1, 3.6, mix(-.6, -1.5, ss(u))), V(-.1, 3.72, -RH), 45]],
  [17.75, 19.3, (u, t) => who('son', mix(1.3, .72, ss((t - 17.8) / 1.1)), 2.02, mix(1.64, 1.74, ss((t - 17.8) / 1.1)), 47)],
  [19.3, 21.95, u => [V(mix(-.6, 1.0, ss(u * 1.3)), 2.75, mix(-1.3, -.2, u)), V(mix(.15, 1.5, ss(u * 1.6)), 1.5, mix(2, 6, ss(u * 1.3))), 54]],
  [21.95, 23.1, u => [V(0, 3.1, mix(6.2, 5.9, soft(u))), V(0, 1.5, -.6), 72]],
  [23.1, 24.7, u => { const a = mix(162, 371, soft(u)) * deg, e = Math.abs(cos(a)) ** 4; return [V(-1.05 * cos(a) * (1 - .35 * e), 2.05, -1.1 * sin(a) + 1.75 * e), V(1.9 * cos(a), 1.66 + .08 * (1 - e), 1.9 * sin(a)), 50]; }],
  [24.7, 28.9, u => [V(mix(.5, .7, u), 2.1, mix(2.4, 2.8, u)), V(DX - .22, 1.68, 6.1), 50]],
  [28.9, 30.1, u => [V(0, 3.1, mix(6.0, 5.8, u)), V(0, 1.5, -.6), 71]],
];
function drawWindow(t) {
  const c = wx; const g = c.createLinearGradient(0, 0, 0, 480); g.addColorStop(0, '#0f1638'); g.addColorStop(1, '#37407a'); c.fillStyle = g; c.fillRect(0, 0, 384, 480); c.fillStyle = '#1a2047'; for (let i = 0; i < 6; i++) c.fillRect(i * 68 - 10, 350 - (i * 53 % 70), 58, 200); c.fillStyle = '#ffd97a'; for (let i = 0; i < 26; i++) c.fillRect((i * 37) % 380, 350 + (i * 29) % 110, 8, 10);
  for (let i = 0; i < 5; i++) { const T0 = 1.7, q = t / T0 + i * .37, n = Math.floor(q), f = q - n, x = 50 + ((n * 97 + i * 61) % 290), y = 60 + ((n * 53 + i * 47) % 170); c.strokeStyle = ['#ff6b6b', '#ffe066', '#7be0ff', '#ff9ff3', '#9dff8a'][(n + i) % 5]; c.globalAlpha = cl(1.3 - f * 1.4); c.lineWidth = 5; c.lineCap = 'round'; const r = 78 * (1 - (1 - f) ** 3); for (let j = 0; j < 12; j++) { const a = j / 12 * 6.283; c.beginPath(); c.moveTo(x + r * .55 * cos(a), y + r * .55 * sin(a) + f * f * 22); c.lineTo(x + r * cos(a), y + r * sin(a) + f * f * 30); c.stroke(); } } c.globalAlpha = 1;
  c.fillStyle = '#fff'; for (let i = 0; i < 40; i++) { c.beginPath(); c.arc((i * 71 + 14 * sin(t + i)) % 384, (i * 47 + t * (38 + i % 5 * 9)) % 480, 2.5 + i % 3, 0, 7); c.fill(); } wt.needsUpdate = true;
}
function drawClock(t) { const c = cx, s = t < MID ? '23:59' : t < 16.8 ? '00:00' : '00:01', k = t > 16.8 ? exp(-(t - 16.8) * 5) : t > MID ? exp(-(t - MID) * 5) : 0; c.fillStyle = '#17121f'; c.fillRect(0, 0, 512, 224); c.font = '800 178px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = k > .3 ? '#fff' : '#ff5b4a'; const w = 104; [...s].forEach((ch, i) => { if (ch == ':' && Math.floor(t * 2) % 2 && !(t > 16.2 && t < 17.8) && t > -.1 && k < .1) return; c.fillText(ch, 256 + [-172, -72, 0, 72, 172][i], 122); }); ct.needsUpdate = true; }
const out = document.createElement('canvas'); out.width = WW; out.height = HH; const ox = out.getContext('2d'); document.body.append(out);
function caption(lines, t0, t, big = 1) { const k = cl((t - t0) / .22), s = k < 1 ? 1 + .25 * sin(k * PI) * (1 - k) + (k - 1) * .3 : 1; ox.save(); ox.scale(PX, PX); ox.translate(360, 112); ox.scale(s * big, s * big); ox.globalAlpha = cl(k * 3); ox.font = "800 43px Inter, 'Noto Color Emoji'"; ox.textAlign = 'center'; ox.lineJoin = 'round'; ox.lineWidth = 11; ox.strokeStyle = '#17121f'; ox.fillStyle = '#fff'; lines.forEach((l, i) => { ox.strokeText(l, 0, i * 54); }); lines.forEach((l, i) => ox.fillText(l, 0, i * 54)); ox.restore(); }
window.frame = T0 => {
  const q0 = T0 - 1.8, t = q0 < 22.6 ? q0 : q0 < 27.8 ? 22.6 + (q0 - 22.6) * 2.1 / 5.2 : q0 - 3.1; // the stunned faces get 3.1 s more
  // t = 0 is where the first cut started; midnight strikes at t = -0.7
  const sh = SHOTS.find(s => t < s[1]) || SHOTS[SHOTS.length - 1], [p, q, f] = sh[2](cl((t - sh[0]) / (sh[1] - sh[0])), t); camP = p; const shake = t > 21.85 && t < 22.4 ? .035 * exp(-(t - 21.85) * 9) * sin(t * 90) : 0; cam.position.copy(p); cam.position.y += shake; cam.fov = f; cam.updateProjectionMatrix(); cam.lookAt(q);
  { const [m, n] = sh[2](.5, (sh[0] + sh[1]) / 2), a = Math.atan2(m.z - n.z, m.x - n.x) + .75; sun.position.set(6 * cos(a), 8.5, 6 * sin(a)); } // key light stays on the camera side in every shot
  for (const k of WHO) pose(k, t); P.son.root.visible = t < 21.95 || (t > 24.7 && t < 29.15);
  leaf.rotation.y = -(t < 23 ? 1.75 * ss((t - 20.75) / .4) * (1 - ss((t - 21.7) / .18) ** 1.0) : 1.35 * ss((t - 24.65) / .35) * (1 - ss((t - 28.95) / .2)));
  const c = chairs.son, u = ss((t - 19.2) / .35); c.position.copy(posOf.son).add(V(-.75 * u, 0, .55 * u)); c.rotation.set(0, P.son.yaw + .9 * u, 0);
  // granny's fork flies off; brother keeps his
  const ft = t - SH - .25; forkGran.visible = t > 2.9 && ft < 0; forkBro.visible = t > 2.9; forkFall.visible = ft >= 0 && t < 40; { const x = posOf.gran.clone().multiplyScalar(.62), y = Math.max(TY + .02, 1.55 + 1.6 * ft - 5 * ft * ft); forkFall.position.set(x.x, y, x.z); forkFall.rotation.set(y > TY + .03 ? ft * 14 : PI / 2, .4, .3); }
  { const g = posOf.gran, d = ss((t - 29.05) / .35), b = bot[2]; const a = V(-.86, TY, -.12), e = g.clone().multiplyScalar(.73).setY(TY + .06); b.position.copy(a.lerp(e, d)); b.rotation.z = -.12 * sin(d * PI); }
  food.flame.forEach((m, i) => { m.scale.set(1, 1 + .16 * sin(t * 17 + i * 2), 1); m.rotation.z = .1 * sin(t * 9 + i); }); bulbs.forEach((b, i) => { const on = .5 + .5 * sin(t * 4 + i * 2.1); b.material.color.set(b.c || '#ffe680').multiplyScalar(.55 + .6 * on); });
  confetti(t); drawWindow(t + 1.8); drawClock(t); R.render(S, cam); ox.drawImage(R.domElement, 0, 0);
  if (t > MID && t < 2.9) caption(['С НОВЫМ ГОДОМ! 🎉'], MID, t, 1.35); else if (t < 14.95) caption(['Вся семья отмечает Новый год,', 'но не подозревает, что старший', 'сын куда-то собирается 🤫'], t < MID ? -9 : 2.9, t, .95);
  else caption(['POV: я, которого ждут', 'пацаны на снятой хате 😎'], 14.95, t);
  return out.toDataURL('image/jpeg', .95);
};
await document.fonts.ready; window.ready = true;
