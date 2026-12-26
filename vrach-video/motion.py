"""Raw tracking (face/hand/pose json) -> smoothed motion.npz used by scene.py"""
import json,sys,numpy as np
from scipy.signal import savgol_filter as sg, medfilt
D=sys.argv[1]; J=lambda k:json.load(open(f'{D}/{k}.json'))
F,H,P=J('face'),J('hand'),J('pose'); N=len(F); t=np.arange(N)
def sm(a,w=9,m=5):
    a=np.asarray(a,float); s=a.shape; b=a.reshape(N,-1).copy()
    for i in range(b.shape[1]): b[:,i]=sg(medfilt(np.pad(b[:,i],m,'edge'),m)[m:-m],w,2)
    return b.reshape(s)
def key(ks):  # {frame: tuple} -> per-frame, eased by pchip
    from scipy.interpolate import PchipInterpolator as I
    k=sorted(ks); v=np.array([ks[i] for i in k],float); return I(k,v,axis=0)(np.clip(t,k[0],k[-1]))
L=np.array([f['l'] for f in F]); m=np.array([f['m'] for f in F])
eyes=sm(L[:,[33,133,362,263],:2].mean(1)); tz=sm(-m[:,2,3],15)
C=np.array([[1,0,0],[0,0,-1],[0,1,0]]); Rm=np.array([C@(x[:3,:3]/np.cbrt(np.linalg.det(x[:3,:3])))@C.T for x in m]); Rm=sm(Rm,11,7)
for i in range(N):
    u,_,v=np.linalg.svd(Rm[i]); Rm[i]=u@v
asp=1244/700
def ear(a,b,c,d): 
    q=lambda i,j:np.hypot(L[:,i,0]-L[:,j,0],(L[:,i,1]-L[:,j,1])*asp); return q(a,b)/q(c,d)
op=np.stack([ear(159,145,33,133),ear(386,374,263,362)],1)
from scipy.ndimage import median_filter as mf, gaussian_filter1d as gf
slow=gf(mf(op,(41,1)),6,axis=0); drop=np.clip((slow-op)/np.maximum(slow,.12),0,1); drop=np.where(slow>.13,drop,0)
lid=np.interp(slow,[.05,.12,.22,.45],[.66,.58,.44,.26]); lid=lid+(1-lid)*np.interp(drop,[.35,.75],[0,1]); lid[:]=lid.mean(1,keepdims=True)
B=lambda n:np.array([f['b'][n] for f in F])
# iris position between the eye corners (screen right = +)
ir=lambda k,a,b:(L[:,k,0]-(L[:,a,0]+L[:,b,0])/2)/(L[:,b,0]-L[:,a,0])
gx=(ir(468,33,133)+ir(473,362,263))/2; gx=np.clip(gx*5,-1,1)
gy=(B('eyeLookUpLeft')+B('eyeLookUpRight')-B('eyeLookDownLeft')-B('eyeLookDownRight'))/2
face=sm(np.stack([B('mouthFrownLeft')+B('mouthFrownRight')+B('mouthShrugLower')*.6,B('mouthSmileLeft')+B('mouthSmileRight'),B('mouthLeft')-B('mouthRight'),B('jawOpen'),B('browDownLeft')+B('browDownRight'),B('browInnerUp')],1),9)
pose=np.array([[p[k][:2] for k in(11,12,13,14,15,16)] for p in P]); pose=sm(pose,31,15)
# hands: split by side of frame, not by the label
lh=np.full((N,21,3),np.nan); rh=lh.copy()
for i,x in enumerate(H):
    for q in x:
        l=np.array(q['l']); (rh if (l[0,0]<.45 and (i<407 and l[0,0]<.35 or i>=424)) else lh)[i]=l
