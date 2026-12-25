import sys,os,time,wave
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import shots as S
FPS=24; DUR=29.5; N=int(DUR*FPS)
_w=wave.open(os.environ.get('WAV','a.wav'));_a=np.frombuffer(_w.readframes(_w.getnframes()),np.int16).astype(float)/32768;_sr=_w.getframerate()
def _env(t):
    i=int(t*_sr);x=_a[max(i-int(.03*_sr),0):i+int(.03*_sr)];return float(np.sqrt(np.mean(x**2))) if len(x) else 0
_ref=np.percentile([_env(t) for t in np.arange(0,DUR,.02)],88)
SP=dict(A=[(0,3.45),(3.68,4.75),(9.6,9.95)],B=[(4.7,5.5),(24.0,25.55)],C=[(25.7,29.0)],D=[(5.66,7.8),(9.93,10.75),(11.84,12.8),(13.05,14.35),(19.78,20.2)],E=[(10.74,11.62)],F=[])
def spk(k,t): return any(a<=t<=b for a,b in SP[k])
def K(t,*ks):
    ks=[(a,np.atleast_1d(np.array(b,float))) for a,b in ks]
    if t<=ks[0][0]: r=ks[0][1]
    elif t>=ks[-1][0]: r=ks[-1][1]
    else:
        for (a,x),(b,y) in zip(ks,ks[1:]):
            if a<=t<=b: q=(t-a)/max(b-a,1e-6); q=q*q*(3-2*q); r=x+(y-x)*q; break
    return float(r[0]) if len(r)==1 else r
def H(t,*ks):
    """hand keys (time,(9 floats),kind)"""
    k=[x for x in ks]; kind=k[0][2]
    for a,b in zip(k,k[1:]):
        if t>=(a[0]+b[0])/2: kind=b[2]
    return (K(t,*[(x[0],x[1]) for x in k]),kind)
def kn(k,s): w=CH[k]['w'];b=.25*CH[k]['belly'];return (s*.185*w,-.33-b,.18,-s*.15,-1,-.12,0,0,-1)
def hang(k,s): w=CH[k]['w'];return (s*.41*w,-.12,.0,s*.05,-.25,-1,-s,0,-.1)
CRL=(.27,-.33,.31,-.3,-1,-.1,0,0,-1);CRR=(-.06,-.42,.385,.7,-.8,-.1,0,0,-1)
FRL=(.06,-.42,.385,-.7,-.8,-.1,0,0,-1);FRR=(-.27,-.33,.31,.3,-1,-.1,0,0,-1)
def nz(k,t,a=1,f=1): s=ord(k)*1.7; return a*(math.sin(t*2.1*f+s)*.6+math.sin(t*3.7*f+s*2.3)*.4)
def mouth(k,t,base):
    if spk(k,t):
        e=min(_env(t)/_ref,1.25); h=.006+.026*e; q=math.sin(t*23+ord(k))
        return ('open',.046+.010*q-.004*e,h) if h>.010 else 'neutral'
    if base=='laugh': e=min(_env(t)/_ref,1.2); return ('smile',.074,.024+.014*e)
    if base=='smile': return ('smile',.070,.026)
    return base
def blink(k,t,lid):
    p=3.1+(ord(k)%5)*.37; q=(t+ord(k)*.61)%p
    return max(lid,1-abs(q-.09)/.09) if q<.18 else lid
def go(k,t,loc,yaw,head=(0,0,0),L=None,Rr=None,base='neutral',lid=.32,look=0,brow=0,lean=0,side=0,twist=0,st=0,feet=None,cross=0,Lp=None,Rp=None):
    w=CH[k]['w']; tk=1 if spk(k,t) else .35
    if base=='laugh' : lean+=1.6*math.sin(t*14+ord(k)); 
    head=(head[0]+nz(k,t,2.2*tk),head[1]+nz(k,t+5,2.4*tk,1.6),head[2]+nz(k,t+9,1.5*tk))
    L=L or (kn(k,1),'relax0'); Rr=Rr or (kn(k,-1),'relax0')
    feet=feet or ((.18*w,-.47,.085),(-.18*w,-.47,.085))
    return char(k,loc=tuple(loc),yaw=yaw,head=head,lid=blink(k,t,lid),look=look+nz(k,t*.5,.08),brow=brow,lean=lean+nz(k,t,.5),side=side,twist=twist,mouth=mouth(k,t,base),Lh=L,Rh=Rr,st=st,feet=feet,cross=cross,Lp=Lp,Rp=Rp,sit=False)
