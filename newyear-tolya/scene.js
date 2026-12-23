// render(t) draws the frame at t seconds; everything is a pure function of time.
const C={r:'#dc3a2f',rd:'#a8231f',g:'#ffc94d',gd:'#d18a1c',c:'#fff4e0',cd:'#ecd6b6',gr:'#1f8a5b',grd:'#14613f',br:'#6b3f2a',k:'#2b1a1c'};
let T=0;const M=TIMING;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ez=x=>1-Math.pow(1-cl(x),3),io=x=>{x=cl(x);return x*x*(3-2*x)};
const pop=(t0,d=.45)=>{const x=cl((T-t0)/d);return x<=0?0:1+2.9*Math.pow(x-1,3)+1.9*Math.pow(x-1,2)};
const rnd=n=>{const x=Math.sin(n*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const g=(tr,s,ex='')=>`<g transform="${tr}" ${ex}>${s}</g>`;
const tx=(s,x,y,z,fill,f='Lobster',ex='')=>`<text x="${x}" y="${y}" font-size="${z}" text-anchor="middle" font-family="${f}" font-weight="${f=='Rubik'?900:400}" fill="${fill}" ${ex}>${s}</text>`;
// lettering with a solid drop edge
const title=(s,x,y,z,t0,fill=C.c,edge=C.rd,f='Lobster')=>{const k=pop(t0);if(!k)return'';const o=`stroke="${edge}" stroke-width="${z*.14}" stroke-linejoin="round"`;return g(`translate(${x},${y}) scale(${k})`,tx(s,0,z*.07,z,edge,f,o)+tx(s,0,0,z,edge,f,o)+tx(s,0,0,z,fill,f))};
const star=(r,q=.45,n=5)=>{let p='';for(let i=0;i<n*2;i++){const a=Math.PI*i/n-Math.PI/2,k=i%2?r*q:r;p+=`${(Math.cos(a)*k).toFixed(1)},${(Math.sin(a)*k).toFixed(1)} `}return p};
const spark=(x,y,r,fill='#fff')=>r>.5?`<polygon transform="translate(${x},${y})" points="${star(r,.22,4)}" fill="${fill}"/>`:'';

const defs=`<defs><linearGradient id="sky" x2="0" y2="1"><stop offset="0" stop-color="#0b1f4b"/><stop offset=".55" stop-color="#27508f"/><stop offset="1" stop-color="#7f8fc9"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".9"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>
<linearGradient id="gold" x2="0" y2="1"><stop offset="0" stop-color="#fff0a6"/><stop offset=".5" stop-color="#ffc94d"/><stop offset="1" stop-color="#ee9a22"/></linearGradient>
<radialGradient id="glass" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".45" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></radialGradient></defs>`;
const glow=(x,y,r,o=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="url(#glow)" opacity="${o}"/>`;

function snow(n=90,seed=0){let s='';for(let i=0;i<n;i++){const z=.35+rnd(i+seed)*.95,y=(rnd(i+seed+200)*2000+T*(130+190*z))%2000-40,x=rnd(i+seed+100)*1160-40+Math.sin(T*1.3+i)*28*z;s+=`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(z*8.5).toFixed(1)}" fill="#fff" opacity="${(.45+z*.4).toFixed(2)}"/>`}return s}
const fir=(x,y,s,c='#1d5a5c')=>g(`translate(${x},${y}) scale(${s})`,`<rect x="-10" y="-20" width="20" height="30" fill="#4b3140"/>`+[0,1,2].map(i=>`<path d="M0,${-230+i*55}Q${30+i*8},${-150+i*55} ${70+i*18},${-110+i*50}Q0,${-85+i*50} ${-70-i*18},${-110+i*50}Q${-30-i*8},${-150+i*55} 0,${-230+i*55}Z" fill="${c}"/><path d="M0,${-230+i*55}Q${14+i*5},${-185+i*55} ${32+i*8},${-160+i*52}Q0,${-172+i*52} ${-32-i*8},${-160+i*52}Q${-14-i*5},${-185+i*55} 0,${-230+i*55}Z" fill="#eaf3ff"/>`).reverse().join(''));
function house(x,y,s,c,i){const f=.8+.2*Math.sin(T*3+i*2);let q=`<rect x="-90" y="-130" width="180" height="140" fill="${c}"/><rect x="42" y="-245" width="32" height="80" fill="#6d3b46"/><path d="M-122,-122L0,-240L122,-122Z" fill="#4b2f4d"/><path d="M-134,-116Q-120,-150 0,-258Q120,-150 134,-116Q110,-98 88,-116Q66,-96 44,-114Q22,-94 0,-114Q-22,-94 -44,-114Q-66,-96 -88,-116Q-110,-98 -134,-116Z" fill="#f3f8ff"/>`;
 for(const w of[-58,18])q+=`<rect x="${w}" y="-84" width="42" height="50" rx="4" fill="#ffd36a" opacity="${f}"/><path d="M${w+21},-84v50M${w},-59h42" stroke="${c}" stroke-width="5"/>`;
 for(let k=0;k<4;k++){const p=(T*.35+k/4+i*.13)%1;q+=`<circle cx="${58+Math.sin(p*5)*16+p*26}" cy="${-255-p*130}" r="${10+p*24}" fill="#dfe6fa" opacity="${.45*(1-p)}"/>`}
 return g(`translate(${x},${y}) scale(${s})`,q)}
function night(moon=1){let s=`<rect width="1080" height="1920" fill="url(#sky)"/>`;
 for(let i=0;i<60;i++)s+=`<circle cx="${rnd(i+5)*1080}" cy="${rnd(i+77)*1000}" r="${1.5+rnd(i)*3}" fill="#fff" opacity="${.35+.6*Math.abs(Math.sin(T*1.5+i*1.7))}"/>`;
 if(moon)s+=glow(870,250,300,.55)+`<circle cx="870" cy="250" r="88" fill="#fff3cf"/><circle cx="845" cy="230" r="15" fill="#f1dcA8"/><circle cx="895" cy="275" r="22" fill="#f1dca8"/>`;
 s+=`<path d="M0,1230Q200,1080 430,1190T820,1130T1080,1200V1920H0Z" fill="#a9b9e3"/>`;
 [[70,1215,.7],[190,1180,.9],[930,1185,.95],[1030,1215,.7],[450,1215,.55],[620,1200,.6]].forEach(f=>s+=fir(...f,'#2b6272'));
 s+=house(330,1255,.85,'#b4524d',1)+house(770,1245,.95,'#c98444',2)+house(545,1265,.65,'#5f7f9f',3);
 return s+`<path d="M0,1330Q260,1210 560,1290T1080,1260V1920H0Z" fill="#d7e2f8"/>`+fir(60,1420,1.25)+fir(1030,1410,1.35)+`<path d="M0,1500Q300,1400 600,1450T1080,1430V1920H0Z" fill="#f6faff"/><path d="M0,1700Q400,1630 1080,1720V1920H0Z" fill="#e3ecfb"/>`}

// goat, origin between the hooves, ~600 tall. arms: hand points [lx,ly,rx,ry]
function goat(x,y,s,o={}){const{a=[-150,-190,150,-190],rot=0,open=0,look=0,sq=0}=o;const b=Math.sin(T*7);let q='';
 const arm=(X,Y,sd)=>{const sx=sd*88,sy=-300,mx=(sx+X)/2+sd*34,my=(sy+Y)/2+26;return`<path d="M${sx},${sy}Q${mx},${my} ${X},${Y}" fill="none" stroke="${C.rd}" stroke-width="58" stroke-linecap="round"/><path d="M${sx},${sy}Q${mx},${my} ${X},${Y}" fill="none" stroke="${C.r}" stroke-width="48" stroke-linecap="round"/><circle cx="${X}" cy="${Y}" r="33" fill="${C.c}"/><circle cx="${X+sd*4}" cy="${Y-4}" r="24" fill="${C.br}"/>`};
 q+=`<ellipse cx="0" cy="2" rx="150" ry="20" fill="#24406f" opacity=".22"/>`;
 for(const d of[-1,1])q+=`<path d="M${d*48},-120V-30" stroke="${C.cd}" stroke-width="54"/><path d="M${d*48-34},0Q${d*48-34},-40 ${d*48},-42Q${d*48+34},-40 ${d*48+34},0Z" fill="${C.br}"/>`;
 q+=`<path d="M-105,-300C-150,-200 -140,-90 0,-86C140,-90 150,-200 105,-300C70,-350 -70,-350 -105,-300Z" fill="${C.r}"/><path d="M-133,-190Q0,-150 133,-190L131,-150Q0,-108 -131,-150Z" fill="${C.c}"/>`;
 for(let i=-2;i<=2;i++)q+=`<polygon transform="translate(${i*46},${-148-Math.abs(i)*5})" points="${star(15,.4,6)}" fill="${C.gr}"/>`;
 q+=`<path d="M-122,-122Q0,-60 122,-122L112,-98Q0,-48 -112,-98Z" fill="${C.rd}"/>`;
 q+=arm(a[0],a[1],-1)+arm(a[2],a[3],1);
 // head
 let h='';
 for(const d of[-1,1])h+=`<path d="M${d*62},-92C${d*110},-190 ${d*180},-150 ${d*158},-92C${d*146},-122 ${d*118},-120 ${d*96},-58Z" fill="#c08a4e"/><path d="M${d*96},-122l${d*20},22M${d*120},-140l${d*8},28" stroke="#94632f" stroke-width="7" stroke-linecap="round"/>`+g(`translate(${d*98},-20) rotate(${d*(14+b*4)})`,`<path d="M0,-22C${d*60},-52 ${d*110},-12 ${d*112},22C${d*70},34 ${d*20},28 0,18Z" fill="${C.cd}"/><path d="M${d*16},-8C${d*50},-26 ${d*80},-4 ${d*88},12C${d*56},18 ${d*26},14 ${d*16},8Z" fill="#f3a59a"/>`);
 h+=`<path d="M-34,98Q-26,176 ${b*5},188Q30,170 36,98Z" fill="${C.cd}"/>`;
 h+=`<path d="M-108,-40C-112,-120 112,-120 108,-40C108,30 84,120 0,122C-84,120 -108,30 -108,-40Z" fill="${C.c}"/><ellipse cx="0" cy="62" rx="70" ry="54" fill="#ffe3c9"/><path d="M-20,30Q0,22 20,30Q14,50 0,52Q-14,50 -20,30Z" fill="${C.k}"/>`;
 const bl=(T%2.7)<.12;for(const d of[-1,1])h+=(bl?`<path d="M${d*48-18},-16q18,14 36,0" fill="none" stroke="${C.k}" stroke-width="8" stroke-linecap="round"/>`:`<ellipse cx="${d*48}" cy="-18" rx="21" ry="26" fill="${C.k}"/><circle cx="${d*48+look*8+6}" cy="-28" r="8" fill="#fff"/><circle cx="${d*48+look*8-6}" cy="-8" r="4" fill="#fff"/>`)+`<ellipse cx="${d*78}" cy="26" rx="22" ry="14" fill="#ff9d8c" opacity=".75"/><path d="M${d*30},-58q${d*18},-14 ${d*36},0" fill="none" stroke="#b99069" stroke-width="8" stroke-linecap="round"/>`;
 h+=open?`<path d="M-34,66Q0,78 34,66Q30,${70+open*42} 0,${72+open*42}Q-30,${70+open*42} -34,66Z" fill="#8c1f2b"/><ellipse cx="0" cy="${66+open*34}" rx="16" ry="${open*8}" fill="#ff8a8a"/>`:`<path d="M-30,68Q0,96 30,68" fill="none" stroke="${C.k}" stroke-width="8" stroke-linecap="round"/>`;
 // Santa hat
 h+=`<path d="M-84,-88C-60,-190 20,-240 ${98+b*4},-186C70,-180 74,-130 84,-88Z" fill="${C.r}"/><path d="M20,-190Q60,-160 62,-96L84,-88C74,-130 70,-180 98,-186Q60,-212 20,-190Z" fill="${C.rd}"/><circle cx="${106+b*5}" cy="-178" r="27" fill="#fff"/><rect x="-100" y="-114" width="200" height="44" rx="22" fill="#fff"/>`;
 q+=g(`translate(0,-425) rotate(${b*2.5+rot})`,h);
 // scarf
 q+=`<path d="M-84,-322Q0,-276 84,-322L90,-286Q0,-238 -90,-286Z" fill="${C.gr}"/><path d="M34,-284L78,-292L${88+b*6},-196L${46+b*6},-190Z" fill="${C.gr}"/><path d="M38,-262l44,-8M42,-232l44,-8" stroke="${C.g}" stroke-width="9"/>`;
 return g(`translate(${x},${y}) scale(${s*(1+sq)},${s*(1-sq)})`,q)}

function confetti(x,y,t0,n,seed=0,pw=1){const t=T-t0;if(t<0||t>3)return'';let s='';const col=[C.r,C.g,C.gr,'#fff','#5cc3e8'];for(let i=0;i<n;i++){const a=-Math.PI/2+(rnd(i+seed)-.5)*2.1,v=(900+rnd(i+seed+40)*1300)*pw,k=(1-Math.exp(-2.4*t))/2.4,X=x+Math.cos(a)*v*k,Y=y+Math.sin(a)*v*k+330*t*t;s+=`<rect transform="translate(${X.toFixed(1)},${Y.toFixed(1)}) rotate(${(T*400*(rnd(i)-.5)+i*40).toFixed(0)}) scale(1,${Math.cos(T*8+i).toFixed(2)})" x="-13" y="-9" width="26" height="18" rx="${i%3?3:9}" fill="${col[i%5]}"/>`}return s}

const S={};
S.box=a=>{const op=a+1.05,t=T-op,wob=T<op?Math.sin(T*38)*5*cl((T-a)*1.2)*(Math.sin(T*6)>-.3?1:.2):0,j=T<op?-Math.abs(Math.sin(T*9))*22:0;
 let s=night();const X=540,Y=1660,op2=ez(t/.3);
 s+=T>op?glow(X,Y-260,620*op2,.6):'';
 // goat springs out of the box
 if(t>0){const k=pop(op,.55);s+=`<clipPath id="inbox"><path d="M0,0H1080V${Y-200}H0Z"/></clipPath>`+g('',g(`translate(${X},${Y-90+(1-k)*360})`,goat(0,0,1.02,{a:[-205,-440+Math.sin(T*9)*18,205,-440-Math.sin(T*9)*18],open:1})),'clip-path="url(#inbox)"')}
 let bx=`<ellipse cx="0" cy="4" rx="270" ry="26" fill="#24406f" opacity=".25"/><path d="M-225,-290H225L210,0H-210Z" fill="${C.r}"/><path d="M95,-290H225L210,0H90Z" fill="${C.rd}" opacity=".55"/><path d="M-42,-290H42V0H-42Z" fill="url(#gold)"/>`;
 for(const[p,q]of[[-150,-220],[-110,-90],[-165,-130],[120,-200],[165,-100],[115,-60]])bx+=`<polygon transform="translate(${p},${q})" points="${star(17,.4,6)}" fill="#ffd9c9" opacity=".85"/>`;
 const lid=`<rect x="-250" y="-66" width="500" height="80" rx="12" fill="#e94a3c"/><rect x="-42" y="-66" width="84" height="80" fill="url(#gold)"/><path d="M0,-66C-60,-190 -190,-170 -160,-100C-140,-64 -50,-62 0,-66C60,-190 190,-170 160,-100C140,-64 50,-62 0,-66Z" fill="url(#gold)" stroke="${C.gd}" stroke-width="7"/><circle cy="-76" r="30" fill="${C.g}" stroke="${C.gd}" stroke-width="7"/>`;
 s+=g(`translate(${X},${Y+j}) rotate(${wob})`,bx+(T<op?g('translate(0,-280)',lid):''));
 if(t>0&&t<1.6)s+=g(`translate(${X+t*900},${Y-280-1900*t+1500*t*t}) rotate(${t*420})`,lid);
 s+=confetti(X,Y-300,op,80);
 'ТОЛЯ'.split('').forEach((c,i)=>{const t1=op+.18+i*.1,k=ez((T-t1)/.45);if(T<t1)return;const fx=[185,420,655,895][i],fy=[640,575,575,640][i],x=X+(fx-X)*k,y=1300+(fy-1300)*k-Math.sin(k*Math.PI)*170,b=k>=1?Math.sin((T-t1)*5+i)*9:0;const o=`stroke="${C.rd}" stroke-width="34" stroke-linejoin="round"`;
  s+=g(`translate(${x},${y+b}) rotate(${[-10,-3,3,10][i]+(1-k)*200}) scale(${.2+.8*k})`,tx(c,0,16,300,C.rd,'Rubik',o)+tx(c,0,0,300,C.rd,'Rubik',o)+tx(c,0,0,300,'url(#gold)','Rubik'))});
 return s+snow()+title('Дружище!',540,850,130,op+.95)};

S.tree=a=>{let s=night(0);const X=440,Y=1660,on=cl((T-a-.5)/1);
 s+=glow(X,1200,760,.55*on);let q=`<rect x="-42" y="-70" width="84" height="90" fill="#6b3f2a"/>`;
 const tier=[[ -60,390,300],[-250,330,290],[-430,262,270],[-590,185,240]];
 tier.forEach(([y,w,h],i)=>{let e=`M0,${y-h}Q${w*.35},${y-h*.35} ${w},${y}`;const n=6;for(let k=0;k<n;k++){const x1=w-(k+1)*2*w/n;e+=`Q${x1+w/n},${y+46} ${x1},${y+(k==n-1?0:8)}`}
  q+=`<path d="${e}Q${-w*.35},${y-h*.35} 0,${y-h}Z" fill="${['#17694a','#1b7753','#20865d','#269568'][i]}"/><path d="M${w},${y}Q${w*.62},${y-34} ${w*.5},${y-80}Q${w*.66},${y-70} ${w*.62},${y-h*.33}Q${w*.8},${y-40} ${w},${y}Z" fill="#fff" opacity=".9"/><path d="M${-w},${y}Q${-w*.62},${y-34} ${-w*.5},${y-80}Q${-w*.66},${y-70} ${-w*.62},${y-h*.33}Q${-w*.8},${y-40} ${-w},${y}Z" fill="#fff" opacity=".9"/>`});
 const col=['#ff5a4a','#ffd34d','#6fe0ff','#ff9be0','#fff'];
 tier.forEach(([y,w],i)=>{const n=8-i;let p='';for(let k=0;k<=n;k++){const u=k/n*2-1,bx=u*w*.8,by=y-52+(1-u*u)*44;p+=(k?'L':'M')+bx+','+by}q+=`<path d="${p}" fill="none" stroke="#0f4a35" stroke-width="6"/>`;
  for(let k=0;k<=n;k++){const u=k/n*2-1,bx=u*w*.8,by=y-52+(1-u*u)*44,lit=on*4.4>i+k*.05?.65+.35*Math.sin(T*8+k*2+i):0,c=col[(k+i)%5];q+=lit?`<circle cx="${bx}" cy="${by}" r="34" fill="${c}" opacity="${.35*lit}"/>`:'';q+=`<circle cx="${bx}" cy="${by}" r="15" fill="${lit?c:'#3d6b62'}"/>`}
  for(const u of[-.42,.05,.5])q+=g(`translate(${u*w},${y-120+Math.abs(u)*30}) rotate(${Math.sin(T*3+u*9+i)*7})`,i==3&&u!=.05?'':`<rect x="-7" y="-36" width="14" height="12" fill="${C.gd}"/><circle r="27" fill="${[C.r,C.g,'#4aa3e0'][(i+Math.round(u*3+3))%3]}"/><circle cx="-9" cy="-9" r="7" fill="#fff" opacity=".8"/>`)});
 const k=pop(a+1.35,.5);if(k)q+=glow(0,-835,230*k)+g(`translate(0,-835) rotate(${Math.sin(T*3)*6}) scale(${k})`,`<polygon points="${star(82)}" fill="url(#gold)" stroke="${C.gd}" stroke-width="8" stroke-linejoin="round"/>`);
 s+=g(`translate(${X},${Y})`,q);
 for(const[x,w,h,c,d]of[[190,170,130,'#4aa3e0','#fff'],[340,130,170,C.r,C.g],[610,150,110,C.g,C.r]])s+=`<g transform="translate(${x},1700)"><rect x="${-w/2}" y="${-h}" width="${w}" height="${h}" rx="6" fill="${c}"/><path d="M0,${-h}V0" stroke="${d}" stroke-width="24"/><path d="M0,${-h}c-50,-60 -76,-10 0,0c50,-60 76,-10 0,0" fill="none" stroke="${d}" stroke-width="13"/></g>`;
 const hop=Math.abs(Math.sin((T-a)*6.5));s+=goat(860,1740-hop*50,.8,{a:[-180,-430,180,-430],open:.8,look:-1,sq:hop<.2?.04:0});
 for(let i=0;i<14;i++)s+=spark(X+(rnd(i)-.5)*760,780+rnd(i+30)*820,on*26*Math.max(0,Math.sin(T*5+i*2.3)));
 return s+snow()+title('С Новым',540,330,190,a+.35)+title('годом!',540,520,190,a+.65,C.g)};

const art={
 health:t=>{const b=1+.07*Math.pow(Math.abs(Math.sin(t*5)),6)*2,f=Math.sin(t*5)*12;const arm=d=>`<path d="M${d*120},10Q${d*215},50 ${d*212},${-60+f}" fill="none" stroke="#b9202b" stroke-width="38" stroke-linecap="round"/><circle cx="${d*170}" cy="22" r="33" fill="#b9202b"/><circle cx="${d*208}" cy="${-78+f}" r="33" fill="#fff"/>`;
  return arm(-1)+arm(1)+g(`scale(${b})`,`<path d="M0,165C-210,30 -185,-140 -80,-140C-35,-140 -8,-112 0,-84C8,-112 35,-140 80,-140C185,-140 210,30 0,165Z" fill="#f2453d"/><path d="M-120,-60Q-116,-102 -76,-106" fill="none" stroke="#ffc1b5" stroke-width="18" stroke-linecap="round"/><circle cx="-46" cy="-26" r="15" fill="${C.k}"/><circle cx="46" cy="-26" r="15" fill="${C.k}"/><circle cx="-41" cy="-31" r="5" fill="#fff"/><circle cx="51" cy="-31" r="5" fill="#fff"/><path d="M-36,14Q0,64 36,14Z" fill="#7d1320"/>`)},
 friends:t=>{const c=Math.pow(Math.max(0,Math.cos((t-M.w2-.6)*7.5)),2),d=46*(1-c);const mug=(sd,col)=>g(`translate(${sd*(76+d)},30) rotate(${-sd*(4+c*9)})`,`<path d="M${sd*66},-50h${sd*26}q${sd*36},0 ${sd*36},38v24q0,38 ${-sd*36},38h${-sd*26}" fill="none" stroke="${col}" stroke-width="24"/><rect x="-78" y="-90" width="156" height="200" rx="24" fill="${col}"/><rect x="-78" y="-24" width="156" height="60" fill="#fff" opacity=".9"/>`+[-46,0,46].map(x=>`<polygon transform="translate(${x},6)" points="${star(19,.4,6)}" fill="${col}"/>`).join('')+`<path d="M-90,-84q-10,-42 32,-42q14,-34 52,-22q34,-22 56,12q44,2 38,52q-20,22 -44,6q-22,20 -46,0q-24,22 -46,0q-24,14 -42,-6Z" fill="#fff6e6"/>`);
  let s=mug(-1,C.r)+mug(1,'#1f8a5b');if(c>.4)for(let i=0;i<7;i++){const a=-Math.PI/2+(i-3)*.36,r=60+c*90;s+=`<path d="M${Math.cos(a)*r},${-110+Math.sin(a)*r}l${Math.cos(a)*36},${Math.sin(a)*36}" stroke="${C.g}" stroke-width="13" stroke-linecap="round"/>`}return s},
 luck:t=>{let s=g(`rotate(${Math.sin(t*4)*8})`,`<path d="M-96,-150C-190,-20 -150,150 0,152C150,150 190,-20 96,-150" fill="none" stroke="${C.gd}" stroke-width="80"/><path d="M-96,-150C-190,-20 -150,150 0,152C150,150 190,-20 96,-150" fill="none" stroke="url(#gold)" stroke-width="62"/>`+[[-134,-60],[-128,30],[-76,112],[134,-60],[128,30],[76,112]].map(p=>`<circle cx="${p[0]}" cy="${p[1]}" r="11" fill="#8a5410"/>`).join('')+g('translate(0,-10) scale(1.05)',`<path d="M0,0Q20,60 8,96" fill="none" stroke="#136b3d" stroke-width="12"/>`+[0,90,180,270].map(r=>g(`rotate(${r+45})`,`<path d="M0,0C-60,-28 -46,-84 0,-62C46,-84 60,-28 0,0Z" fill="#35b56a"/><path d="M0,-6V-44" stroke="#1c8a4a" stroke-width="5"/>`)).join('')));
  for(let i=0;i<8;i++)s+=spark(Math.cos(i*.8)*215,Math.sin(i*.8)*200,28*Math.max(0,Math.sin(t*6+i*1.9)),'#fff3b0');return s}};
S.wish=()=>{const w=[[M.w1,'health','Крепкого','здоровья','#7d1626','#b32a33','#ffe7d6'],[M.w2,'friends','Верных','друзей','#0d4a3c','#177458','#fff0cf'],[M.w3,'luck','Большой','удачи','#1b2f6b','#3355a4','#e2efff']];
 const cam=io((T-M.w2+.28)/.56)+io((T-M.w3+.28)/.56);let s='';
 w.forEach(([a,id,l1,l2,c1,c2,c3],i)=>{const x=(i-cam)*1080;if(Math.abs(x)>1079)return;let q=`<rect width="1081" height="1920" fill="${c1}"/>`;
  for(let k=0;k<22;k++)q+=`<circle cx="${rnd(k+i*50)*1080}" cy="${rnd(k+i*50+9)*1920}" r="${40+rnd(k+3)*90}" fill="${k%3?c2:'#ffd77a'}" opacity="${(k%3?.5:.13)*(.7+.3*Math.sin(T*2+k))}"/>`;
  const dt=Math.max(0,T-a+(i?.28:0)),sw=Math.sin(dt*4.6)*15*Math.exp(-dt*1.15)*(i?1:-1),dr=i?0:(1-pop(a-.1,.5))*-900;
  q+=g(`translate(540,${60+dr}) rotate(${sw})`,`<path d="M0,-300V330" stroke="${C.g}" stroke-width="9"/>`+g('translate(0,760)',`<rect x="-52" y="-432" width="104" height="70" rx="12" fill="url(#gold)"/><circle r="378" fill="${c3}"/>`+`<circle r="378" fill="url(#glass)" opacity=".8"/>`+g(`scale(1.24) rotate(${-sw*.6})`,art[id](T))+`<path d="M-300,-110A320,320 0 0 1 -130,-292" fill="none" stroke="#fff" stroke-width="30" stroke-linecap="round" opacity=".85"/>`));
  s+=g(`translate(${x},0)`,q+title(l1,540,1420,165,a+.1)+title(l2,540,1610,190,a+.28,C.g))});
 // fir garland across the top, moves with the camera
 let f='';for(let k=0;k<64;k++){const x=k*52-cam*1080-30;if(x<-160||x>1240)continue;const y=60+Math.sin(k*.6)*26;for(let j=0;j<7;j++)f+=`<path d="M${x},${y}l${Math.cos(j*.5+.05)*88*(j%2?1:-1)},${40+j*13}" stroke="${j%2?'#1f7a55':'#2a9468'}" stroke-width="12" stroke-linecap="round"/>`;if(k%3==0)f+=`<circle cx="${x}" cy="${y+66}" r="40" fill="${C.g}" opacity="${.2+.2*Math.sin(T*7+k)}"/><circle cx="${x}" cy="${y+66}" r="17" fill="${[C.r,C.g,'#7fe0ff'][k/3%3]}"/>`}
 return s+f+snow(60,500)};

function firework(x,y,t0,c,r=330,seed=0){const t=T-t0;if(t<-.45||t>1.7)return'';if(t<0){const k=1+t/.45;return`<path d="M${x},${1300+(y-1300)*ez(k)}v${70*(1-k)+20}" stroke="${c}" stroke-width="9" stroke-linecap="round"/>`}
 const k=1-Math.exp(-3.2*t),o=cl(1.5-t*.95);let s=glow(x,y,r*1.3,.5*cl(1-t*1.6));for(let ring=0;ring<2;ring++){const n=ring?12:20;for(let i=0;i<n;i++){const a=i*2*Math.PI/n+seed+ring*.2,R=r*(ring?.55:1)*k,R0=R*(.45+.5*cl(t*.7)),f=t*t*60;s+=`<path d="M${(x+Math.cos(a)*R0).toFixed(1)},${(y+Math.sin(a)*R0+f*.7).toFixed(1)}L${(x+Math.cos(a)*R).toFixed(1)},${(y+Math.sin(a)*R+f).toFixed(1)}" stroke="${ring?'#fff':c}" stroke-width="${ring?6:10}" stroke-linecap="round" opacity="${o.toFixed(2)}"/>`}}return s}
const FW=[[250,420,.35,'#ffd34d'],[830,360,.75,'#ff6a5a'],[540,260,1.2,'#7fe6ff'],[180,760,1.65,'#ff9be0'],[900,720,1.95,'#8df0a5'],[400,300,2.35,'#ffd34d'],[760,420,2.75,'#ff6a5a'],[220,480,3.1,'#7fe6ff']];
S.end=a=>{let s=night(0);FW.forEach((f,i)=>s+=firework(f[0],f[1],a+f[2],f[3],330,i));
 const hug=ez((T-a-1.7)/.4),w=Math.sin(T*8)*14,bob=Math.abs(Math.sin((T-a)*6.2))*24;
 s+=goat(540,1780-bob,1.12,{a:[-150-hug*95,-430+hug*110+w,150+hug*95,-430+hug*110-w],open:1});
 s+=title('Счастливого',540,330,165,a+.3);
 '2027'.split('').forEach((c,i)=>{const k=pop(a+.75+i*.11);if(!k)return;const o=`stroke="${C.rd}" stroke-width="36" stroke-linejoin="round"`;s+=g(`translate(${186+i*236},${670+Math.sin(T*4+i)*8}) scale(${k}) rotate(${[-5,3,-3,5][i]})`,tx(c,0,18,330,C.rd,'Rubik',o)+tx(c,0,0,330,C.rd,'Rubik',o)+tx(c,0,0,330,'url(#gold)','Rubik'))});
 return s+title('Толя, обнимаю!',540,880,138,a+1.7)+confetti(140,1500,a+1.7,45,300,1)+confetti(940,1500,a+1.7,45,400,1)+snow()};

// snowdrift sweeping up over a cut at time c
function wipe(c){const p=(T-c)/.36;if(Math.abs(p)>=1)return'';const top=p<0?1920-(1+p)*2160:-240,bot=p<0?2200:2060-p*2300;const e=(y,d)=>{let q='';for(let i=0;i<6;i++)q+=`q${d*108},${i%2?-120:-170} ${d*216},0`;return q};
 return`<path d="M-100,${top+130}${e(0,1)}V${bot}${e(0,-1)}Z" fill="#fff"/><path d="M-100,${top+230}${e(0,1)}V${bot-10}H-100Z" fill="#e6eefc" opacity="${p<0?.8:0}"/>`}

function render(t){T=t;const s=t<M.tree?S.box(M.box):t<M.w1?S.tree(M.tree):t<M.end?S.wish():S.end(M.end);
 document.getElementById('r').innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}${s}${[M.tree,M.w1,M.end].map(wipe).join('')}</svg>`}
