# audio.py WORKDIR : needs voc.wav (vocals, 44.1 kHz) and voc_dn.wav (denoised, 16 kHz) from the source clip.
# Writes voice.wav (dialogue only), mix.wav (dialogue + effects + quiet music box), lips.json (mouth per frame).
import sys,json,numpy as np,soundfile as sf
W=sys.argv[1]+'/';SR=44100;D=30;N=D*SR;rng=np.random.default_rng(2)
v,_=sf.read(W+'voc.wav');v=v.mean(1);d,_=sf.read(W+'voc_dn.wav')
h=441;n=len(v)//h
e=np.array([(v[i*h:i*h+882]**2).mean()**.5 for i in range(n)])+1e-6;g=np.array([(d[i*160:i*160+320]**2).mean()**.5 if i*160<len(d)-9 else 0 for i in range(n)])
G=np.convolve(np.clip(1.25*g/e,0,1),np.ones(5)/5,'same')
# who, source start, source end, start in the new track, lowest gain
LINES=[('dad',0,4.62,3.0,.15),('bro',4.68,5.72,7.68,.75),('son',5.74,8.14,8.74,.15),('son',9.78,12.97,11.7,.1),('son',13.12,14.26,18.0,.1),('son',25.58,27.86,25.0,.2),('son',28.36,29.4,27.5,.2)]
vo=np.zeros(N);lips={k:[0]*(D*24) for k in('dad','bro','son')}
for who,a,b,t,lo in LINES:
    i,j=int(a*SR),int(b*SR);x=v[i:j].copy();k=np.interp(np.arange(i,j)/h,np.arange(n),np.clip(G,lo,1));x*=k
    f=int(.02*SR);x[:f]*=np.linspace(0,1,f);f=int(.07*SR);x[-f:]*=np.linspace(1,0,f);x*=.13/((x[abs(x)>.02]**2).mean()**.5)
    o=int(t*SR);vo[o:o+len(x)]+=x
    for q in range(int(t*24),min(720,int((t+b-a)*24)+1)):
        c=int(q/24*SR);s=vo[max(0,c-500):c+1300];lips[who][q]=round(float(min(1,max(0,(s**2).mean()**.5/.15-.08))),3)
json.dump(lips,open(W+'lips.json','w'))
fx=np.zeros(N+SR*3);mu=np.zeros(N+SR*3);tt=lambda s:np.arange(int(s*SR))/SR
def add(b,t,a,g):i=int(t*SR);b[i:i+len(a)]+=a*g
hz=lambda m:440*2**((m-69)/12)
bell=lambda m,d=1.1:(lambda x,f:(np.sin(2*np.pi*f*x)*np.exp(-x*4)+.35*np.sin(2*np.pi*f*3.01*x)*np.exp(-x*9)+.12*np.sin(2*np.pi*f*6.2*x)*np.exp(-x*20))*np.minimum(1,x*400))(tt(d),hz(m))
thump=lambda f=70,d=.3,k=14:(lambda x:np.sin(2*np.pi*(f*x+f*.15*(1-np.exp(-x*30))))*np.exp(-x*k))(tt(d))
def noise(d,k,sm):x=tt(d);return np.convolve(rng.normal(size=len(x)),np.ones(sm)/sm**.5,'same')*np.exp(-x*k)
# Jingle Bells (public domain) as a quiet music box; stops dead when he says he is off
b=.27;mel=[(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),(77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(76,1),(74,1),(74,1),(76,1),(74,2),(79,2)]
t=.15;i=0
while t<17.6:
    m,l=mel[i%len(mel)];add(mu,t,bell(m),1);add(mu,t,bell(m-12 if l<2 else m-19),.35);t+=l*b;i+=1
mu[int(17.7*SR):]=0;f=int(.08*SR);q=int(17.7*SR);mu[q-f:q]*=np.linspace(1,0,f)
duck=np.convolve((abs(vo)>.01).astype(float),np.ones(9000)/9000,'same');mu[:N]*=1-.6*np.clip(duck*3,0,1)
for t in(2.02,2.1,2.21):add(fx,t,bell(100,.7)+.6*bell(107,.7),.16)          # glasses
for t in(.5,1.3,2.4):add(fx,t,noise(.7,6,40),.05);add(fx,t,thump(48,.5,8),.22)   # fireworks outside
for k,t in enumerate((15.3,15.8,16.3)):add(fx,t,noise(.04,120,2)+.5*thump(900 if k%2 else 1100,.04,90),.10)
add(fx,16.8,bell(88,1.4)+.6*bell(95,1.4),.3)                                  # 00:01
x=tt(.45);add(fx,19.25,np.sign(np.sin(2*np.pi*95*x+6*np.sin(2*np.pi*23*x)))*np.sin(np.pi*x/.45)*.5+noise(.45,1,12)*.5,.07)   # chair
for t in np.arange(19.75,21.3,.17):add(fx,t,thump(95,.12,30),.4)
add(fx,21.2,noise(.35,5,30),.07);add(fx,21.85,thump(60,.5,9),.9);add(fx,21.85,noise(.2,22,10),.18)                          # door
add(fx,22.15,thump(300,.4,20)+.4*bell(103,.4),.12);add(fx,22.45,bell(101,.5),.12)                                          # fork
for t in(24.75,28.75):
    x=tt(.35);add(fx,t,np.sin(2*np.pi*np.cumsum(240+200*x)/SR)*np.sin(np.pi*x/.35)*(.5+.5*np.sign(np.sin(2*np.pi*34*x))),.05)
add(fx,29.15,thump(60,.5,9),.8);add(fx,29.15,noise(.2,22,10),.14)
lim=lambda x:np.tanh(x*1.05)/1.05
sf.write(W+'voice.wav',lim(vo*1.6),SR);sf.write(W+'mix.wav',lim(vo*1.6+fx[:N]*.9+mu[:N]*.075),SR)
for w in lips:print(w,[i/24 for i in range(0,720,1) if lips[w][i]>.1 and lips[w][i-1]<=.1][:30])