PA,PB,PC,PD,PE,PF=S.PA,S.PB,S.PC,S.PD,S.PE,S.PF
def crossB(k,t,loc,yaw,**kw): return go(k,t,loc,yaw,**{**dict(cross=1,L=(CRL,'relax0'),Rr=(CRR,'relax0'),feet=((.17,-.47,.085),(-.15*CH[k]['w'],-.47,.085))),**kw})
def path(t,*ks):
    p=K(t,*ks); return p
def walk(k,t,ks,extra_yaw=0,stp=.42):
    """position by keys; feet from travelled distance"""
    f=lambda x:K(x,*ks); d=0; T0=ks[0][0]; n=max(1,int((t-T0)*24)); prev=f(T0)
    for i in range(1,n+1):
        c=f(T0+(t-T0)*i/n); d+=float(np.hypot(*(c[:2]-prev[:2]))); prev=c
    v=float(np.hypot(*(f(t+.03)[:2]-f(t-.03)[:2])))/.06; m=min(v/.6,1); ph=d/stp*math.pi; w=CH[k]['w']
    ft=[(s*.13*w,-.02-m*.17*math.sin(ph+(0 if s>0 else math.pi)),.085+m*.07*max(0,math.cos(ph+(0 if s>0 else math.pi)))) for s in(1,-1)]
    return f(t),ft,m,ph
def swing(k,m,ph):
    r=[]
    for s in(1,-1):
        h=list(hang(k,s)); h[1]+=m*.14*math.sin(ph+(0 if s>0 else math.pi)); h[2]+=m*.02; r.append((h,'relax0'))
    return r
FO=lambda hm:hm@V((0,-.2,0))
def cam(loc,to,lens,fs,foc,t,t0,t1,push=.03):
    q=(t-t0)/(t1-t0); a=V(loc).lerp(V(to),push*q); c=bpy.context.scene.camera
    if c is None: camera(a,to,lens,fstop=fs,focus=foc)
    else:
        c.matrix_world=T(a)@(V(to)-a).to_track_quat('-Z','Y').to_matrix().to_4x4(); c.data.dof.focus_distance=(V(foc)-a).length
WC=((0,-10.2,2.5),(0,0,1.75),32.5)
# ---- shots
def a01(t,a,b):
    fi=lambda s:((s*.17,-.50,.22,-s*.45,-.8,.2,0,0,-1),'fist')
    go('A',t,PA,50,head=(-10,16,0),L=fi(1),Rr=fi(-1),lid=.7); crossB('B',t,(-1.76,.02,0),-22,head=(-32,2,0),base='smirk')
    cam((-1.33,-3.9,1.35),(-2.42,-.1,1.0),38,4,(-2.7,-.3,1.2),t,a,b)
def camA(hm,t,a,b): cam((-1.38,-2.0,1.3),(-2.95,-.27,1.18),60,2.0,FO(hm),t,a,b)
def a02(t,a,b):
    up=(-.21,-.49,.43,.35,-.35,.8,0,1,.1);mid=(-.13,-.52,.34,.5,-.5,.5,0,1,-.4);lw=(-.17,-.50,.24,.45,-.8,.2,0,0,-1)
    hm=go('A',t,PA,30,head=K(t,(.3,(-8,15,2)),(.7,(-8,12,2)),(1.1,(-22,3,4)),(2.6,(-22,1,4)),(3.3,(-16,4,3)),(4.1,(-20,2,4))),
      Rr=H(t,(.33,lw,'fist'),(.75,mid,'fist'),(1.05,up,'fist'),(1.6,(-.23,-.50,.41,.35,-.35,.8,0,1,.1),'fist'),(2.4,up,'fist'),(2.75,lw,'fist')),lid=K(t,(.6,.72),(1.0,.45)),look=K(t,(.6,-.2),(1.1,-.7)),base='smirk',brow=0)
    camA(hm,t,a,b)