lh[404:]=np.nan
px=lambda *a:[(v/(700 if i%2==0 else 1244)) for i,v in enumerate(a)]
cap=key({f:px(*v) for f,v in {0:(207,946),12:(210,957),24:(198,955),36:(192,948),45:(158,943),54:(149,939),60:(144,950),80:(131,941),100:(128,953),120:(137,950),130:(144,948),138:(142,951),146:(193,967),152:(205,965),158:(228,967),162:(228,960),166:(214,960),170:(175,978),174:(82,1000),178:(79,1062),182:(101,1118),186:(88,1141),190:(93,1225),204:(87,1232),334:(87,1232),341:(20,1310),350:(-60,1340),360:(-60,1310),362:(0,1220),366:(5,1156),370:(3,1163),374:(-9,1165),380:(-26,1193),383:(-100,1290),388:(-150,1330)}.items()})
body=key({f:px(*v) for f,v in {0:(218,946),12:(224,951),24:(238,948),36:(228,943),45:(210,941),54:(210,939),60:(214,941),80:(214,939),100:(214,944),120:(222,946),130:(228,943),138:(228,943),146:(210,962),152:(214,964),158:(235,967),162:(235,960),166:(218,960)}.items()})
tip=key({f:px(*v) for f,v in {166:(420,964),170:(350,992),174:(275,1025),178:(266,1141),182:(292,1212),186:(310,1205),190:(318,1209),204:(327,1221),334:(327,1221),341:(260,1310),350:(180,1340),360:(200,1300),362:(254,1232),366:(255,1165),370:(248,1177),374:(235,1188),380:(215,1218),383:(130,1290),388:(80,1330)}.items()})
def fill(a,b,ref=None,off=None):  # fill gap (a,b) exclusive for right hand
    for i in range(a+1,b):
        w=(i-a)/(b-a); w=w*w*(3-2*w); A,Bb=rh[a].copy(),rh[b].copy()
        if ref is not None: A[:,:2]+=ref[i]-ref[a]; Bb[:,:2]+=ref[i]-ref[b]
        rh[i]=A*(1-w)+Bb*w
good=np.where(~np.isnan(rh[:,0,0]))[0]
a=max(g for g in good if g<=44); b=min(g for g in good if g>=147); rh[a+1:b]=np.nan; fill(a,b,cap)
a=max(g for g in good if g<=167); b=min(g for g in good if g>=211); rh[a+1:b]=np.nan
rh[186]=rh[a]; rh[186][:,:2]+=cap[186]-cap[a]+[-.06,0]
for i in range(a+1,186): w=(i-a)/(186-a); rh[i]=rh[a]; rh[i][:,:2]+=cap[i]-cap[a]+[-.06*w,0]
rh[193]=rh[186]; rh[193][:,:2]+=[-.02,-.05]
fill(186,193); fill(193,b)
a=max(g for g in good if g<=243); b=min(g for g in good if g>=425); w0=rh[a][0,:2].copy(); rh[a+1:b]=np.nan
wk=key({a:tuple(w0),256:(-.35,.8),310:(-.35,.86),321:(-.2,.90),331:(-.38,.86),356:(-.42,.88),390:(-.42,.88),402:(-.42,.80),414:(-.32,.68),418:(-.16,.57),b:tuple(rh[b][0,:2])})
for i in range(a+1,b):
    w=np.clip((i-398)/14,0,1); w=w*w*(3-2*w); q=(rh[a]-[*w0,0])*(1-w)+(rh[b]-[*rh[b][0,:2],0])*w; q[:,:2]+=wk[i]; rh[i]=q
for i in range(1,N):
    if np.isnan(rh[i,0,0]): rh[i]=rh[i-1]
    if np.isnan(lh[i,0,0]): lh[i]=lh[i-1]
base=lh[403].copy(); lk=key({403:tuple(base[0,:2]),408:(.20,.862),412:(.08,.875),420:(.05,.885),430:(.055,.885),560:(.055,.885)})
for i in range(403,N): lh[i]=base; lh[i][:,:2]+=lk[i]-base[0,:2]
np.savez('motion.npz',eyes=eyes,tz=tz/np.median(tz),R=Rm,lid=np.clip(sg(lid,5,2,axis=0),.2,1),gx=sm(gx,7),gy=sm(gy,7),face=face,pose=pose,lh=sm(lh,7,3),rh=sm(rh,7,3),cap=cap,body=body,tip=tip)
print('gx',gx[::40].round(2));print('blinks',[i for i in range(N) if lid[i,0]>.9]);print('eye openness',[round(float(x),2) for x in op.mean(1)[::20]]); print('tz',(tz/np.median(tz))[::60].round(2))
