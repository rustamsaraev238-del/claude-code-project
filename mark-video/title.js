// node title.js OUT.png : headline overlay, white with a black outline
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 720, height: 1280 } }); await p.setContent('<body style="margin:0;background:transparent"><canvas width=720 height=1280></canvas>');
  const w = await p.evaluate(async () => { await document.fonts.ready; const c = document.querySelector('canvas').getContext('2d'); c.font = '800 43px Inter'; c.textAlign = 'center'; c.lineJoin = 'round'; c.lineWidth = 11; c.strokeStyle = '#000'; c.fillStyle = '#fff'; const L = ['Твой кент, который сел', 'за руль в новогоднюю ночь:']; L.forEach((l, i) => c.strokeText(l, 360, 168 + i * 56)); L.forEach((l, i) => c.fillText(l, 360, 168 + i * 56)); return L.map(l => c.measureText(l).width); });
  console.log('widths', w); await p.screenshot({ path: process.argv[2], omitBackground: true }); await b.close(); })();
