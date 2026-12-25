// node render.js WORKDIR OUTDIR [t,t,...]   WORKDIR holds lips.json and node_modules/three. Without times renders all 720 frames with 4 pages; finished frames are skipped.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [W, OUT, list] = process.argv.slice(2), N = 720; fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const run = async (i, n) => {
    const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage();
    p.on('console', m => m.type() == 'error' && console.log('ERR', m.text())); p.on('pageerror', e => console.log('PAGEERR', e.message));
    await p.route('http://app/**', r => { const u = new URL(r.request().url()).pathname; if (u == '/') return r.fulfill({ contentType: 'text/html', body: `<body style="margin:0;font-family:Inter"><script>window.LIPS=${fs.readFileSync(path.join(W, 'lips.json'))}</script><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script><script type="module" src="/scene.js"></script>` }); const f = u.startsWith('/three/') ? path.join(W, 'node_modules', u) : path.join(__dirname, u); return fs.existsSync(f) ? r.fulfill({ contentType: 'text/javascript', body: fs.readFileSync(f) }) : r.fulfill({ status: 404 }); });
    await p.goto('http://app/'); await p.waitForFunction('window.ready', null, { timeout: 60000 });
    const fr = list ? list.split(',').map(t => Math.round(t * 24)) : [...Array(N).keys()];
    for (let k = i; k < fr.length; k += n) { const f = path.join(OUT, String(fr[k]).padStart(4, '0') + '.jpg'); if (!list && fs.existsSync(f)) continue; const d = await p.evaluate(t => window.frame(t), fr[k] / 24); fs.writeFileSync(f + '.t', Buffer.from(d.split(',')[1], 'base64')); fs.renameSync(f + '.t', f); }
    await b.close();
  }; const n = list ? 2 : 4, t0 = Date.now(); await Promise.all([...Array(n).keys()].map(i => run(i, n))); console.log('DONE', ((Date.now() - t0) / 1000).toFixed(0) + 's');
})();
