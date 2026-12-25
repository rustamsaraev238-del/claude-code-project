// Night roadside interview, redrawn from motion.json (30 fps). window.frame(n) draws frame n.
// Screen positions are source pixels of the 576x1024 clip, so every object lands where it was in the original.
import { T, V, PI, sin, cos, exp, cl, ss, mix, R, S, cam, WW, HH, toon, flat, M, G, at, ball, box, cyl, sup, bone, setBone, hand, HZ, FZ, person, drawMouth } from './toon.js';
const D = window.MOTION, N = D.yaw.length, F = 800, STRIP = 348, CUTS = D.cuts, CH = 1.78, CZ = 2.56, HS = .8;
const tex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
const decal = (w, h, t, p, basic) => { const m = new T.Mesh(new T.PlaneGeometry(w, h, 12, 1), new (basic ? T.MeshBasicMaterial : T.MeshToonMaterial)({ map: t, transparent: true, polygonOffset: true, polygonOffsetFactor: -2 })); p.add(m); return m; };
await document.fonts.ready;
// ---- light: the reporter's camera lamp from the front, cold night around
S.add(new T.HemisphereLight('#c9c6ff', '#77607c', 1.5)); const sun = new T.DirectionalLight('#ffeacb', 2.3); sun.position.set(-1.8, 4.6, 5); sun.target.position.set(0, .9, 0); S.add(sun, sun.target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 3.5, bottom: -3, near: .5, far: 16 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .02;
S.background = new T.Color('#141026');
// ---- far backdrop: sky, tree line, town lights
{ let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const t = tex(2048, 1024, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, '#15112e'); g.addColorStop(.65, '#2b2358'); g.addColorStop(1, '#5b3a74'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 190; i++) { c.fillStyle = `rgba(255,244,220,${.35 + .6 * rnd()})`; c.beginPath(); c.arc(rnd() * w, rnd() * 470, 1 + 1.7 * rnd(), 0, 7); c.fill(); }
    for (const [col, y0, amp, r] of [['#241c40', 500, 34, 44], ['#17122b', 548, 26, 36]]) { c.fillStyle = col; for (let x = -20; x < w + 40; x += 22) { const k = x > 1230 ? Math.max(.12, 1 - (x - 1230) / 130) : 1, y = 640 - (640 - y0 + amp * sin(x * .021) + 18 * rnd()) * k; c.beginPath(); c.arc(x, y, r * (.5 + .5 * k), 0, 7); c.fill(); c.fillRect(x - 24, y, 48, 700 - y); } }
    for (let i = 0; i < 70; i++) { c.fillStyle = ['#7d8cff', '#a9b6ff', '#5a6bff', '#ffe2a0'][i % 4]; const x = 1290 + rnd() * 700; c.beginPath(); c.arc(x, 598 + rnd() * 34, 2 + 2.6 * rnd(), 0, 7); c.fill(); } });
  const m = new T.Mesh(new T.PlaneGeometry(110, 55), new T.MeshBasicMaterial({ map: t })); at(m, 0, CH + 55 * (640 / 1024 - .5) - .3, -45); S.add(m); }