def a03(t,a,b):
    hm=crossB('B',t,PB,5,head=K(t,(4.7,(-22,4,-3)),(5.2,(-26,2,-4)),(5.6,(-24,6,-2))),lid=.42,look=-.6,lean=K(t,(4.7,2),(5.2,5)))
    cam((-1.52,-2.35,1.26),(-1.84,0,1.23),58,2.0,FO(hm),t,a,b)
def a04(t,a,b):
    ey=(.13,-.41,.70,-.55,-.05,.75,0,1,.1)
    go('C',t,PC,0,head=K(t,(5.8,(2,12,0)),(6.6,(4,10,0)),(7.0,(12,2,0)),(7.5,(8,8,0)),(8.4,(4,9,0))),L=H(t,(5.8,ey,'fist'),(6.15,(.12,-.415,.72,-.55,-.05,.75,0,1,.1),'fist'),(6.5,ey,'fist'),(6.95,kn('C',1),'relax0')),lid=K(t,(6.6,.72),(6.95,.2),(7.4,.45)),look=K(t,(6.6,0),(7,.7),(7.8,.2)),brow=K(t,(6.6,0),(7.0,1),(7.8,.2)))
    g=(-.32,-.46,.44,.2,-.5,.7,.1,1,0);g2=(-.25,-.46,.33,1,-.2,.25,0,1,0)
    go('D',t,PD,-12,head=K(t,(5.8,(-30,0,0)),(6.3,(-34,5,-2)),(6.9,(-28,2,0)),(7.5,(-36,6,0)),(8.4,(-40,12,0))),Rr=H(t,(5.8,kn('D',-1),'relax0'),(6.2,g,'open'),(6.45,g,'open'),(6.8,g2,'thumb'),(7.15,g2,'thumb'),(7.35,g,'thumb'),(7.8,kn('D',-1),'relax0')),lean=K(t,(5.8,0),(7.2,3),(7.9,10)),brow=-1,lid=.3,look=-.4)
    cam((-.12,-3.8,1.25),(.02,0,1.02),37,3.2,(.1,-.1,1.2),t,a,b)
def a05(t,a,b):
    th=(.36,-.42,.56,-1,-.1,.45,0,1,0)
    hm=go('A',t,PA,22,head=K(t,(8.5,(10,3,2)),(9.0,(8,4,2)),(9.3,(18,4,4))),L=H(t,(8.95,kn('A',1),'thumb'),(9.28,th,'thumb'),(9.5,(.36,-.42,.575,-1,-.1,.45,0,1,0),'thumb'),(9.8,(.355,-.43,.545,-1,-.1,.45,0,1,0),'thumb')),lid=K(t,(9.0,.5),(9.4,.35)),look=.6,base='smirk',Lp=(1,.1,-.9))
    camA(hm,t,a,b)
def camD(hm,t,a,b): cam((-.88,-1.9,1.21),(.54,-.05,1.15),59,2.0,FO(hm),t,a,b)
def a06(t,a,b):
    g=(-.36,-.46,.38,-.2,-.7,.6,.2,.6,-.6)
    hm=go('D',t,PD,-32,head=K(t,(9.93,(-24,4,0)),(10.4,(-20,9,0)),(10.8,(-24,10,0))),Rr=H(t,(9.9,g,'open'),(10.05,g,'open'),(10.35,kn('D',-1),'relax0')),lean=K(t,(9.9,8),(10.5,12)),brow=-1,lid=.38,look=-.5)
    camD(hm,t,a,b)
