// node shot.js sheet t1 t2 ...          stills into ./preview
// node shot.js frames from to dir fps   frame range for the video
const{chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.message);process.exit(1)});
await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(()=>Promise.all(["400 40px Lobster","900 40px Rubik"].map(f=>document.fonts.load(f,'Aя2'))));
const[m,...a]=process.argv.slice(2);
if(m=='sheet'){fs.mkdirSync(__dirname+'/preview',{recursive:true});for(const t of a){await p.evaluate(t=>render(+t),t);await p.screenshot({path:`${__dirname}/preview/${(+t).toFixed(2).padStart(5,'0')}.jpg`,type:'jpeg',quality:85})}}
else for(let i=+a[0];i<+a[1];i++){await p.evaluate(t=>render(t),i/+a[3]);await p.screenshot({path:`${a[2]}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:94})}
await b.close()})().catch(e=>{console.error(e);process.exit(1)})
