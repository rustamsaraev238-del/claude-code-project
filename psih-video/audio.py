# Voices script.json with Piper, adds music and effects, writes audio.wav and timing.json.
# Usage: python audio.py <folder with dmitri.onnx and denis.onnx>
import json,sys,wave,subprocess,io,numpy as np
from piper import PiperVoice,SynthesisConfig
SR=44100; rng=np.random.default_rng(2); D=sys.argv[1]
V={'P':PiperVoice.load(D+'/dmitri.onnx'),'M':PiperVoice.load(D+'/denis.onnx')}
FX={'P':'asetrate=22050*1.13,aresample=44100,highpass=f=110,acompressor=threshold=-20dB:ratio=3:makeup=2','M':'asetrate=22050*0.93,aresample=44100,bass=g=3:f=130,acompressor=threshold=-20dB:ratio=3:makeup=2'}
SP={'P':.98,'M':.90}
def say(w,t):
    b=io.BytesIO()
    with wave.open(b,'wb') as f: V[w].synthesize_wav(t,f,syn_config=SynthesisConfig(length_scale=SP[w],noise_scale=.6,noise_w_scale=.7))
    r=subprocess.run(['ffmpeg','-v','error','-i','-','-af',FX[w],'-ac','1','-ar',str(SR),'-f','f32le','-'],input=b.getvalue(),capture_output=True,check=True).stdout
    a=np.frombuffer(r,'<f4').astype(float); i=np.where(abs(a)>.02*abs(a).max())[0]; a=a[max(0,i[0]-600):i[-1]+1800]; return a/abs(a).max()*.9
sc=json.load(open('script.json')); t=0; out=[]; clips=[]
for s in sc:
    a=say(s['who'],s['say']); d=len(a)/SR; v0=t+s['pre']; words=[]; W=s['sub'].split(); L=[len(w)+1.5 for w in W]; c=v0
    for w,l in zip(W,L): e=c+d*l/sum(L); words.append([round(c,3),round(e,3),w]); c=e
    clips.append((v0,a)); T=s['pre']+d+s['post']; T=round(T*12)/12
    out.append(dict(id=s['id'],who=s['who'],say=s['say'],t=round(t,4),d=round(T,4),v0=round(v0,3),vd=round(d,3),words=words)); t+=T
N=int(t*SR); vo=np.zeros(N+SR); fx=vo.copy(); mu=vo.copy(); tt=lambda d:np.arange(int(d*SR))/SR
def add(b,at,a,g=1): i=max(0,int(at*SR)); a=a[:max(0,len(b)-i)]; b[i:i+len(a)]+=a*g
for c,a in clips: add(vo,c,a)
Q={s['id']:s for s in out}; g0=Q['boss']['t']; e0=Q['end']['t']
def thump(f=50): x=tt(.45); return np.sin(2*np.pi*(f*x+7*(1-np.exp(-x*28))))*np.exp(-x*8)
def whoosh(d=.35): x=tt(d); return np.convolve(rng.normal(size=len(x)),np.ones(14)/14,'same')*np.sin(np.pi*x/d)**2*2
def bell(f,d=1.4): x=tt(d); return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(3+k))/k for k in(1,2,3))*.5
# alarm + racing pulse until the button; silence; then a relaxed groove
x=tt(Q['button']['v0']+Q['button']['vd']); f=np.where((x%.9)<.45,620,470); add(fx,0,np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*np.minimum(1,x*4),.085)
b=0
while b<Q['button']['v0']+Q['button']['vd']-.1:
    add(mu,b,thump(46),.8); add(mu,b+.14,thump(40),.45); y=tt(.2); add(mu,b+.21,np.sin(2*np.pi*(110 if int(b/.84)%2 else 104)*y)*np.exp(-y*9),.25); b+=.42
P=Q['button']['v0']+Q['button']['vd']; add(fx,P,thump(60),1.6); y=tt(.05); add(fx,P,rng.normal(size=len(y))*np.exp(-y*90),.5); y=tt(.7); add(fx,P+.05,np.sin(2*np.pi*(420*y-270*y*y))*np.exp(-y*4),.3)
bt=60/104/2; root=[45,45,50,43]; i=0
while g0+.1+i*bt<t:
    at=g0+.1+i*bt; r=root[(i//8)%4]; h=440*2**((r-12-69)/12); y=tt(bt*1.3)
    if i%8 in(0,3,5,6): add(mu,at,np.tanh(1.6*np.sin(2*np.pi*h*y))*np.exp(-y*6),.42)
    if i%4==0: add(mu,at,thump(48),.6)
    if i%4==2:
        y=tt(.12); add(mu,at,rng.normal(size=len(y))*np.exp(-y*35),.13)
        for n in(12,15,19): y=tt(.5); add(mu,at,np.sin(2*np.pi*440*2**((r+n-69)/12)*y)*np.exp(-y*7),.07)
    y=tt(.03); add(mu,at,np.diff(rng.normal(size=len(y)+1))*np.exp(-y*140),.06); i+=1
for s in out[1:]: add(fx,s['t']-.14,whoosh(),.28)
for k in('engine','gearbox'): add(fx,Q[k]['t']+.05,thump(42),.9)
add(fx,g0+.02,bell(523),.3); add(fx,e0+.15,bell(659),.35); add(fx,e0+.3,bell(988),.25); add(fx,Q['smirk']['v0']+Q['smirk']['vd']+.05,thump(55),.7)
env=np.convolve(abs(vo),np.ones(3528)/3528,'same')
m=(vo+fx*.6/(1+env*4)+mu*.55/(1+env*6))[:N]; k=int(.5*SR); m[-k:]*=np.linspace(1,0,k); m=np.tanh(m*1.1); m*=.89/abs(m).max()
with wave.open('audio.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((m*32767).astype('<i2').tobytes())
n=int(round(t*12)); e=[float(env[min(N-1,int((i+.5)/12*SR))]) for i in range(n)]; M=max(e)
json.dump(dict(dur=t,frames=n,mouth=[round(min(1,v/M*1.3),3) for v in e],scenes=out),open('timing.json','w'),ensure_ascii=False,indent=1)
for s in out: print(s['id'],s['t'],s['d'],s['vd'])
print('DUR',t)