def a07(t,a,b):
    go('A',t,PA,40,head=K(t,(11,(5,0,0)),(16.3,(5,-4,0)),(16.8,(0,14,0)),(17.6,(0,12,0)),(18.2,(8,-3,0))),lean=K(t,(16.3,0),(16.9,16),(17.6,12),(18.2,0)),base='laugh')
    # B
    bx=((14.05,(-1.82,0)),(14.9,(-1.62,-.62)),(15.6,(-1.55,-.78)),(16.3,(-1.45,-.82)),(17.1,(-1.22,-1.06)),(18.6,(-1.25,-1.08)),(19.2,(-1.42,-.98)),(20.1,(-1.70,-.70)))
    p,ft,m,ph=walk('B',t,bx); st=K(t,(14.05,0),(14.8,1),(19.4,1),(20.17,.55)); cr=K(t,(13.7,1),(14.05,0))
    sf=((.18,-.47,.085),(-.16,-.47,.085)); q=min(max((t-14.05)/.75,0),1); ft=[tuple(np.array(x)*(1-q)+np.array(y)*q) for x,y in zip(sf,ft)]
    cl=((.12,-.42,.22,-1,-.4,0,0,0,-1),(-.11,-.45,.33,1,-.4,0,0,0,-1)); cp=.05*max(0,math.sin((t-15)*15)) if 15.2<t<19.3 else 0
    go('B',t,(p[0],p[1],0),K(t,(14.05,15),(15,20),(16.4,25),(17.2,95),(17.6,150),(18.6,165),(19.2,70),(20,35)),head=K(t,(10.8,(25,0,0)),(13.8,(25,0,0)),(14.4,(10,10,0)),(15.1,(0,-14,0)),(16.3,(8,-10,0)),(17.2,(0,8,0)),(19,(5,-4,0)),(19.8,(0,12,0))),
       lean=K(t,(13.9,0),(14.4,16),(15,2),(19.2,4),(19.9,14)),st=st,feet=ft,cross=cr,L=H(t,(13.7,CRL,'relax0'),(14.1,(.27,-.42,.30,0,-1,0,0,0,-1),'relax0'),(15,cl[0],'relax0')),Rr=H(t,(13.7,CRR,'relax0'),(14.1,(-.24,-.42,.30,0,-1,0,0,0,-1),'relax0'),(15,tuple(np.array(cl[1])+np.array([0,0,cp]+[0]*6)),'relax0')),base='laugh',lid=.4)
    hs=(.30,-.52,.36,.4,-1,.1,-1,0,0)
    go('C',t,PC,0,head=K(t,(11,(12,4,0)),(13.4,(16,4,0)),(14,(28,0,0)),(15,(24,-6,0)),(16.5,(5,0,0)),(17,(-16,-4,0)),(18.8,(-14,-4,0)),(19.6,(-6,4,0))),L=H(t,(13.6,kn('C',1),'relax0'),(14.1,hs,'open'),(14.85,hs,'open'),(15.3,kn('C',1),'relax0')),base='smile')
    # D
    dk=((13.45,(.62,.1)),(14.25,(.56,-.60)),(15.0,(.52,-.70)),(15.5,(.72,-.86)),(16.3,(1.45,-1.25)),(17.0,(2.35,-1.38)),(17.7,(3.5,-1.40)),(18.15,(3.5,-1.40)),(18.8,(2.95,-1.40)),(19.5,(2.3,-1.42)),(20.2,(1.6,-1.40)))
    p,ft,m,ph=walk('D',t,dk); st=K(t,(13.45,0),(14.25,.75),(14.9,1)); q=min(max((t-13.45)/.8,0),1); w=CH['D']['w']; sf=((.18*w,-.47,.085),(-.18*w,-.47,.085)); ft=[tuple(np.array(x)*(1-q)+np.array(y)*q) for x,y in zip(sf,ft)]
    sw=swing('D',m,ph); sk=.03*math.sin((t-14)*22) if 14.1<t<14.9 else 0; rh=(-.12,-.50,.30+sk,.1,-1,.0,1,0,0)
    ee=(.14,-.52,.36,.5,-.9,.1,1,0,0)
    kr=kn('D',-1);kl=kn('D',1)
    Rk=H(t,(11.9,kr,'relax0'),(12.25,ee,'open'),(12.95,ee,'open'),(13.35,kr,'relax0'),(13.7,kr,'open'),(14.1,rh,'open'),(14.9,rh,'open'),(15.3,sw[1][0],'relax0')); Lk=H(t,(13.6,kl,'relax0'),(14.3,sw[0][0],'relax0'))
    if t>14.1 and t<14.9: Rk=(np.array(rh,float),'open')
    go('D',t,(p[0],p[1],0),K(t,(13.45,4),(13.75,-4),(14.25,-62),(14.9,-58),(15.5,25),(16.2,68),(17.7,85),(18.1,85),(18.15,-85),(20.2,-85)),head=K(t,(10.8,(34,2,0)),(13.0,(32,2,0)),(13.4,(5,0,0)),(14,(-10,10,0)),(15,(0,4,0)),(16,(6,4,0)),(20,(4,4,0))),lean=K(t,(13.4,4),(13.9,20),(14.9,8),(15.4,2)),st=st,feet=ft,L=Lk,Rr=Rk,base='smile',lid=.3)
    es=(-.50,-.22,.36,-1,-.25,.1,0,0,-1);eh=(-.50,-.30,.30,-1,-.35,.0,0,0,-1)
    go('E',t,PE,-12,head=K(t,(10.8,(-30,0,0)),(13.2,(-28,0,0)),(14.5,(-18,-2,0)),(16.2,(10,-6,0)),(17.4,(14,0,0)),(18.8,(14,0,0)),(19.2,(0,18,0)),(20,(0,8,0))),Rr=H(t,(11.3,es,'relax0'),(11.8,es,'relax0'),(12.25,eh,'relax0'),(12.9,eh,'relax0'),(13.3,kn('E',-1),'relax0')),lean=K(t,(18.8,0),(19.3,10),(20,4)),base='laugh',Rp=(0,.3,-1) if t<13.1 else None)
    go('F',t,PF,-35,head=K(t,(11,(-20,0,0)),(15.8,(-20,0,0)),(16.6,(-6,-8,0)),(18,(18,-6,0)),(19.4,(-18,-4,0))),cross=0,feet=((.2,-.47,.085),(-.18,-.47,.085)),base='laugh')
    cam(*WC,None,(0,0,1),t,a,b,0)
