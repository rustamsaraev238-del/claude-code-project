// draws caption.png (1080x1920, transparent) in the BAZA title style
const {chromium}=require('playwright'),fs=require('fs');(async()=>{
const f=n=>`url(data:font/ttf;base64,${fs.readFileSync(__dirname+'/'+n).toString('base64')})`;
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<style>@font-face{font-family:M;src:${f('m-cyrillic.ttf')};unicode-range:U+0400-04FF}@font-face{font-family:M;src:${f('m-latin.ttf')};unicode-range:U+0000-00FF}
body{margin:0;background:transparent}div{position:absolute;left:40px;width:900px;top:985px;text-align:center;font:800 54px/68px M;color:#fff3d6;text-transform:uppercase;paint-order:stroke;-webkit-text-stroke:12px #2a1710;text-shadow:0 6px 14px rgba(0,0,0,.45)}</style>
<div>Когда врач решил<br>проконсультироваться<br>с чатом GPT<br>по поводу лечения</div>`);
await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:__dirname+'/caption.png',omitBackground:true});await b.close()})()