// ---- ground and road; the road runs to a vanishing point right of the centre, as in the clip
const gnd = M(new T.PlaneGeometry(140, 100).rotateX(-PI / 2), '#6d7282', S, { out: false }); gnd.position.z = -20;
const road = G(S); road.position.set(0, 0, CZ); road.rotation.y = -.2415;
const strip = (u, w, z0, z1, c, y = .006) => { const m = M(new T.PlaneGeometry(w, z1 - z0).rotateX(-PI / 2), c, road, { out: false }); at(m, u, y, -(z0 + z1) / 2); return m; };
strip(-10.6, 17.4, -8, 90, '#565769'); strip(-15.5, 7.6, -8, 90, '#6b4c60', .009); strip(-30, 20, -8, 90, '#251d38', .012);
for (const u of [-10.9, -11.5]) strip(u, .17, -8, 90, '#efe9f4', .014);
for (let z = 1.6; z < 60; z += 2) strip(-1.95, .15, z, z + 1.05, '#f1eef6', .014); strip(-19.2, .2, -8, 90, '#cfc3d6', .015);
{ let q = 3; const rnd = () => (q = q * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 130; i++) { const s = .012 + .03 * rnd(), m = M(new T.DodecahedronGeometry(s), ['#8b8f9c', '#585c6b', '#9c97a0'][i % 3], S, { out: s > .03, sh: false }); at(m, .55 + rnd() * 3.4, s * .4, -5.5 + rnd() * 6.2); m.rotation.set(rnd() * 3, rnd() * 3, 0); } }
// lamp post
{ const g = G(S); at(g, 6.9, 0, -20); at(cyl(.09, .13, 9, '#4b4664', g), 0, 4.5, 0); const a = cyl(.07, .07, 1.7, '#4b4664', g); a.rotation.z = PI / 2 - .2; at(a, -.8, 9.05, 0); const h = box(.8, .16, .34, .06, '#5a5574', g); at(h, -1.75, 9.2, 0); at(box(.62, .07, .26, .03, '#fff0b8', g, { basic: true, out: false }), -1.75, 9.1, 0.02);
  for (const [r, o] of [[1.1, .22], [2.2, .1]]) { const m = new T.Mesh(new T.CircleGeometry(r, 40), new T.MeshBasicMaterial({ color: '#ffe29a', transparent: true, opacity: o, depthWrite: false })); at(m, -1.75, 9.05, .3); g.add(m); } }
// ---- the torn-off white door standing on the roadside
{ const g = G(S); at(g, 4.45, 0, -13.6); g.rotation.set(-.1, -.3, .03); const sh = new T.Shape([[-.85, 0], [.85, 0], [.85, .85], [.55, 1.62], [-.62, 1.66], [-.85, .85]].map(p => new T.Vector2(...p))); sh.holes.push(new T.Path([[-.7, .88], [.7, .88], [.45, 1.5], [-.53, 1.53]].map(p => new T.Vector2(...p))));
  M(new T.ExtrudeGeometry(sh, { depth: .14, bevelSize: .02, bevelThickness: .02, bevelSegments: 2 }), '#f2f1f7', g); at(box(1.36, .62, .04, .01, '#1c1730', g, { out: false }), 0, 1.2, .05); at(box(1.2, .5, .04, .05, '#c7c6d6', g), 0, .42, .16); at(box(.26, .06, .06, .02, '#55536a', g), .5, .72, .2); }
// ---- patrol car, seen from behind
{ const g = G(S); at(g, 4.55, 0, -8.6); g.rotation.y = -.24; const W = '#f4f4fa'; at(M(sup(.98, .42, 1.9, .5), W, g), 0, .74, -1.6); at(M(sup(.8, .42, 1.15, .55, -.12), W, g), 0, 1.3, -1.6); at(M(sup(.68, .24, .1, .5), '#242038', g), 0, 1.36, -.55); at(box(1.98, .16, .06, .02, '#3d63d8', g, { out: false }), 0, .72, .27);
  for (const s of [-1, 1]) { at(M(sup(.17, .17, .1, .6), '#e2394a', g), s * .72, .92, .2); at(cyl(.3, .3, .24, '#211d2e', g), s * .8, .3, -.4).rotation.z = PI / 2; at(box(.34, .13, .2, .05, s < 0 ? '#e8434f' : '#4a7cff', g), s * .2, 1.77, -1.5); } at(box(.5, .14, .03, .01, '#ffffff', g), 0, .5, .32); at(box(1.9, .16, .14, .05, '#d9d9e6', g), 0, .4, .24); }