def a08(t,a,b):
    dk=((19.9,(2.12,-1.12)),(20.17,(1.98,-1.12)),(21.15,(.95,-1.12)),(21.6,(.55,-1.1)))
    p,ft,m,ph=walk('D',t,dk); sw=swing('D',m,ph)
    wv=(.17,-.46,.42,-.7,-.3,.4,0,1,-.4)
    hm=go('E',t,PE,-10,head=K(t,(20.4,(-2,2,0)),(21.0,(-14,-4,3)),(21.8,(-24,0,5))),L=H(t,(21.1,kn('E',1),'relax0'),(21.4,wv,'open'),(21.65,wv,'open'),(21.95,kn('E',1),'relax0')),base='laugh',lid=.25,look=K(t,(20.4,0),(21.3,-.6)),brow=1)
    if t<21.75: go('D',t,(p[0],p[1],0),-85,st=1,feet=ft,L=sw[0],Rr=sw[1],base='smile')
    go('F',t,(2.88,-.1,0),-20,base='smile'); cam((1.53,-2.75,1.15),(1.84,0,1.1),54,2.2,FO(hm),t,a,b)
def a09(t,a,b):
    hm=go('D',t,PD,-30,lean=K(t,(22.27,4),(22.55,17),(22.9,15),(23.2,3)),head=K(t,(22.27,(24,2,0)),(22.55,(0,6,0)),(22.9,(-2,8,0)),(23.2,(-18,-3,4)),(24.2,(-24,-4,6))),base='laugh',brow=K(t,(22.6,-.3),(23.2,1)),lid=.24,look=K(t,(22.5,.4),(23.2,-.8)))
    camD(hm,t,a,b)
def a10(t,a,b):
    th=(.27,-.44,.50,-1,0,.3,0,1,0); lo=(.22,-.44,.30,-1,-.2,.1,0,.5,-1)
    hm=go('B',t,(-2.44,-.22,-.1),8,st=1,feet=((.13,0,.085),(-.13,0,.085)),head=K(t,(24.2,(-20,4,-2)),(24.7,(-30,3,-4)),(25.4,(-34,0,-3))),L=H(t,(24.3,lo,'thumb'),(24.6,th,'thumb'),(24.95,(.28,-.44,.53,-1,0,.3,0,1,0),'thumb'),(25.25,lo,'thumb')),Rr=((-.36,-.12,.0,0,-.25,-1,1,0,-.1),'relax0'),lid=.42,look=-.7,Lp=(1,.2,-.8))
    x=K(t,(24.2,.22),(24.9,0)); go('A',t,(-1.53+.87*x,-.85+.49*x,-.32),150,head=(10,0,0)); cam((-1.0,-2.5,1.45),(-2.32,-.15,1.24),48,1.8,FO(hm),t,a,b)
