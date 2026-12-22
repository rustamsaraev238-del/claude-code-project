// node shot.js sheet t1 t2 ... | node shot.js frames from to dir fps
// sheet: preview stills go to ./preview
const{chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/scene.html');
const logo=['logo.svg','logo.png','logo.jpg'].find(f=>fs.existsSync(__dirname+'/'+f));if(logo)await p.evaluate(async src=>{const i=new Image();i.src=src;await i.decode();window.LOGO={src,ar:i.naturalWidth/i.naturalHeight}},logo);
await p.evaluate(()=>Promise.all(["400 40px 'Russo One'","700 40px 'Balsamiq Sans'"].map(f=>document.fonts.load(f,'Aя№'))));
const[m,...a]=process.argv.slice(2);const t0=Date.now();
if(m=='sheet')for(const t of a){await p.evaluate(t=>render(+t),t);await p.screenshot({path:`${__dirname}/preview/${(+t).toFixed(2).padStart(5,'0')}.jpg`,type:'jpeg',quality:85})}
else for(let i=+a[0];i<+a[1];i++){await p.evaluate(t=>render(t),i/+a[3]);await p.screenshot({path:`${a[2]}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:94})}
console.log('ms',Date.now()-t0);await b.close()})()
