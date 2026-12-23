# Music (public-domain "Jingle Bells"), effects and, if present, the voice-over (voice.m4a/mp3/wav) -> audio.wav
import json,subprocess,wave,glob,numpy as np
M=json.loads(subprocess.check_output(['node','-p','JSON.stringify(require("./timing.js"))']))
SR=44100;D=M['dur'];N=int(D*SR);rng=np.random.default_rng(1)
mu=np.zeros(N);fx=np.zeros(N);vo=np.zeros(N)
tt=lambda d:np.arange(int(d*SR))/SR
def add(b,t,a,g=1):
    i=max(0,int(t*SR));a=a[:max(0,N-i)];b[i:i+len(a)]+=a*g
hz=lambda m:440*2**((m-69)/12)
def bell(m,d=1.1):x=tt(d);f=hz(m);return sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*r) for k,a,r in((1,1,4),(2,.45,6),(3.01,.25,9),(5.4,.12,16)))*np.minimum(1,x*400)
def pluck(m,d=.35):x=tt(d);f=hz(m);return sum(np.sin(2*np.pi*f*k*x)/k**1.6 for k in(1,2,3,4))*np.exp(-x*9)
def jingle():x=tt(.13);return sum(np.sin(2*np.pi*f*x+p) for f,p in((5200,0),(6730,1),(7910,2),(9400,3)))*np.exp(-x*32)*.25+rng.normal(size=len(x))*np.exp(-x*55)*.12
def noise(d,k):x=tt(d);return np.convolve(rng.normal(size=len(x)),np.ones(k)/k,'same')*k**.5*np.sin(np.pi*x/d)**2
def boom():x=tt(.7);return np.sin(2*np.pi*(48*x+7*(1-np.exp(-x*25))))*np.exp(-x*7)+np.convolve(rng.normal(size=len(x)),np.ones(9)/9,'same')*np.exp(-x*9)
def popp():x=tt(.13);return np.sin(2*np.pi*(420*x+2400*x*x))*np.exp(-x*26)
def gliss(ns,t,s=.045,g=.25):
    for i,n in enumerate(ns):add(fx,t+i*s,bell(n,.8),g)
# chorus: (note, beats); G major; 32 beats. Starts when the box opens, last chord rings out.
t0=M['open'];B=(M['end']-t0)/28
mel=[(71,1),(71,1),(71,2),(71,1),(71,1),(71,2),(71,1),(74,1),(67,1.5),(69,.5),(71,4),(72,1),(72,1),(72,1.5),(72,.5),(72,1),(71,1),(71,1),(71,.5),(71,.5),(74,1),(74,1),(72,1),(69,1),(67,4)]
ch=[(43,'M')]*4+[(48,'M'),(43,'M'),(50,'M'),(43,'M')]
t=t0
for n,b in mel:add(mu,t,bell(n+12,1.6),.42);add(mu,t,bell(n,1.4),.22);t+=b*B
for i in range(32):
    r=ch[i//4][0];add(mu,t0+i*B,pluck(r if i%2==0 else r-5+12*(i%4==3)*0,.4),.5)
    if i<29:
        for k in(12,16,19):add(mu,t0+(i+.5)*B,pluck(r+k,.22),.16)
        for h in(0,.5):add(mu,t0+(i+h)*B,jingle(),.5 if h==0 else .3)
for k in(43,55,59,62,67):add(mu,t0+28*B,pluck(k,2)*1,.25)
add(fx,.03,jingle(),.8);add(fx,.05,pluck(47,.12),.5)   # rattling box
o=M['open'];add(fx,o,boom(),.7);add(fx,o-.05,noise(.4,10),.3)
for i in range(4):add(fx,o+.08+i*.07,popp(),.4)
for c in('tree','w1','dream','end'):add(fx,M[c]-.35,noise(.7,24),.45)
for c in('w2','w3'):add(fx,M[c]-.25,noise(.45,12),.25)
gliss([67,71,74,79,83,86,91],M['tree']+.6,.11,.16);gliss([91,95,98,103],M['tree']+1.35,.05,.25);gliss([74,79,83,86,91,95,98],M['dream']+.1,.07,.2);gliss([67,74,79,83],M['home']-.1,.06,.25)
for c in('w1','w2','w3'):gliss([79,86,91],M[c]+.12,.06,.22)
for i,d in enumerate((.1,.35,.65,.9,1.1,1.35,1.6,1.8)):add(fx,M['end']+d,boom(),.42);add(fx,M['end']+d+.12,rng.normal(size=int(.6*SR))*(rng.random(int(.6*SR))>.994)*np.exp(-tt(.6)*5),.5)
f=[p for e in('m4a','mp3','wav') for p in glob.glob('voice.'+e)]
if f:
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f[0],'-af',f"atempo={M['rate']},highpass=f=75,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2",'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
    if M['voice']+len(v)/SR>D:print('voice file runs to',round(M['voice']+len(v)/SR,2),'s')
    add(vo,M['voice'],v/abs(v).max()*.9);env=np.convolve(abs(vo),np.ones(8820)/8820,'same');duck=1/(1+env*10);mu*=duck;fx*=duck
m=vo+mu*.55+fx*.5;k=int(.5*SR);m[-k:]*=np.linspace(1,0,k);m=np.tanh(m);m*=.89/abs(m).max()
w=wave.open('audio.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes());w.close();print('voice:',f or 'none')