def a11(t,a,b):
    o=(-.33,-.50,.36,-.35,-1,-.15,0,0,-1);o2=(-.27,-.54,.33,-.2,-1,-.2,0,0,-1); kr=list(kn('C',-1));kl=list(kn('C',1)); 
    for q in(kr,kl): q[1]-=.03; q[2]+=.02
    hm=go('C',t,PC,-20,lean=K(t,(25.4,5),(25.9,9),(26.9,9),(27.4,3)),head=K(t,(25.4,(8,10,2)),(26.2,(14,12,4)),(26.8,(30,14,4)),(27.3,(28,12,2)),(27.7,(8,8,2)),(28.1,(-8,2,-3)),(29.2,(-12,2,-4))),
       Rr=H(t,(25.5,kr,'relax0'),(25.9,o,'open'),(26.3,o2,'open'),(26.7,o,'open'),(27.0,o2,'open'),(27.4,kr,'relax0')),L=(kl,'relax0'),lid=K(t,(27.5,.58),(28,.32)),look=K(t,(26.2,0),(26.8,.5),(28,-.6)),base='smirk')
    cam((-1.55,-2.15,1.2),(-.68,0,1.07),49,2.2,FO(hm),t,a,b)
def a12(t,a,b):
    go('A',t,PA,30,head=(18,0,0),base='smirk',look=.6); crossB('B',t,PB,-12,head=(-4,-3,0),base='laugh',lid=.4)
    cam((-1.33,-3.9,1.35),(-2.42,-.1,1.0),38,4,(-2.7,-.3,1.2),t,a,b)
# name,start,end,chair yaw overrides,hidden chairs, chair pos overrides
SH=[('a01',0,.333,dict(B=((-1.76,.02,0),-22)),''),('a02',.333,4.733,dict(A=(PA,30)),''),('a03',4.733,5.8,dict(B=(PB,5)),''),('a04',5.8,8.5,dict(D=(PD,-12)),''),('a05',8.5,9.933,dict(A=(PA,22)),''),('a06',9.933,10.8,dict(D=(PD,-32)),''),
('a07',10.8,20.167,dict(A=(PA,40),D=(PD,4)),''),('a08',20.167,22.267,dict(E=(PE,-10),F=((2.88,-.1,0),-20)),''),('a09',22.267,24.233,dict(D=(PD,-30)),''),('a10',24.233,25.467,{},'AB'),('a11',25.467,29.3,dict(C=(PC,-20)),''),('a12',29.3,99,dict(A=(PA,30),B=(PB,-12)),'')]
def shot(f):
    t=(f+.5)/FPS
    for s in SH:
        if s[1]<=t<s[2]: return s,t
def setup(s,full=True):
    reset()
    if full:
        setroom();S.lights()
        if s[0]=='a07': audience(8);truss();area((0,-7,4.5),(0,-3.5,0),4,45,(.5,.6,1))
    for k,(p,y) in S.HOME.items(): SEAT[k]=s[3].get(k,(p,y))
    S.chairs(s[4])
def clear():
    keep=set(id(m) for m in CACHE.values()); names={m.name for m in CACHE.values()}
    for o in list(bpy.data.objects):
        g=o.get('tag','')
        if o.get('dyn') or (g and not g.startswith('chair')):
            m=o.data; bpy.data.objects.remove(o)
            if m.users==0: bpy.data.meshes.remove(m)
def pose(s,t): clear(); globals()[s[0]](t,s[1],min(s[2],DUR))
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='check':
        i,n,step=map(int,sys.argv[2:5]); cur=None
        only=sys.argv[5].split(',') if len(sys.argv)>5 else None
        for f in list(range(0,N,step))[i::n]:
            s,t=shot(f)
            if only and s[0] not in only: continue
            if s is not cur: setup(s,False);cur=s
            pose(s,t)
            for b in check(.015): print('HIT',s[0],round(t,2),*b,flush=True)
        print('OK',i)
    else:
        w,spp,th=map(int,sys.argv[2:5]); out=sys.argv[5]; os.makedirs(out,exist_ok=True); fr=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(N)
        cur=None
        for f in fr:
            p=os.path.abspath(f'{out}/{f:04d}.png')
            try: os.close(os.open(p+'.lock',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            t0=time.time(); s,t=shot(f)
            if s is not cur: setup(s);bpy.context.scene.render.use_persistent_data=True;cur=s
            pose(s,t); render(p,w,w*16//9,spp,threads=th); print('DONE',f,s[0],round(time.time()-t0,1),flush=True)