// ---- his white car on the left: pillar, dark cabin with the red gauges, door panel with lettering
const car = G(S); at(car, -.52, 0, -.62); car.rotation.y = .3;
{ const W = '#f3eef5', H = 1.14, sh = new T.Shape(); sh.moveTo(-3.2, .34); sh.lineTo(.78, .34); sh.quadraticCurveTo(.98, .4, .96, .72); sh.quadraticCurveTo(.92, .98, .55, 1.03); sh.lineTo(.05, H); sh.lineTo(-3.2, H + .03); sh.closePath();
  at(M(new T.ExtrudeGeometry(sh, { depth: 1.5, bevelSize: .03, bevelThickness: .03, bevelSegments: 3 }), W, car), 0, 0, -1.53);
  const crv = new T.CatmullRomCurve3([[.16, 1.1], [-.2, 1.37], [-.62, 1.6], [-1.1, 1.73], [-1.8, 1.78], [-3.2, 1.74]].map(([x, y]) => V(x, y, -.03))); for (const z of [0, -1.4]) at(M(new T.TubeGeometry(crv, 60, .055, 10), W, car), 0, 0, z);
  const cab = new T.Shape(); cab.moveTo(.12, 1.12); crv.getPoints(40).forEach(p => cab.lineTo(p.x, p.y)); cab.lineTo(-3.2, 1.1); const roof = M(new T.ExtrudeGeometry(cab, { depth: 1.2, bevelEnabled: false }), '#1b1530', car); at(roof, 0, 0, -1.42);
  at(M(sup(.5, .1, .3, .6), '#322a4a', car), -.3, 1.17, -.14); const wh = M(new T.TorusGeometry(.19, .026, 10, 36), '#0f0b1c', car); at(wh, -.66, 1.25, -.02); wh.rotation.y = .5; at(ball(.05, '#0f0b1c', car), -.66, 1.25, -.02);
  const gt = tex(256, 128, (c, w, h) => { for (const x of [66, 188]) { c.strokeStyle = '#ff5a3c'; c.lineWidth = 7; c.beginPath(); c.arc(x, 64, 46, 2.4, 7); c.stroke(); c.lineWidth = 5; for (let i = 0; i < 8; i++) { const a = 2.5 + i * .62; c.beginPath(); c.moveTo(x + 30 * cos(a), 64 + 30 * sin(a)); c.lineTo(x + 40 * cos(a), 64 + 40 * sin(a)); c.stroke(); } c.beginPath(); c.moveTo(x, 64); c.lineTo(x + 26, 44); c.stroke(); } }); const gp = decal(.3, .15, gt, car, true); at(gp, -.36, 1.33, .04);
  const seat = M(sup(.15, .3, .16, .6), '#3a3154', car); at(seat, -1.25, 1.22, -.16);
  const tt = tex(1024, 160, (c, w, h) => { c.fillStyle = '#c4202f'; c.font = 'italic 900 150px Inter'; c.textAlign = 'right'; c.textBaseline = 'middle'; c.fillText('ВЫБИРАЕТ', w - 14, h / 2 + 6); }); const tp = decal(1.72, .27, tt, car); at(tp, -.86, .9, .035);
  at(box(3.6, .035, .02, .005, '#c9c3d4', car, { out: false }), -1.4, .62, .035); at(box(.2, .05, .05, .02, '#d5cfdf', car), -1.1, 1.05, .05);
  for (const x of [.36, -2.3]) { at(cyl(.36, .36, .26, '#1d1928', car), x, .36, -.09).rotation.x = PI / 2; at(cyl(.2, .2, .28, '#b9b6c6', car), x, .36, -.085).rotation.x = PI / 2; } at(M(sup(.1, .08, .14, .6), W, car), .02, 1.2, .14); }
// ---- the guy
const hair = (F, o) => { M(sup(.462, .17, .345, .5, 0, (x, y, z) => [x, y + .012 * sin(x * 21), z]), o.hc, F).position.set(0, HZ + .385, -.012); M(sup(.466, .3, .24, .5), o.hc, F).position.set(0, HZ + .17, -.12); };
const P = person({ skin: '#f0b48c', top: '#dc4a40', pants: '#33406b', shoe: '#3a3348', hc: '#77583f', brow: '#6a4c34', iris: '#6b7f8c', hair, sw: .35, scale: 1, extra: (F) => {
  const st = (x, y, l, a, c = '#cf4f42', r = .012) => { const m = M(new T.CapsuleGeometry(r, l, 4, 8), c, F, { out: false, sh: false }); at(m, x, HZ + y, FZ + .002); m.rotation.z = a; m.scale.z = .5; };
  st(.27, .33, .13, -.5); st(.32, .31, .15, -.45); st(.36, .27, .1, -.6); st(.22, .35, .07, -.4, '#dd7560'); st(.37, .0, .08, -.25, '#dd7560', .009); st(.34, -.02, .06, -.3, '#cf4f42', .009); } }); // scrapes on the left side, no gore
