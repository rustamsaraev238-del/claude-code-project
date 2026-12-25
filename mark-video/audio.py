# audio.py WORKDIR : source soundtrack without the app's closing jingle; quiet room tone from the same recording runs to the end -> mix.wav
import sys,subprocess,wave,numpy as np
W=sys.argv[1]+'/';SR=44100;CUT=40.2
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',W+'src.mp4','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
c=int(CUT*SR);pool=[a[int(x*SR):int(y*SR)] for x,y in((34.97,35.52),(10.67,11.32))];g=int(.36*SR);h=g//2;win=np.sin(np.pi*(np.arange(g)+.5)/g)[:,None];r=np.random.default_rng(4);bed=np.zeros((len(a)+g,2))
for i in range(c-3*h,len(a),h):p=pool[r.integers(2)];k=r.integers(0,len(p)-g);bed[i:i+g]+=p[k:k+g]*win
bed=bed[:len(a)];t=np.arange(len(a))/SR;v=np.interp(t,[CUT-.09,CUT],[1,0])[:,None];o=a*v+bed*(1-v)*np.interp(t,[43.4,t[-1]],[1,0])[:,None]
w=wave.open(W+'mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
n=2205;d=[round(20*np.log10((o[i:i+n]**2).mean()**.5+1e-6)) for i in range(int(39.7*SR),len(o)-n,n)];print('level from 39.7 s',d)
