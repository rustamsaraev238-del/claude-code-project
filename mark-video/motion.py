# motion.py WORKDIR : raw.json + a16.wav -> motion.json (smoothed curves, 30 fps, jump cuts kept)
import sys,json,cv2,numpy as np,wave
W=sys.argv[1]+'/';R=json.load(open(W+'raw.json'));N=len(R);CUTS=[0,343,1066,N];Y0,H=348,326
nan=np.nan
# --- the exact cut frames: biggest jump of the mic position around the two known spots
mx=np.array([r['mic'][0] for r in R],float);my=np.array([r['mic'][1] for r in R],float)
for i,c in((1,343),(2,1066)):a=np.abs(np.diff(mx[c-12:c+12]))+np.abs(np.diff(my[c-12:c+12]));CUTS[i]=c-12+int(a.argmax())+1
print('cuts',CUTS,[c/30 for c in CUTS])
def smooth(x,s,med=5):
    x=np.array(x,float);o=x.copy()
    for a,b in zip(CUTS,CUTS[1:]):
        y=x[a:b];i=np.arange(b-a);ok=~np.isnan(y);y=np.interp(i,i[ok],y[ok])
        if med>1:p=np.pad(y,med//2,'edge');y=np.median(np.lib.stride_tricks.sliding_window_view(p,med),1)
        k=int(4*s)+1;g=np.exp(-.5*(np.arange(-k,k+1)/s)**2);g/=g.sum();o[a:b]=np.convolve(np.pad(y,k,'edge'),g,'valid')
    return o
def eul(r):
    if 'M' not in r:return [nan]*3
    M=np.array(r['M'])[:3,:3];M=M/np.linalg.norm(M[:,0]);return [np.arctan2(M[0,2],M[2,2]),np.arcsin(np.clip(-M[1,2],-1,1)),np.arctan2(M[1,0],M[1,1])]
e=np.array([eul(r) for r in R]);F=np.array([r['face'] if 'face' in r else np.full((9,2),nan) for r in R],float)
bs=lambda n:np.array([r['bs'][n] if 'bs' in r else nan for r in R]);P=np.array([r['pose'] for r in R],float)
# --- background: bring the reference frames to one coordinate system
c=cv2.VideoCapture(W+'src.mp4');sift=cv2.SIFT_create(2500,contrastThreshold=.012);bf=cv2.BFMatcher();ref={}
for n in(20,400,700,1000):
    c.set(cv2.CAP_PROP_POS_FRAMES,n);g=cv2.cvtColor(c.read()[1][Y0:Y0+H],cv2.COLOR_BGR2GRAY);m=np.full(g.shape,255,'u1');m[:4]=0;m[90:215,:110]=0;a,b=P[n][12][0]-40,P[n][11][0]+40;m[15:,int(max(0,a)):int(b)]=0;m[230:,:]=0;ref[n]=sift.detectAndCompute(g,m)
def reg(a,b):
    ka,da=ref[a];kb,db=ref[b];mm=[x for x,y in bf.knnMatch(da,db,k=2) if x.distance<.8*y.distance];T,i=cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in mm]),np.float32([kb[x.trainIdx].pt for x in mm]),ransacReprojThreshold=2.5);return np.vstack([T,[0,0,1]]),int(i.sum())
to={400:np.eye(3)}
for n,via in((20,400),(700,400),(1000,700)):T,i=reg(via,n);to[n]=T@to[via];print('ref',n,'inliers',i,np.round(T[:2,2],1))
q=np.array([330,110,1.]);bg=[]
for r in R:n,_,T=r['bg'];p=np.vstack([T,[0,0,1]])@to[n]@q;bg.append([p[0]-q[0],p[1]-q[1]])
bg=np.array(bg)
w=wave.open(W+'a16.wav');a=np.frombuffer(w.readframes(1<<30),'<i2')/32768;env=np.array([(a[max(0,int(i/30*16000)-250):int(i/30*16000)+650]**2).mean()**.5 for i in range(N)]);env=np.clip(env/np.percentile(env,92),0,1)
t=np.arange(N)/30;env[((t>11.35)&(t<13.0))|((t>15.55)&(t<16.75))]=0      # the reporter is speaking
fw=np.linalg.norm(F[:,3]-F[:,4],axis=1);fh=np.linalg.norm(F[:,1]-F[:,2],axis=1);lip=np.linalg.norm(F[:,5]-F[:,6],axis=1)/fh;lw=np.linalg.norm(F[:,7]-F[:,8],axis=1)/fh
mid=(F[:,1]+F[:,2]+F[:,3]+F[:,4])/4;yaw=smooth(e[:,0],1.6)
out=dict(yaw=yaw,pitch=smooth(e[:,1],1.6),roll=smooth(e[:,2],1.8),hx=smooth(mid[:,0],1.5),hy=smooth(mid[:,1],1.5),lip=smooth(lip,.7,3),lw=smooth(lw,1.2),smile=smooth((bs('mouthSmileLeft')+bs('mouthSmileRight'))/2,2),blink=smooth((bs('eyeBlinkLeft')+bs('eyeBlinkRight'))/2,.6,1),
 gx=smooth(bs('eyeLookOutLeft')-bs('eyeLookInLeft'),1.5),gy=smooth(bs('eyeLookUpLeft')-bs('eyeLookDownLeft'),1.5),brow=smooth(bs('browOuterUpLeft')+bs('browInnerUp')-.5*bs('browDownLeft'),2),
 rs=[smooth(P[:,12,i],2.5) for i in(0,1)],ls=[smooth(P[:,11,i],2.5) for i in(0,1)],rw=[smooth(P[:,16,i],1.8,7) for i in(0,1)],lw2=[smooth(P[:,15,i],4,15) for i in(0,1)],rv=smooth(P[:,16,3],3),lv=smooth(P[:,15,3],3),
 mx=smooth(mx,2),my=smooth(my,2),bx=smooth(bg[:,0],2.5,9),by=smooth(bg[:,1],2.5,9),env=np.convolve(env,[.25,.5,.25],'same'))
out={k:np.round(np.array(v),4).tolist() for k,v in out.items()};out['cuts']=CUTS;json.dump(out,open(W+'motion.json','w'))
for k in('lip','lw','brow','bx','by','rv','gx'):print(k,np.round(np.percentile(out[k],[2,25,50,75,98]),3))