const B = P.body.children[0];
at(M(sup(.17, .1, .2, .8), '#f0b48c', B), 0, 1.575, .05);
{ const t = tex(640, 540, (c, w, h) => { const pl = (x, y, pw, ph, s, col, a) => { c.save(); c.translate(x + pw / 2, y + ph / 2); c.rotate(a); c.fillStyle = '#4a5a60'; c.beginPath(); c.roundRect(-pw / 2 - 6, -ph / 2 - 6, pw + 12, ph + 12, 22); c.fill(); c.fillStyle = col; c.beginPath(); c.roundRect(-pw / 2, -ph / 2, pw, ph, 18); c.fill(); c.fillStyle = '#42535b'; c.font = `800 ${ph * .74}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 0, ph * .04, pw - 24); c.restore(); };
    pl(24, 22, 280, 150, '237', '#9fb8b4', -.03); pl(326, 26, 292, 146, '0262', '#8fb0b3', .02); pl(22, 196, 300, 150, '9146', '#86a7ab', .03); pl(346, 194, 270, 150, '938', '#d9d2ae', -.02); pl(60, 368, 270, 140, 'МОСТ', '#a9c0b6', -.02); pl(352, 366, 250, 142, '71', '#93aeb4', .03); });
  const m = decal(.5, .42, t, B), a = m.geometry.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i); a.setZ(i, -.28 * x * x - 1.6 * x ** 4); } m.geometry.computeVertexNormals(); at(m, 0, 1.13, .252); }
for (const [x, y, r] of [[.01, 1.4, .034], [.03, 1.375, .024], [-.07, 1.385, .014], [.1, 1.42, .016], [-.04, 1.44, .012]]) { const m = M(new T.SphereGeometry(r, 14, 10), '#a5352f', B, { out: false, sh: false }); m.scale.z = .18; at(m, x, y, .236); }
at(box(.7, .07, .46, .03, '#2a2433', B), 0, .74, 0);
// the red rag in his right hand
const rag = G(S), RC = '#f2596b', cloth = (L, W, k0, col = RC) => { // draped cloth: folds open from the pinch, corners hang lower
  const nu = 72, nv = 14, g = new T.BufferGeometry(), a = [], ix = []; for (let j = 0; j <= nv; j++) for (let i = 0; i < nu; i++) { const h = j / nv, th = i / nu * 2 * PI, c = Math.abs(cos(th * 2 + k0)) ** 3, f = 1 + .2 * h * cos(th * 5 + k0 * 2) + .06 * h * cos(th * 9 + 1), rr = (.03 + W * h ** .75 * (1 - .22 * h)) * f; a.push(rr * cos(th), -L * h * (.84 + .16 * c) - .012 * sin(th * 5 + h * 6), rr * .62 * sin(th)); if (j < nv) { const p = j * nu + i, q = j * nu + (i + 1) % nu; ix.push(p, q, p + nu, q, q + nu, p + nu); } }
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(a), 3)); g.setIndex(ix); g.computeVertexNormals(); const m = toon(col).clone(); m.side = T.DoubleSide; return M(g, m, rag); };
const ragM = [cloth(.33, .125, .4), cloth(.24, .1, 1.3)]; ragM[1].r0 = -.55; ragM[0].r0 = .1; { const top = M(sup(.075, .06, .06, .8, 0, (x, y, z) => [x + .014 * sin(y * 40), y + .014 * sin(x * 50), z]), RC, rag); at(top, .01, .015, 0); }
// ---- reporter's microphone with hand and sleeve
const mic = G(S), rep = { h: hand(1, '#e8b08e', S), a: bone(.075, .062, '#3d4a86', S) }; { at(box(.215, .2, .215, .05, '#2f86e8', mic), 0, .1, 0); at(M(sup(.105, .07, .105, .7), '#2f86e8', mic, { out: false }), 0, .19, 0); at(box(.2, .1, .2, .035, '#e6ebf6', mic), 0, -.03, 0); at(cyl(.036, .03, .42, '#23202e', mic), 0, -.28, 0);
  const t = tex(256, 128, (c, w, h) => { c.fillStyle = '#fff'; c.font = '900 104px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('ТВ', w / 2, h / 2 + 6); }); at(decal(.19, .095, t, mic), 0, .07, .1095); const s = decal(.19, .095, t, mic); s.rotation.y = -PI / 2; at(s, -.1095, .07, 0); }
// ---- curves
const seg = n => n < CUTS[1] ? 0 : n < CUTS[2] ? 1 : 2, g1 = (a, s) => a.map((_, i) => { const k = seg(i), lo = CUTS[k], hi = Math.min(N, CUTS[k + 1]) - 1; let q = 0, w = 0; for (let j = -3 * s; j <= 3 * s; j += 3) { const e = exp(-.5 * (j / s) ** 2); q += e * a[cl(i + j, lo, hi)]; w += e; } return q / w; });
const med = a => [...a].sort((x, y) => x - y)[a.length >> 1];
function aim(n) { const bx = val(D.bx, n), by = val(D.by, n); cam.position.set(0, CH, CZ); cam.fov = 2 * Math.atan(512 / F) * 180 / PI; cam.rotation.set(-Math.atan(56 / F) + Math.atan(by / F), Math.atan(bx / F), 0, 'YXZ'); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
const val = (a, n) => a[Math.min(N - 1, n)];
const un = (x, y, z) => { const p = V(x / 288 - 1, 1 - y / 512, .5).unproject(cam).sub(cam.position); return cam.position.clone().addScaledVector(p, (z - CZ) / p.z); }; // source pixel -> world point on plane z
const SX = [], SY = []; for (let n = 0; n < N; n++) { aim(n); const p = un((D.rs[0][n] + D.ls[0][n]) / 2, STRIP + (D.rs[1][n] + D.ls[1][n]) / 2, 0); SX.push(p.x); SY.push(p.y); }
const FX = g1(SX, 27), y0 = med(SY), HDX = D.hx.map((h, i) => (h - (D.rs[0][i] + D.ls[0][i]) / 2) / 312), HDY = D.hy.map((h, i) => (h - (D.rs[1][i] + D.ls[1][i]) / 2) / 312), dx0 = med(HDX), dy0 = med(HDY);
// hand keys where the tracker lost a visible hand: [t, x, y] in strip pixels
const KEYS = [[[10.25, 225, 380], [10.5, 222, 285], [10.95, 224, 285], [11.25, 215, 390]], [[20.85, 235, 390], [21.08, 285, 292], [21.45, 300, 290], [21.75, 225, 390]]];
const PROFILE = [2.55, 3.3], tail = n => Math.max(0, (n - (N - 1)) / 30);
function wrist(n) { const t = n / 30; for (const K of KEYS) if (t >= K[0][0] && t <= K[K.length - 1][0]) { const i = K.findIndex((k, j) => t <= K[j + 1][0]), a = K[i], b = K[i + 1], u = ss((t - a[0]) / (b[0] - a[0])); return [mix(a[1], b[1], u), mix(a[2], b[2], u), ss((t - K[0][0]) / .18) * (1 - ss((t - K[K.length - 1][0] + .18) / .18))]; } return [val(D.rw[0], n), val(D.rw[1], n), ss((val(D.rv, n) - .3) / .25)]; }
const W3 = Array.from({ length: N }, (_, n) => wrist(n)), WS = [0, 1, 2].map(i => g1(W3.map(w => w[i]), 2 > 1 ? 3 : 0));
function arm(a, w, pole) { const L1 = .4, L2 = .4, d = w.clone().sub(a.sh), D2 = cl(d.length(), .12, (L1 + L2) * .985), u = d.normalize(); w = a.sh.clone().addScaledVector(u, D2); const h = Math.sqrt(Math.max(0, L1 * L1 - D2 * D2 / 4)), q = pole.clone(); q.addScaledVector(u, -q.dot(u)).normalize(); const el = a.sh.clone().addScaledVector(u, D2 / 2).addScaledVector(q, h); setBone(a.a, a.sh, el); setBone(a.b, el, w); return [el, w]; }
const cv = document.createElement('canvas'); cv.width = WW; cv.height = HH; const ox = cv.getContext('2d'); document.body.append(cv);
let ragV = 0;
window.frame = n => {
  const t = n / 30, k = tail(n), q = ss(k / .9), v = a => val(a, n), br = sin(t * 2.4); aim(n);
  const low = ss((k - .95) / .5), wave = ss((k - 1.5) / .4) * (1 - ss((k - 3.55) / .4)); // closing seconds, where the source only shows an app card
  // body: feet stay planted, hips and chest follow the tracked shoulders
  const sx = mix(v(SX), v(FX) + .02 * sin(k * 2.2), q), sy = cl((v(SY) - y0) * .8, -.2, .1), fx = v(FX), hip = mix(fx, sx, .5), slope = Math.atan2(v(D.ls[1]) - v(D.rs[1]), v(D.ls[0]) - v(D.rs[0])) * (1 - q);
  P.root.position.set(hip, 0, 0); const lean = -Math.asin(cl((sx - hip) / .7, -.4, .4)) - slope * .35, bow = cl(v(HDY) - dy0, -.1, .3) * (1 - q);
  let yaw = v(D.yaw), pt = v(D.pitch) - .23, rl = v(D.roll); const pr = n < CUTS[1] ? cl((t - PROFILE[0]) / (PROFILE[1] - PROFILE[0])) : 0; yaw += .45 * sin(pr * PI); yaw = mix(yaw, .05 * sin(k * 2), q); pt = mix(pt, .05 * sin(k * 5) * low, q); rl = mix(rl, -.07 * wave, q);
  P.body.position.set(0, .75 + sy * .4, 0); P.body.rotation.set(bow * 1.1 + .012 * br, yaw * .28, lean); P.body.scale.set(1, 1 + sy * .3 + .006 * br, 1);
  for (const l of P.leg) { const a = V(l.s * .16, .78 + sy * .4, 0), f = V(l.s * .2 + fx - hip, .12, .04), m = a.clone().lerp(f, .5).add(V(l.s * .02, 0, .06 - sy * .5)); setBone(l.a, a, m); setBone(l.b, m, f); l.f.position.set(f.x, .09, f.z + .07); }
  const e = n < N ? D.env[n] : 0, sm0 = v(D.smile), smile = mix(sm0, .9, q), gap = cl((v(D.lip) - .014) / .075), open = n < N ? mix(cl(gap * .5 + e * (.25 + .5 * gap)), .3 + .4 * e, ss((sm0 - .75) / .15)) : mix(cl(gap * .5), .34, low);
  P.head.position.set(cl((v(HDX) - dx0) * .7 + .45 * sin(lean) * .6, -.17, .17) * (1 - q), .8 - cl(bow, -.06, .22) * .45, bow * .35); P.head.rotation.set(cl(pt, -.75, .5) * .8, cl(yaw * 1.12, -1.25, 1.25) - yaw * .28, rl - lean * .7, 'YXZ'); P.head.scale.set(HS, HS * (1 + .025 * e), HS);
  // face
  const blink = Math.max(k ? cl(1 - Math.abs((k * .45) % 1 - .5) * 30) : ss((v(D.blink) - .38) / .22)), sq = .24 * ss((smile - .55) / .35), lid = Math.max(blink, sq, .1), gx = v(D.gx) * (1 - q), gy = v(D.gy) * (1 - q), bw = cl(v(D.brow) * 1.6 + .25 + .25 * e, -.4, 1);
  for (const E of P.eye) { E.pu.position.set(cl(gx * .06, -.045, .045), cl(gy * .05 + .004, -.03, .03), .02); E.pu.scale.setScalar(.95); E.lid.scale.set(1, .12 + .95 * lid, 1); E.lid.position.set(0, .112 - .1 * (.12 + .95 * lid), .007); E.b.position.set(E.s * .18, HZ + .215 + bw * .07, FZ + .012); E.b.rotation.z = -E.s * (.05 + .16 * cl(bw)); }
  drawMouth(P, open, cl(.15 + smile * 1.15), cl(v(D.lw) / .37, .78, 1.22) * mix(1, 1.12, smile));
  // arms
  S.updateMatrixWorld(true); const B0 = P.body.children[0], loc = p => B0.worldToLocal(p.clone()), dir = d => loc(d.clone().add(B0.getWorldPosition(V(0, 0, 0)))).sub(loc(B0.getWorldPosition(V(0, 0, 0)))).normalize();
  const nn = Math.min(N - 1, n), wipe = ss((t - 39.05) / .3) * (1 - low), a = P.arm[0]; let wx = WS[0][nn], wy = WS[1][nn], w1 = WS[2][nn] * (1 - low); wy -= Math.max(0, 200 - wy) * 1.1; if (wipe) { wx = mix(wx, v(D.hx) - 52 + 9 * sin(t * 13) * q, wipe); wy = mix(wy, v(D.hy) + 30 + 5 * sin(t * 9) * q, wipe); w1 = Math.max(w1, wipe); }
  const rest = V(-.47, .74, .1), ac = loc(un(wx, STRIP + wy, mix(.36, .52, wipe))), rw = rest.clone().lerp(ac, w1); const [el, w] = arm(a, rw, V(-.42, -1, -.1)); const fw = w.clone().sub(el).normalize(), hf = fw.clone().lerp(V(.45, .55, .2), .35 * w1 + .3 * wipe).normalize();
  a.h.set(w, hf, V(.35, 0, -1).lerp(V(1, 0, .1), 1 - w1).normalize(), [.55, .5, .72, .8, .85], .6);
  const la = P.arm[1], lr = V(.47, .74, .1), wv = V(.62 + .05 * sin(k * 11), 1.72, .28), [el2, w2] = arm(la, lr.lerp(wv, wave), V(.8, -.6, -.15)); const f2 = w2.clone().sub(el2).normalize().lerp(V(.25 * sin(k * 11), 1, .1), wave * .7); la.h.set(w2, f2, V(-1, 0, .1).lerp(V(0, 0, 1), wave), wave > .5 ? [.05, .02, .02, .02, .05] : [.3, .3, .35, .4, .45], 1);
  // rag hangs from the fist and trails the hand
  S.updateMatrixWorld(true); const hp = a.h.localToWorld(V(-.005, .17, -.05)), nxt = Math.min(N - 1, nn + 2), prv = Math.max(0, nn - 4), vx = seg(nxt) == seg(prv) ? (WS[0][nxt] - WS[0][prv]) * WS[2][nn] : 0, sw = cl(-vx * .012, -.9, .9); rag.position.copy(hp); rag.position.z += .05; rag.rotation.set(0, 0, sw + .05 * sin(t * 3)); rag.scale.setScalar(1.12); ragM.forEach((g, i) => { g.rotation.z = g.r0 + sw * .6 + .07 * sin(t * 4.2 + i * 2); });
  // microphone: the foam sits on the tracked blue blob
  const mp = un(v(D.mx) + 80 + (k ? 3 * sin(k * 2) : 0), STRIP + v(D.my) + 104, .85); mic.position.copy(mp); mic.rotation.set(-.12, -.28, .42); mic.updateMatrixWorld(true); const hd = mic.localToWorld(V(.02, -.33, .02)), up = V(0, 1, 0).applyQuaternion(mic.quaternion), sd = hd.clone().add(V(.95, -.62, .12)); const wr = hd.clone().add(V(.085, -.05, -.02)); rep.h.set(wr, V(-.75, .5, .35), V(-.3, -.2, -1), [.5, .85, .85, .85, .85], .4); setBone(rep.a, wr, sd);
  R.render(S, cam); ox.drawImage(R.domElement, 0, 0); return cv.toDataURL('image/jpeg', .95);
};
window.ready = true;
