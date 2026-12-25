# audio.py WORKDIR : needs voc.wav (vocals, 44.1 kHz) and voc_dn.wav (denoised, 16 kHz) from the source clip.
# Writes voice.wav (dialogue only), mix.wav (dialogue + household sounds, no music), lips.json (mouth per frame).
import sys,json,numpy as np,soundfile as sf
W=sys.argv[1]+'/';SR=44100;OFF=1.8;D=34.9;N=int(D*SR);  # OFF: the intro is 1.8 s longer, all times below are counted after it
rng=np.random.default_rng(2)
warp=lambda t:t if t<22.6 else 22.6+(t-22.6)*5.2/2.1 if t<24.7 else t+3.1   # same stretch as in scene.js
v,_=sf.read(W+'voc.wav');v=v.mean(1);d,_=sf.read(W+'voc_dn.wav')
h=441;n=len(v)//h
e=np.array([(v[i*h:i*h+882]**2).mean()**.5 for i in range(n)])+1e-6;g=np.array([(d[i*160:i*160+320]**2).mean()**.5 if i*160<len(d)-9 else 0 for i in range(n)])
G=np.convolve(np.clip(1.25*g/e,0,1),np.ones(5)/5,'same')
# who, source start, source end, start in the new track, lowest gain
LINES=[('dad',0,4.62,3.0,.15),('bro',4.68,5.72,7.68,.75),('son',5.74,8.14,8.74,.15),('son',9.78,10.76,11.7,.1),('bro',10.76,11.99,12.68,.3),('son',12.0,12.97,13.92,.1),('son',13.12,14.26,18.0,.1),('son',25.58,27.86,25.0,.2),('son',28.36,29.4,27.5,.2)]
vo=np.zeros(N);lips={k:[0]*720 for k in('dad','bro','son')}
for who,a,b,t,lo in LINES:
    i,j=int(a*SR),int(b*SR);x=v[i:j].copy();k=np.interp(np.arange(i,j)/h,np.arange(n),np.clip(G,lo,1));x*=k
    f=int(.02*SR);x[:f]*=np.linspace(0,1,f);f=int(.07*SR);x[-f:]*=np.linspace(1,0,f);x*=.13/((x[abs(x)>.02]**2).mean()**.5)
    o=int((warp(t)+OFF)*SR);vo[o:o+len(x)]+=x
    for q in range(int(t*24),min(720,int((t+b-a)*24)+1)):
        c=int((warp(q/24)+OFF)*SR);s=vo[max(0,c-500):c+1300];lips[who][q]=round(float(min(1,max(0,(s**2).mean()**.5/.15-.08))),3)
json.dump(lips,open(W+'lips.json','w'))
fx=np.zeros(N+SR*3);tt=lambda s:np.arange(int(s*SR))/SR
def add(b,t,a,g):i=int((warp(t)+OFF)*SR);b[i:i+len(a)]+=a*g
hz=lambda m:440*2**((m-69)/12)
bell=lambda m,d=1.1:(lambda x,f:(np.sin(2*np.pi*f*x)*np.exp(-x*4)+.35*np.sin(2*np.pi*f*3.01*x)*np.exp(-x*9)+.12*np.sin(2*np.pi*f*6.2*x)*np.exp(-x*20))*np.minimum(1,x*400))(tt(d),hz(m))
thump=lambda f=70,d=.3,k=14:(lambda x:np.sin(2*np.pi*(f*x+f*.15*(1-np.exp(-x*30))))*np.exp(-x*k))(tt(d))
def noise(d,k,sm):x=tt(d);return np.convolve(rng.normal(size=len(x)),np.ones(sm)/sm**.5,'same')*np.exp(-x*k)
# clock ticks, then midnight: chime, party poppers, glasses
tick=lambda f:thump(f,.05,95)
for k,t in enumerate((-1.75,-1.4,-1.05)):add(fx,t,tick(1100 if k%2 else 850),.3)
def chime(f=165,d=4.2):  # big tower bell: hum, prime, minor third, fifth, octave and the bright partials of the strike
    x=tt(d);P=((.5,.55,.7),(1,.8,1.0),(1.19,.75,1.2),(1.5,.35,1.7),(2,1,1.5),(2.01,.5,1.6),(2.52,.4,2.4),(2.67,.35,2.6),(3.01,.45,3.0),(4.1,.35,4.2),(5.4,.22,6),(6.8,.14,9))
    return sum(g*np.sin(2*np.pi*f*r*x+i*1.7)*np.exp(-x*k) for i,(r,g,k) in enumerate(P))/3.2*np.minimum(1,x*350)+.25*noise(d,70,3)
bl=np.zeros(N+SR*6)
for t in(-.7,.6,1.9):i=int((t+OFF)*SR);c=chime();bl[i:i+len(c)]+=c
q=np.arange(len(bl))/SR-OFF;bl*=np.interp(q,[2.75,3.15,4.6],[1,.22,0]);fx+=bl[:len(fx)]*.62       # the ring dies away under dad's first words
for t in(-.66,-.52,-.41):add(fx,t,thump(170,.16,34)+0,.55);add(fx,t,noise(.16,60,2),.10)
for t in(2.02,2.1,2.21):add(fx,t,bell(100,.7)+.6*bell(107,.7),.16)
for k,t in enumerate((15.0,15.5,16.0,16.45)):add(fx,t,tick(1100 if k%2 else 850),.3)
add(fx,16.8,bell(88,1.4)+.6*bell(95,1.4),.3)
def knock(f=1,d=.13):x=tt(d);return (np.sin(2*np.pi*170*f*x)*np.exp(-x*34)+.55*np.sin(2*np.pi*365*f*x)*np.exp(-x*55)+.35*np.sin(2*np.pi*790*f*x)*np.exp(-x*95)+.18*np.sin(2*np.pi*1650*f*x)*np.exp(-x*190))*np.minimum(1,x*1500)
add(fx,19.22,knock(.8),.5);add(fx,19.34,knock(.7),.45)                                   # chair legs on the floor
k=0
for i in range(200):                                                                      # shoes on a wooden floor, one knock per footfall
    t=i*np.pi/18
    if 19.6<t<21.86:add(fx,t,knock(1.06 if k%2 else .92),.62*(1 if t<21 else 1-.5*(t-21)/.86));k+=1
def creak(d=.3):x=tt(d);return np.sin(2*np.pi*np.cumsum(230+160*x/d)/SR)*np.sin(np.pi*x/d)*(.5+.5*np.sign(np.sin(2*np.pi*32*x)))
slam=lambda:thump(62,.45,11)+np.pad(.5*knock(.55,.2),(0,int(.45*SR)-int(.2*SR)))
add(fx,20.8,creak(),.035);add(fx,21.87,slam(),.9)
add(fx,22.2,bell(101,.5),.12)                                                              # granny's fork
for k in range(10):add(fx,22.6+(.25+k*.5)*2.1/5.2,tick(1100 if k%2 else 850),.28)            # clock in the stunned silence
add(fx,24.75,creak(),.04);add(fx,29.13,slam(),.8)
lim=lambda x:np.tanh(x*1.05)/1.05
sf.write(W+'voice.wav',lim(vo*1.6),SR);sf.write(W+'mix.wav',lim(vo*1.6+fx[:N]*.9),SR)
for w in lips:print(w,[i/24 for i in range(0,720,1) if lips[w][i]>.1 and lips[w][i-1]<=.1][:30])
