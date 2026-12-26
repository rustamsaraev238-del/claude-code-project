# Splits voice.m4a into two speakers, adds music and effects. Writes audio.wav and mouth.json.
import json,subprocess,wave,numpy as np
SR=44100;rng=np.random.default_rng(2);D=17.6;N=int(D*SR)
# speaker, source start, source end, start in the video. A (Rik) is pitched down so the two voices differ.
CUTS=[('A',.10,1.74,2.90),('B',1.94,5.62,4.59),('A',5.72,7.88,8.40),('B',8.18,13.02,10.68)]
def load(af):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voice.m4a','-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
base='highpass=f=75'
rec={'B':load(base),'A':load(base+',rubberband=pitch=0.79:tempo=1:formant=shifted,bass=g=3:f=180')}
# rubberband may add latency: line A up with the original by its envelope
def env(x):return np.convolve(abs(x),np.ones(882)/882,'same')[::100]
ea,eb=env(rec['A']),env(rec['B']);n=min(len(ea),len(eb));lags=range(-60,61)
lag=max(lags,key=lambda l:np.dot(ea[60+l:n-60+l],eb[60:n-60]))*100;print('lag ms',lag/SR*1000)
rec['A']=np.roll(rec['A'],-lag)
tr={'A':np.zeros(N),'B':np.zeros(N)};fx=np.zeros(N);mu=np.zeros(N)
def add(b,t,a,g=1):
    i=int(t*SR);a=a[:max(0,N-i)];b[i:i+len(a)]+=a*g
for s,a,b,t in CUTS:
    x=rec[s][int(a*SR):int(b*SR)].copy();k=int(.02*SR);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k)
    x*=.13/np.sqrt((x**2).mean());add(tr[s],t,x)
m={}
for s in tr:
    e=np.sqrt(np.convolve(tr[s]**2,np.ones(1600)/1600,'same'))[::SR//30];m[s]=[round(float(v),3) for v in np.clip((e-.02)/.2,0,1)]
json.dump(m,open('mouth.json','w'))
tt=lambda d:np.arange(int(d*SR))/SR
def noise(d,k):return np.convolve(rng.normal(size=int(d*SR)),np.ones(k)/k,'same')*np.sqrt(k)
def step():x=tt(.09);return noise(.09,30)*np.exp(-x*55)+np.sin(2*np.pi*95*x)*np.exp(-x*45)
def slam():x=tt(.35);return np.sin(2*np.pi*(60*x+6*(1-np.exp(-x*30))))*np.exp(-x*13)+noise(.35,14)*np.exp(-x*32)*.7
def shutter():
    x=tt(.16);n=noise(.16,2);return n*(np.exp(-x*110)+(x>.07)*np.exp(-np.maximum(x-.07,0)*90)*.8)
def whoosh(d=.3):x=tt(d);return noise(d,16)*np.sin(np.pi*x/d)**2*.6
def beep():x=tt(.12);return np.sin(2*np.pi*1560*x)*np.sin(np.pi*x/.12)**.5*.5
def creak(d=.5):x=tt(d);f=230+90*np.sin(x*9);p=np.cumsum(f)/SR;return (2*(p%1)-1)*np.sin(np.pi*x/d)*.25*(1+np.sin(2*np.pi*31*x))/2
add(fx,.02,creak(),.5)
for t in np.arange(.2,1.5,.24):add(fx,t,step(),.45)
add(fx,1.95,slam(),1);add(fx,2.35,beep(),.35)
add(fx,4.92,whoosh(),.4);add(fx,5.80,slam(),.8)
for t in np.arange(6.95,8.3,.25):add(fx,t,step(),.22)
for t in(9.72,10.1,10.45):add(fx,t,step(),.5)
for t in np.arange(10.7,12.9,.3):add(fx,t,step(),.4)
add(fx,12.92,whoosh(),.35);add(fx,13.3,beep(),.2)
add(fx,15.55,whoosh(),.6);add(fx,16.6,shutter(),1)
b=60/104/2;riff=[45,0,48,0,50,51,50,48,45,0,43,0,40,0,43,44]
for i in range(int(D/b)):
    n=riff[i%16];t=i*b
    if n:
        x=tt(.32);f=440*2**((n-69)/12);add(mu,t,(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x))*np.exp(-x*9),.55)
    if i%4==2:
        x=tt(.14)
        for k in(57,60,64):add(mu,t,np.sin(2*np.pi*440*2**((k-69)/12)*x)*np.exp(-x*22),.16)
    if i%4==0:x=tt(.2);add(mu,t,np.sin(2*np.pi*(50*x+4*(1-np.exp(-x*40))))*np.exp(-x*18),.5)
    x=tt(.04);add(mu,t+(b*.12 if i%2 else 0),np.diff(rng.normal(size=len(x)+1))*np.exp(-x*110),.05)
vo=tr['A']+tr['B'];duck=1/(1+np.convolve(abs(vo),np.ones(6000)/6000,'same')*16)
mix=vo*1.5+fx*.3*(.4+.6*duck)+mu*.22*duck
k=int(.35*SR);mix[-k:]*=np.linspace(1,0,k);mix=np.tanh(mix*1.2);mix*=.89/abs(mix).max()
w=wave.open('audio.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
