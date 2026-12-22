# Cuts the recorded voice-over (voice.m4a) by script.json, adds music and effects, writes audio.wav and timing.js.
import json,subprocess,wave,numpy as np
SR=44100;rng=np.random.default_rng(1)
REC=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voice.m4a','-af','highpass=f=75,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
def take(a,b):
    x=REC[int(a*SR):int(b*SR)].copy();k=int(.025*SR);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);return x
sc=json.load(open('script.json'));t=0;out=[];v=[]
for s in sc:
    o=dict(id=s['id'],t=round(t,3),lines=[]);c=t+(.2 if s['id'] in('intro','outro') else .12)
    for l in s['lines']:
        a=take(*l['cut']);d=len(a)/SR;v.append((c,a));o['lines'].append(dict(t=round(c,3),d=round(d,3),sub=l['sub']));c+=d+.09
    t=c+(1.5 if s['id']=='outro' else .2);o['d']=t-o['t'];out.append(o)
D=t;N=int(D*SR)+SR;vo=np.zeros(N);fx=np.zeros(N);mu=np.zeros(N)
def add(b,t,a,g=1):
    i=int(t*SR);a=a[:max(0,len(b)-i)];b[i:i+len(a)]+=a*g
for c,a in v:add(vo,c,a)
tt=lambda d:np.arange(int(d*SR))/SR
def whoosh(d=.35):
    x=tt(d);n=np.convolve(rng.normal(size=len(x)),np.ones(12)/12,'same');return n*np.sin(np.pi*x/d)**2*2
def thump():x=tt(.3);return np.sin(2*np.pi*(55*x+9*(1-np.exp(-x*30))))*np.exp(-x*12)
def popp():x=tt(.12);return np.sin(2*np.pi*(500*x+2500*x*x))*np.exp(-x*30)
def ding():x=tt(.7);return sum(np.sin(2*np.pi*f*x)*np.exp(-x*7) for f in(1318,1976))*.5
def growl(d,f0,f1):x=tt(d);f=np.linspace(f0,f1,len(x));p=np.cumsum(f)/SR;return (2*(p%1)-1)*np.sin(np.pi*x/d)**.5*.5+rng.normal(size=len(x))*.12*np.sin(np.pi*x/d)
for s in out:
    add(fx,max(0,s['t']-.1),whoosh(),.5);add(fx,s['t']+.12,thump(),.7)
    L=s['lines']
    if s['id'][0]=='s':
        add(fx,L[0]['t']+(L[0]['d']*.55 if s['id']!='s3' else 0)-.1,whoosh(.25),.3);add(fx,L[1]['t'],ding(),.35);add(fx,L[0]['t']+.35,popp(),.4)
    if s['id']=='s1':add(fx,L[0]['t']+.1,growl(1.1,70,190),.22)
    if s['id']=='s2':add(fx,L[0]['t']+.1,growl(1.4,150,175),.2)
    if s['id']=='s5':[add(fx,L[0]['t']+.9+k*.17,thump(),.6) for k in range(4)]
    if s['id']=='outro':add(fx,s['t']+.1,ding(),.4);add(fx,L[0]['t']+.5,popp(),.5)
bt=60/132/2;riff=[40,40,52,40,43,40,47,45]
for i in range(int(D/bt)+1):
    x=tt(bt*.9);f=440*2**((riff[i%8]+(5 if (i//16)%4==2 else 0)-69)/12)
    add(mu,i*bt,np.tanh(3*np.sin(2*np.pi*f*x))*np.exp(-x*9),.3)
    if i%4==0:add(mu,i*bt,thump(),.8)
    if i%4==2:x=tt(.14);add(mu,i*bt,rng.normal(size=len(x))*np.exp(-x*28),.22)
    x=tt(.04);add(mu,i*bt,np.diff(rng.normal(size=len(x)+1))*np.exp(-x*110),.08)
env=np.convolve(abs(vo),np.ones(4410)/4410,'same');mu*=.42/(1+env*14)
m=vo/abs(vo).max()*.9+fx*.5*(1/(1+env*4))+mu*.5
m=m[:int(D*SR)];k=int(.6*SR);m[-k:]*=np.linspace(1,0,k);m=np.tanh(m*1.1);m*=.89/abs(m).max()
for n,b in(('audio.wav',m),):
    w=wave.open(n,'wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((np.clip(b,-1,1)*32767).astype('<i2').tobytes());w.close()
open('timing.js','w').write('window.TIMING='+json.dumps(dict(dur=D,scenes=out),ensure_ascii=False));print('DUR',D)
