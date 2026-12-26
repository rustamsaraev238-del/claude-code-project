import bpy, math, random, os
import numpy as np
from mathutils import Vector as V, Matrix as M, Euler
R=math.radians
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
_m={}; PR=[]; TAG=[None]; SEAT={}; SHO={}
def mat(col,rough=.55,sheen=0,sss=0,emit=0,metal=0,key=None):
    k=(col,rough,sheen,sss,emit,metal)
    if k in _m: return _m[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    if sheen: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Tint'].default_value=lin(col)
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.05,.02,.01); b.inputs['Subsurface Scale'].default_value=.4
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    _m[k]=m; return m
def plaid():
    if 'plaid' in _m: return _m['plaid']
    m=bpy.data.materials.new('plaid'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.8
    uv=n.new('ShaderNodeUVMap'); s=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0],s.inputs[0])
    outs=[]
    for i in(0,1):
        a=n.new('ShaderNodeMath');a.operation='FRACT';l.new(s.outputs[i],a.inputs[0])
        c=n.new('ShaderNodeMath');c.operation='LESS_THAN';c.inputs[1].default_value=.45;l.new(a.outputs[0],c.inputs[0]);outs.append(c)
    add=n.new('ShaderNodeMath');l.new(outs[0].outputs[0],add.inputs[0]);l.new(outs[1].outputs[0],add.inputs[1])
    d=n.new('ShaderNodeMath');d.operation='DIVIDE';d.inputs[1].default_value=2;l.new(add.outputs[0],d.inputs[0])
    r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';e=r.color_ramp.elements
    e[0].color=lin('#c4152a');e[1].position=.75;e[1].color=lin('#1d1418');x=e.new(.4);x.color=lin('#7a1020')
    l.new(d.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);_m['plaid']=m;return m
CACHE={}
def inst(me,name,mw):
    o=bpy.data.objects.new(name,me); o['tag']=TAG[0] or ''; bpy.context.scene.collection.objects.link(o)
    if mw is not None: o.matrix_world=mw
    return o
def mesh(name,vs,fs,mt,parent=None,mw=None,uvs=None,smooth=True,key=None):
    o=_mesh(name,vs,fs,mt,parent,mw,uvs,smooth)
    if key is not None: CACHE[key]=o.data; o.data.use_fake_user=True
    return o
def _mesh(name,vs,fs,mt,parent=None,mw=None,uvs=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); 
    if uvs is not None:
        ul=me.uv_layers.new(name='UVMap')
        for lp in me.loops: ul.data[lp.index].uv=uvs[lp.vertex_index]
    me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.materials.append(mt); o=bpy.data.objects.new(name,me); o['tag']=TAG[0] or ''; bpy.context.scene.collection.objects.link(o)
    if mw is not None: o.matrix_world=mw
    return o
sp=lambda x,p:np.sign(x)*np.abs(x)**p
def grid(nu,nv):
    th=np.linspace(0,2*np.pi,nu,endpoint=False); ph=np.linspace(-np.pi/2,np.pi/2,nv)
    return np.meshgrid(th,ph)
def gridfaces(nu,nv,keep=None):
    f=[]
    for j in range(nv-1):
        for i in range(nu):
            q=(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i)
            if keep is None or any(keep[k] for k in q): f.append(q)
    return f
def superell(rx,ry,rz,e1=.6,e2=.6,nu=48,nv=32):
    t,p=grid(nu,nv); x=rx*sp(np.cos(p),e1)*sp(np.cos(t),e2); y=ry*sp(np.cos(p),e1)*sp(np.sin(t),e2); z=rz*sp(np.sin(p),e1)
    return np.stack([x,y,z],-1).reshape(-1,3)
def blob(r,mt,mw,e=.8,e2=None,n=(32,20)):
    k=('blob',tuple(round(x,4) for x in r),e,e2,n,mt.name)
    if k in CACHE: return inst(CACHE[k],'blob',mw)
    return mesh('blob',superell(*r,e,e2 or e,*n),gridfaces(*n),mt,mw=mw,key=k)
def T(x,y=0,z=0): return M.Translation((x,y,z)) if not hasattr(x,'x') else M.Translation(x)
def rot(x=0,y=0,z=0): return Euler((R(x),R(y),R(z))).to_matrix().to_4x4()
def bez(pts,n=24):
    # Catmull-Rom smooth
    P=[V(p) for p in pts]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n; a,b,c,d=P[i-1:i+3]
            o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(P[-2]); return o
def tube(path,rad,mt,nu=20,cap=True,uvs=1,name='tube',squash=1,mw=None,key=None):
    if key in CACHE: return inst(CACHE[key],name,mw)
    n=len(path); vs=[];uv=[]; L=0; up=None
    fr=[]
    for i,p in enumerate(path):
        t=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized()
        if up is None: up=t.orthogonal()
        up=(up-t*up.dot(t)).normalized(); s=t.cross(up); fr.append((p,t,up,s))
    ks=[]
    r0=rad(0);r1=rad(1)
    if cap: ks+=[(0,-math.sin(a)*r0*.8,math.cos(a)*r0) for a in(1.55,1.2,.8,.4)]
    ks+=[(i,0,rad(i/(n-1))) for i in range(n)]
    if cap: ks+=[(n-1,math.sin(a)*r1*.8,math.cos(a)*r1) for a in(.4,.8,1.2,1.55)]
    for i,off,r in ks:
        p,t,u,s=fr[i]
        if i: pass
        for k in range(nu):
            a=2*math.pi*k/nu; vs.append(p+t*off+u*math.cos(a)*r+s*math.sin(a)*r*squash)
            uv.append((k/nu*4,(p-path[0]).length*7+.2))
    return mesh(name,vs,gridfaces(nu,len(ks)),mt,uvs=uv,mw=mw,key=key)
def ss(a,b,x): 
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

HX,HY,HZ=.235,.205,.255
def headpt(NU=400,NV=268):
    vs=superell(HX,HY,HZ,.62,.62,NU,NV)
    return vs
def shell(vs,mask,thick,mt,mw,NU=400,NV=268,key=None):
    c=np.array([0,0,0]); d=vs/np.linalg.norm(vs,axis=1,keepdims=True)
    k=np.clip(mask,0,1)**.62; disp=vs+d*(thick*k-.004*(mask<=0))[:,None]
    return mesh('shell',disp,gridfaces(NU,NV,mask>0),mt,mw=mw,key=key)

CH=dict(
 A=dict(skin='#e2a583',hair='#a5865c',beard='#7d5f40',iris='#7f99a3',top='#26221f',bottom='#1c1b1d',shoe='#0f0f10',w=1.18,belly=.05,hs='short',sleeve='short',bs='full',ink='line'),
 B=dict(skin='#d69c74',hair='#1d1512',beard=None,iris='#4a3222',top='#151a2a',bottom='#6d8aa3',shoe='#8e1f2c',w=.95,belly=0,hs='back',sleeve='short',ink='tee'),
 C=dict(skin='#cf966f',hair='#2b1c15',beard='#1b1210',iris='#3d281b',top='#1c1a20',bottom='#66839c',shoe='#d8d4ca',w=1.27,belly=.08,hs='messy',sleeve='long',bs='full',ink='hood'),
 D=dict(skin='#eab193',hair='#98714c',beard='#75513a',iris='#7f99a3',top='PLAID',bottom='#25364a',shoe='#e0dcd2',w=1.12,belly=.03,hs='short2',sleeve='long',bs='full',ink='open'),
 E=dict(skin='#dda27c',hair='#2a1b15',beard='#1f1411',iris='#4a3222',top='#b0529c',bottom='#1c1d24',shoe='#26262a',w=1.0,belly=0,hs='curly',sleeve='long',bs='full',ink='bomb'),
 F=dict(skin='#e6ab88',hair='#a8683a',beard=None,iris='#6f8a72',top='#17171b',bottom='#7e9bb1',shoe='#ecebe6',w=.92,belly=0,hs='curly',sleeve='short',ink='yellow'))

def hand(pos,dirv,skin,kind='open',side=1,palm=V((0,0,-1)),s=1):
    cnt=[0]
    d=dirv.normalized(); n=(palm-d*palm.dot(d)); n=(n if n.length>.05 else d.orthogonal()).normalized(); w=d.cross(n)
    mw=M((( w.x,d.x,n.x,pos.x),(w.y,d.y,n.y,pos.y),(w.z,d.z,n.z,pos.z),(0,0,0,1)))@M.Scale(s,4)
    blob((.045,.05,.026),skin,mw@T(0,.035,0),.7)
    def fing(pts,r):
        cnt[0]+=1; tube(bez(pts,6),lambda t:r*(1-.15*t),skin,nu=12,mw=mw,key=('f',kind,side,cnt[0],skin.name))
    if kind in('fist','thumb'):
        for i in range(4):
            x=(-.034+.0225*i); fing([(x,.07,-.006),(x,.092,.022),(x,.062,.042),(x,.04,.03)],.0135)
        if kind=='thumb': fing([(side*.03,.03,.01),(side*.075,.045,.012),(side*.125,.05,.004)],.0165)
        else: fing([(side*.04,.02,.01),(side*.045,.055,.038),(side*.005,.07,.052)],.0145)
    else:
        for i in range(4):
            x=(-.036+.024*i); c=.02 if kind=='open' else .045; l=[.075,.09,.088,.07][i]
            fing([(x,.065,0),(x*1.12,.065+l*.5,c*.25),(x*1.18,.065+l*(1 if kind=='open' else .8),c)],.0125)
        fing([(side*.035,.015,0),(side*.07,.04,.012),(side*.08,.08,.02)],.0145)
def ik(a,b,l1,l2,pole):
    d=b-a; L=min(d.length,(l1+l2)*.995); u=d.normalized(); b=a+u*L
    x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=pole-u*pole.dot(u); p=p.normalized() if p.length>1e-3 else u.orthogonal()
    return a+u*x+p*h,b

def char(k,loc=(0,0,0),yaw=0,sit=True,lean=0,side=0,head=(0,0,0),L=None,Rr=None,Lk='open',Rk='open',mouth='neutral',lid=.35,look=0,brow=0,legs='sit',Ld=None,Rd=None,pose=None,Lp=None,Rp=None,lookz=0,only=None,Lh=None,Rh=None,twist=0,st=None,feet=None,cross=0):
    """faces -Y at yaw 0. head=(yaw,pitch,roll). L=+x hand (char's left), Rr=-x. targets in chest-local coords"""
    c=CH[k]; w=c['w']; Lpm=Rpm=None
    if Lh is not None:
        pose=None; un=(rot(z=twist)@rot(x=lean,y=side)).inverted(); u3=un.to_3x3()
        L=un@V(Lh[0][:3]);Ld=u3@V(Lh[0][3:6]);Lpm=u3@V(Lh[0][6:9]);Lk=Lh[1]; Rr=un@V(Rh[0][:3]);Rd=u3@V(Rh[0][3:6]);Rpm=u3@V(Rh[0][6:9]);Rk=Rh[1]
    if not sit:
        L=L or (.40*w,-.10,-.02); Rr=Rr or (-.40*w,-.10,-.02)
    elif pose:
        b=.25*c['belly']; un=(rot(x=lean,y=side)).inverted()
        P=dict(knees=(((.185*w,-.33-b,.175),(-.15,-1,-.12)),((-.185*w,-.33-b,.175),(.15,-1,-.12))),
               lap=(((.085,-.40-b,.165),(-1,-.35,0)),((-.075,-.42-b,.262),(1,-.35,-.05))))[pose]
        if L is None: L=un@V(P[0][0]); Ld=un.to_3x3()@V(P[0][1]); Lk='relax0'
        if Rr is None: Rr=un@V(P[1][0]); Rd=un.to_3x3()@V(P[1][1]); Rk='relax0'
    if sit: SEAT[k]=(loc,yaw)
    TAG[0]=k+':torso'
    skin=mat(c['skin'],.5,sss=.12); hairm=mat(c['hair'],.5); 
    topm=plaid() if c['top']=='PLAID' else mat(c['top'],.85,sheen=.25); bot=mat(c['bottom'],.85,sheen=.15)
    hip=(.535 if sit else .72) if st is None else .535+.185*st
    root=T(*loc)@rot(z=yaw); chest=root@T(0,0,hip)@rot(z=twist)@rot(x=lean,y=side)
    # torso: rings
    n,nu=(110,520) if c['ink']=='open' else (22,56); TH=.56
    def ring(t,grow=0):
        wd=(.19+.045*math.sin(math.pi*min(t*1.05,1))**.8+.055*t)*w+grow; dp=(.135+.03*math.sin(math.pi*t))*w+c['belly']*math.exp(-((t-.33)/.28)**2)+grow
        if t>.8: q=(t-.8)/.2; f=math.sqrt(max(1-(q*.93)**2.2,0)); wd=wd*(.33+.67*f); dp*=(.5+.5*f)
        if t<.08: f=.8+.2*t/.08; wd*=f;dp*=f
        return wd,dp
    def torso(grow,mt,maskf=None):
        vs=[];uv=[];ks=[]
        for j in range(n+1):
            t=j/n; wd,dp=ring(t,grow)
            if ('t',k,grow) in CACHE: break
            for i in range(nu):
                a=2*math.pi*i/nu; x=wd*sp(math.cos(a),.78); y=dp*sp(math.sin(a),.78)
                if y<0: y-=c['belly']*.6*math.exp(-((t-.33)/.28)**2)
                z=t*TH
                keep=True if maskf is None else maskf(x,y,t)
                ks.append(keep); vs.append((x,y,z)); uv.append((x*7+(.5 if y>0 else 0),z*7))
        if ('t',k,grow) in CACHE: return inst(CACHE[('t',k,grow)],'torso',chest)
        fs=[f for f in gridfaces(nu,n+1) if all(ks[q] for q in f)]
        if maskf is None: fs.append(tuple(range(n*nu,n*nu+nu)));fs.append(tuple(range(nu-1,-1,-1)))
        o=mesh('torso',vs,fs,mt,mw=chest,uvs=uv,key=('t',k,grow)); return o
    if c['ink']=='open':
        torso(0,mat('#cfc8ba',.9)); o=torso(.016,topm,lambda x,y,t:not(y<0 and abs(x)<.03+.075*(1-abs(t-.45))))
        o['tag']='';o['dyn']=1;md=o.modifiers.new('s','SOLIDIFY');md.thickness=.018;md.offset=0
        for x,t,a,b,col in((0,.5,.05,.04,'#5d7f93'),(-.02,.47,.03,.028,'#c58a3c'),(.022,.54,.022,.02,'#3a332e'),(0,.4,.045,.012,'#3a332e'),(.0,.62,.04,.01,'#c58a3c')): bpy.context.view_layer.update(); PR.append((x,t,a,b,col))
        for s in(-1,1):
            pts=[(s*.12,.05,TH+.0),(s*.13,-.05,TH-.005),(s*.075,-.125*w,TH-.075)]
            tube([chest@V(p) for p in bez(pts,8)],lambda t:.026-.008*t,topm,squash=.6)
    else: torso(0,topm)
    fy=lambda t:-(ring(t)[1]+c['belly']*.6*math.exp(-((t-.33)/.28)**2))
    def decal(x,t,sx,sz,mt,ang=0,e=1,d=.004): return blob((sx,.005,sz),mt,chest@T(x,fy(t)-d+.012*(abs(x)/.1)**2,t*TH)@rot(y=ang),e,n=(24,12))
    if c['ink']=='open':
        for q,(x,t,a,b,col) in enumerate(PR): decal(x,t,a,b,mat(col,.8),d=.004+.002*q)
        PR.clear()
    if c['ink']=='line':
        tube([chest@V((-.06+.12*i/12,fy(.66)-.001-.0,.66*TH+.006*math.sin(i*.9)+.0015*i)) for i in range(13)],lambda t:.0045,mat('#c9cf3a',.6),nu=8)
    if c['ink']=='tee':
        decal(0,.45,.075,.07,mat('#7fb7cf',.8),e=.25);decal(0.015,.42,.035,.05,mat('#e8e2d2',.8),d=.007);decal(-.06,.63,.024,.024,mat('#cfd3d6',.8));decal(.03,.63,.05,.012,mat('#cfd3d6',.8),e=.3)
    if c['ink']=='bomb':
        g=mat('#2f8a55',.7);y=mat('#e7c437',.6); decal(.085,.55,.04,.04,g);decal(.085,.55,.022,.011,y,45,d=.009)
        decal(.113,.63,.012,.016,g,40)
        for a in range(0,180,45): decal(.135,.68,.022,.0045,y,a,d=.008)
    if c['ink']=='yellow':
        y=mat('#dfb52c',.7); decal(0,.6,.085,.02,y,e=.3);decal(0,.51,.06,.013,y,e=.3)
    # collar / hood
    nk=chest@V((0,.0,TH)); 
    if c['ink']=='hood':
        ringp=[chest@V((.19*math.cos(a),.0+.165*math.sin(a),TH-.045+.05*math.sin(a))) for a in np.linspace(0,2*math.pi,33)]
        tube(ringp,lambda t:.05,topm,cap=False)
        blob((.15,.075,.1),topm,chest@T(0,.16,TH-.05),.8)
        for s in(-1,1): tube([chest@V((s*(.035+.006*t),fy(.84-.36*t)-.007,(.84-.36*t)*TH)) for t in np.linspace(0,1,10)],lambda t:.0065,mat('#5a5662',.8),nu=8)
        tube([chest@V((0,fy(t)-.001,t*TH)) for t in np.linspace(.1,.82,14)],lambda t:.004,mat('#4a4650',.4),nu=6)
    elif c['ink']!='open':
        ringp=[chest@V((.093*math.cos(a),.0+.088*math.sin(a),TH-.004+.018*math.sin(a))) for a in np.linspace(0,2*math.pi,33)]
        tube(ringp,lambda t:.014,topm,cap=False)
    HB=T(0,-.02,TH+.02+HZ*.93)
    hm=chest@rot(y=-side*.6,x=-lean*.6)@HB@T(0,0,-HZ*.8)@rot(z=head[0])@rot(x=head[1])@rot(y=head[2])@T(0,0,HZ*.8)
    tube([chest@V((0,.01,TH-.09)),chest@V((0,.0,TH+.02)),hm@V((0,.02,-HZ*.7))],lambda t:.085,skin,cap=False)
    TAG[0]=k+':head'
    # head
    HC=('hair',k) in CACHE
    if HC:
        for q_ in('head','beard','hair'):
            if (q_,k) in CACHE: inst(CACHE[(q_,k)],'shell',hm)
    vs=headpt() if not HC else np.zeros((1,3)); n1=vs/np.array([HX,HY,HZ]); taper=1-.0*n1[:,2]; 
    face=vs.copy(); face[:,0]*=1+.05*(-n1[:,2]*(1 if k in'AC' else -.6)); 
    if not HC: mesh('head',face,gridfaces(400,268),skin,mw=hm,key=('head',k))
    u=n1[:,0];f=-n1[:,1];v=n1[:,2]; au=np.abs(u)
    for s in(-1,1):
        em=hm@T(s*(HX+.012),.015,-.02)@rot(z=s*-15); blob((.024,.042,.056),skin,em,.95); blob((.008,.022,.034),mat('#b9785a',.6),em@T(s*.02,-.008,0),1)
    mz=-.44
    fr=lambda x,z: -HY*(1-abs(x/HX)**3.2)**(1/3.2)*min(1,(1-abs(z/HZ)**3.2)**(1/3.2)) # approx front surface
    if c['beard'] and not HC:
        bm=mat(c['beard'],.6)
        edge=-.2+.0*au; lim=np.interp(np.arctan2(au,f),[0,.35,.75,1.05,1.35,1.7,3.2],[-.2,-.25,-.34,-.16,.12,.2,.2])
        m=ss(0,.16,lim-v)*ss(-.35,.05,f)
        mo=((u/.36)**2+((v-mz)/.125)**2); m=m*ss(.85,1.5,mo)
        # cheek dip
        lump=1+.10*np.sin(u*19+v*7)*np.sin(v*17)+.05*np.sin(u*43)
        th=(.020+(.05 if k in 'AC' else .032)*ss(-.45,-1.0,v)*ss(-.1,.7,f))*lump*(1.12 if k in 'AC' else .95)
        bv=face.copy(); shell(bv,m,th,bm,hm,key=('beard',k))
    if not HC:
        # hair
        front=ss(-.1,.5,f)
        H=dict(short=(.50,.034),short2=(.56,.032),back=(.60,.045),messy=(.42,.06),curly=(.34,.05))[c['hs']]
        hl=np.where(f>.35,H[0]-(np.where(au>.72,(au-.72)*2.0,0)),np.where(f>-.25,-.02+.15*(f>0.1),-.62))
        # smooth angular interpolation of hairline
        a=np.arctan2(au,f); hl=np.interp(a,[0,.72,.98,1.25,1.65,2.1,3.2],[H[0],H[0]+(.04 if c['hs']!='curly' else -.05),.16,-.05,-.0 if True else 0,-.55,-.7])
        if c['hs']=='short2': hl=hl+np.where(a<.95,.10*np.abs(np.sin(a*3)),0)
        if c['hs']in('curly','messy'): hl=hl+.05*np.sin(u*17)*(a<.9)
        m=ss(0,.12,v-hl); topw=ss(.35,.9,v)
        ph=dict(short=.10*np.sin(u*26+3*f)*topw,short2=.10*np.sin(u*22+4*f)*topw,back=.13*np.sin(u*15+1.2*np.sin(f*3))*topw,messy=.24*np.sin(u*11+4*f)*np.cos(f*7+u*3),curly=.26*np.sin(u*20+2+3*f)*np.sin(f*17+1)+.14*np.sin(v*19+u*11))[c['hs']]
        ex=dict(short=.018*topw,short2=.018*topw*(1+u*.4),back=.065*topw*(1-.35*f)+.035*topw*ss(.2,.9,f),messy=.05*topw*(1+.35*u),curly=.045*topw+.012)[c['hs']]
        th=(H[1]*(.55+.45*ss(-.1,.4,v))+ex)*(1+ph)
        shell(face,m,th,hairm,hm,key=('hair',k))
    # eyes
    for s in(-1,1):
        ez=.055; ex_=s*.092; ey=fr(ex_,ez)-.0; E_=hm@T(ex_,ey+.004,ez)@rot(z=s*14)
        blob((.052,.016,.037),mat('#f3f0ea',.25),E_,.35)
        ix=look*.024; I=E_@T(ix,-.0135,-.002+lookz*.01)
        blob((.0235,.006,.0265),mat(c['iris'],.3),I,1); blob((.0125,.004,.014),mat('#0c0b0c',.2),I@T(0,-.0045,0),1); blob((.0045,.003,.005),mat('#ffffff',.2,emit=.6),I@T(.008,-.0075,.009),1)
        lh=.072*lid
        if lid>0: 
            blob((.058,.024,max(lh/2,.006)),skin,E_@T(0,-.0,.041-lh/2),.35)
        blob((.057,.0215,.004),mat('#5a3527' if k!='B' else '#1d1512',.6),E_@T(0,-.001,.041-lh),.5)
        bw=mat(c['hair'] if k not in'AD' else '#a2683a',.7)
        q=[E_@V((s*(-.052+.026*i),-.014+(.004*i if i>2 else 0),.066+.010*math.sin(i/4*math.pi)+brow*(.02 if i<2 else -.004)*(1 if brow<0 else 1)+(.008 if brow>0 else 0))) for i in range(5)]
        tube(bez(q,5),lambda t:(.0095 if k in'CE' else .0075)*(1.1-.5*t),bw,nu=10)
    # mouth
    Mx=hm@T(0,fr(0,mz*HZ)-.001,mz*HZ); dk=mat('#1c0a0c',.5)
    if mouth in('neutral','smirk'):
        d=.012 if mouth=='smirk' else 0
        tube(bez([Mx@V((-.048,.004,.0)),Mx@V((0,-.003,-d*.8)),Mx@V((.05,.004,d))],8),lambda t:.0062,dk,nu=10)
    else:
        if isinstance(mouth,tuple): mouth,W,Hh=mouth
        else: W,Hh=dict(open=(.05,.024),smile=(.074,.036),o=(.03,.026))[mouth]
        nn=26;pts=[]
        for i in range(nn):
            a=2*math.pi*i/nn; x=W*sp(math.cos(a),.7); z=Hh*sp(math.sin(a),.8)
            if mouth=='smile': z=(z*.0+ (0.012 if math.sin(a)>=0 else 0.012-Hh*1.7*abs(math.sin(a))))+ .010*(x/W)**2
            pts.append((x,z))
        vs2=[(x,-.007+.02*(x/.1)**2,z) for x,z in pts]+[(x*1.0,.02,z) for x,z in pts]
        mesh('mouth',vs2,[tuple(range(nn))]+[(i,(i+1)%nn,nn+(i+1)%nn,nn+i) for i in range(nn)],dk,mw=Mx,smooth=False)
        if mouth in('smile','open') and Hh>.013: blob((round(W*.72,3),.005,.0065),mat('#f4efe4',.3),Mx@T(0,-.006,.006 if mouth=='smile' else Hh*.62),.5)
    # arms
    if only=='head': return hm
    shx=ring(.76)[0]-.03
    for s,tg,kind,pole,dv in((1,L,Lk,Lp,Ld),(-1,Rr,Rk,Rp,Rd)):
        TAG[0]=k+(':armL' if s>0 else ':armR')
        sh=V((s*shx,.0,.76*TH)); SHO[TAG[0]]=chest@sh; tg=V(tg) if tg else V((s*.2*w,-.22,.02))
        pl=V(pole) if pole else V((s*1,.3,-.55 if w<1.2 else -.15))
        el,hd=ik(sh,tg,.29,.28,pl); P=[chest@p for p in bez([sh,sh.lerp(el,.5)+V((s*.01,0,.0)),el,el.lerp(hd,.5),hd],10)]
        r=.072*(.75+.25*w)
        if c['sleeve']=='long':
            tube(P[:-2],lambda t:r*(1-.33*t),topm); tube(P[-6:-1],lambda t:r*.74,topm); tube(P[-5:],lambda t:.036,skin)
        else:
            cut=int(len(P)*.46); tube(P,lambda t:.05*(1-.25*t)*(.8+.2*w),skin); tube(P[:cut],lambda t:r*(1.0+.08*t),topm)
            if k=='A': tube(P[-4:-2],lambda t:.043,mat('#2a2320',.5,metal=.3))
        hand(chest@(hd),(chest.to_3x3()@(V(dv) if dv else hd-el)),skin,kind,side=(1 if s<0 else -1),palm=chest.to_3x3()@(Lpm if s>0 else Rpm) if Lpm is not None else (V((0,1,0)) if kind=='thumb' else V((0,0,-1)) if dv else V((-s*.8,-.1 if kind!='thumb' else .6,-.5))),s=1.12)
    TAG[0]=k+':pelvis'
    # legs
    pel=root@T(0,0,hip+.02); blob((.2*w,.15*w,.11),bot,pel,.7)
    def leg(s,knee,foot,ta=0):
        TAG[0]=k+(':legL' if s>0 else ':legR')
        P=[root@V(p) for p in bez([(s*.1*w,0,hip+.0),V((s*.1*w,0,hip)).lerp(V(knee),.55),knee,V(knee).lerp(V(foot),.5),foot],10)]
        tube(P,lambda t:(.1-.032*t)*(.8+.2*w),bot)
        sm=mat(c['shoe'],.6); fm=root@T(V(foot))@rot(z=ta); blob((.055,.115,.045),sm,fm@T(0,-.055,-.035),.7); blob((.058,.12,.014),mat('#e9e4d8' if k!='A' else '#1a1a1a',.7),fm@T(0,-.055,-.068),.5)
    if st is not None:
        l_=.45-.12*st
        for s,f in((1,feet[0]),(-1,feet[1])):
            h=V((s*.1*w,0,hip)); f=V(f); kn,_=ik(h,f,max(l_,(f-h).length/1.98),max(l_,(f-h).length/1.98),V((s*.12,-1,.35)))
            if cross and s==1: 
                e=cross; kn=kn.lerp(V((.30*w,-.36,hip+.13)),e); f=f.lerp(V((-.20,-.40,hip+.225)),e)+V((.0,-.16,.10))*(4*e*(1-e)); leg(s,kn,f,10-90*e)
            elif cross and s==-1: leg(s,kn.lerp(V((-.15*w,-.44,hip)),cross),f,-10)
            else: leg(s,kn,f,s*10)
    elif legs=='sit': 
        for s in(-1,1): leg(s,(s*.175*w,-.44,hip),(s*.18*w,-.47,.085),s*12)
    elif legs in('cross','crossR'):
        q=1 if legs=='cross' else -1
        leg(-q,(-q*.15*w,-.44,hip),(-q*.15*w,-.47,.085),-q*8); leg(q,(q*.30*w,-.36,hip+.13),(-q*.20,-.40,hip+.225),-q*80)
    elif legs=='stand':
        for s in(-1,1): leg(s,(s*.12*w,-.02,.4),(s*.13*w,0,.085),s*10)
    elif legs=='walk':
        leg(1,(.12,-.16,.42),(.12,-.24,.085),5);leg(-1,(-.12,-.02,.4),(-.12,.2,.12),-5)
    elif legs=='rise':
        for s in(-1,1): leg(s,(s*.15*w,-.24,.44),(s*.16*w,-.1,.085),s*10)
    TAG[0]=None
    return hm
def chair(loc,yaw,col='#7f0c22',w=1,name='x'):
    TAG[0]='chair'+name+':chair'
    m=mat(col,.8,sheen=.8); X=T(*loc)@rot(z=yaw)
    sw=w; blob((.30*sw+.06,.27,.085),m,X@T(0,.0,.335),.55)
    n=9
    for i in range(n):
        a=R(-98+196*i/(n-1)); x=(.31*sw+.125)*math.sin(a); y=.33*math.cos(a)*(1 if math.cos(a)>0 else .6)+.02*sw; h=.46-.27*abs(math.sin(a))**2
        blob((.105*(.8+.2*sw),.06,h/2+.05),m,X@T(x,y,.33+h/2)@rot(z=-math.degrees(a)),.6)
    d=mat('#2a1a14',.5)
    for sx in(-1,1):
        for sy in(-1,1): tube([X@V((sx*.2*sw,sy*.16,.27)),X@V((sx*.26*sw,sy*.22,0))],lambda t:.022-.008*t,d,nu=10)
    TAG[0]=None
def leafmesh(col,edge=None):
    return mat(col,.5,sheen=.1)
_leaf={}
def leaf(mw,L,W,mt,bend=.35,em=None):
    k=(round(W/L,1),round(bend,1))
    if (k,mt.name) not in _leaf:
        vs=[];n=10
        for i in range(n+1):
            t=i/n; w=(W/L)*math.sin(math.pi*min(t*.97+.03,1)**.8)**.8/2
            z=-bend*t*t
            for x,dz in((-w,.03),(-w*.7,.012),(0,-.02),(w*.7,.012),(w,.03)): vs.append((x,t,z+dz))
        fs=[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(n) for j in range(4)]
        me=bpy.data.meshes.new('leaf');me.from_pydata(vs,[],fs);me.update();me.polygons.foreach_set('use_smooth',[True]*len(fs));me.materials.append(mt)
        if em: 
            me.materials.append(em)
            for p in me.polygons:
                if p.index%4 in(0,3): p.material_index=1
        _leaf[(k,mt.name)]=me
    o=bpy.data.objects.new('leaf',_leaf[(k,mt.name)]);bpy.context.scene.collection.objects.link(o)
    md=None;o.matrix_world=mw@M.Scale(L,4);return o
def bush(c,rx,rz,n,seed=0,big=False):
    random.seed(seed); cols=['#24573a','#1b4531','#2f6b42','#173a2b']
    for i in range(n):
        a=random.uniform(-math.pi,math.pi); q=math.sqrt(random.random())
        p=V(c)+V((q*rx*math.cos(a),random.uniform(-.25,.1),q*rz*math.sin(a)))
        r=T(p)@rot(z=random.uniform(100,260),x=random.uniform(-50,35),y=random.uniform(-30,30))
        if big: leaf(r,random.uniform(.32,.46),.2,mat('#2c6140',.4),em=mat('#c9c48a',.5))
        else: leaf(r,random.uniform(.4,.7),.09,mat(random.choice(cols),.5))
def box(sz,mw,mt,bev=.01):
    x,y,z=[s/2 for s in sz]; vs=[(a*x,b*y,c*z) for c in(-1,1) for b in(-1,1) for a in(-1,1)]
    o=mesh('box',vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],mt,mw=mw,smooth=False)
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def bookcase(X,W=3.4,H=3.4):
    d=mat('#20262a',.6); box((W,.05,H),X@T(0,.2,H/2),mat('#12171b',.8),0)
    random.seed(4); cols=['#7d1f2b','#c9b68c','#2f5d73','#d8cfb6','#38543f','#9b5a2a','#b9a37a','#3b3a4a','#8d2f2a','#cfc4a4','#256070']
    nz=int(H/.42)
    for j in range(nz+1): box((W,.34,.035),X@T(0,.04,.06+j*.42),d,.006)
    for i in range(4): box((.04,.34,H),X@T(-W/2+i*W/3,.04,H/2),d,.006)
    for j in range(nz):
        x=-W/2+.05
        while x<W/2-.1:
            if random.random()<.06: x+=random.uniform(.05,.2);continue
            w=random.uniform(.025,.055);h=random.uniform(.22,.33); tl=random.choice([0,0,0,0,14,22]) if random.random()<.6 else 0
            box((w,.2,h),X@T(x+w/2+(h*math.sin(R(tl))/2),-.02,.08+j*.42+h/2*math.cos(R(tl))+w/2*math.sin(R(tl)))@rot(y=tl),mat(random.choice(cols),.7),.005); x+=w+.004+(h*math.sin(R(tl))*.45 if tl else 0)
def setroom():
    wall=mat('#24383a',.8); fr=mat('#1c2d30',.7)
    box((16,.1,12),T(0,2.05,6),wall,0)
    for i in range(-7,8):
        for z,h in((1.0,1.5),(3.0,2.0),(5.4,2.4),(8.0,2.4)):
            x=i*1.1
            for sx in(-1,1): box((.045,.05,h),T(x+sx*.43,1.98,z),fr,.012)
            for sz in(-1,1): box((.9,.05,.045),T(x,1.98,z+sz*h/2),fr,.012)
    # floor boards
    for i in range(40): box((12,.24,.06),T((i%2)*.3,-7.5+i*.25+0,-.03),mat(['#6d4128','#74472c','#643a24'][i%3],.45),.006)
    # painting: own cartoon portrait of a long dark haired man, plus raised fist
    P=T(-.2,1.9,2.4); box((2.7,.06,1.75),P,mat('#1a1416',.6),.02)
    pt=lambda x,z,a,b,c,ang=0,e=1,d=0:blob((a,.012+d*0,b),mat(c,.8),P@T(x,-.04-d*.012,z)@rot(y=ang),e)
    pt(-.55,.1,.7,.74,'#33303d',e=.5); pt(.8,.05,.5,.78,'#5b3b30',e=.4,d=1)
    pt(-.3,-.08,.33,.6,'#c98a5e',8,d=2); pt(-.55,-.1,.2,.72,'#15131a',10,d=3); pt(-.02,.0,.14,.72,'#15131a',-14,d=3); pt(-.28,.45,.42,.25,'#15131a',d=3)
    for s in(-1,1): pt(-.28+s*.12,.06,.075,.022,'#f1e6cf',s*-14,d=4);pt(-.28+s*.12,.06,.02,.022,'#201512',d=5);pt(-.28+s*.12,.13,.1,.018,'#15131a',s*-20,d=5)
    pt(-.27,-.33,.1,.03,'#5c1c1c',d=4); pt(-.27,-.12,.022,.09,'#a5683f',d=4)
    for i in range(4): pt(.58+.17*i,.3-.02*i,.085,.17,'#c98a5e',e=.6,d=3)
    pt(.83,-.05,.34,.24,'#b87a50',e=.6,d=2); pt(.83,.12,.3,.05,'#9a5f3c',-6,e=.6,d=4)
    for x in(-1.7,1.02): tube([V((x,1.9,1.3)),V((x+.1,1.9,3.6))],lambda t:.05,mat('#a3122b',.6))
    bush((-2.35,1.55,2.1),.75,1.1,190,1); bush((2.25,1.55,2.1),.95,1.1,210,2); bush((2.75,1.2,1.6),.45,.65,36,3,True); bush((1.75,1.3,1.5),.5,.65,42,5,True)
    bush((-1.95,1.2,1.0),.4,.5,45,6)
    box((.42,.3,4.5),T(2.95,.95,2.25),mat('#c25a1c',.5),.03)
    bookcase(T(-3.75,.55,0)@rot(z=34))
    # string lights / spots on top
    tube([V((-6+12*i/60,1.7-.3*math.sin(i),4.1-.35*abs(math.sin(i*math.pi/15)))) for i in range(61)],lambda t:.008,mat('#111111'),nu=6)
    for i in range(0,61,3): blob((.045,.045,.055),mat('#ffd08a',.4,emit=9),T(-6+12*i/60,1.7-.3*math.sin(i),4.03-.35*abs(math.sin(i*math.pi/15))),1,n=(12,8))
def truss():
    d=mat('#15171c',.4,metal=.6)
    for z in(4.9,5.2):
        for y in(.2,.5): tube([V((-6,y,z)),V((6,y,z))],lambda t:.03,d,nu=8)
    for i in range(48): tube([V((-6+i*.25,.2,4.9 if i%2 else 5.2)),V((-5.75+i*.25,.2,5.2 if i%2 else 4.9))],lambda t:.015,d,nu=6)
    for i,x in enumerate((-2.5,-1.5,-.5,.5,1.5,2.5)):
        X=T(x,.1,4.62)@rot(x=28,z=(-x)*6); tube([X@V((0,0,.2)),X@V((0,0,-.18))],lambda t:.12+.04*t,d,nu=20)
        blob((.135,.135,.03),mat('#ffcf8c',.4,emit=7),X@T(0,0,-.29),1)
def area(loc,to,size,e,col):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=col;o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o)
    o.matrix_world=T(*loc)@(V(to)-V(loc)).to_track_quat('-Z','Y').to_matrix().to_4x4();return o
def audience(rows=6):
    random.seed(9); hs=['#2a1d1a','#3b261c','#171318','#4c2f20','#6b4228','#241c22']
    for r in range(rows):
        for i in range(9+r*0):
            x=(i-4)*.86*(1-.055*r)+(r%2)*.4+random.uniform(-.1,.1); y=-2.1-r*.72; z=.62+random.uniform(-.07,.07)-r*.02
            h=mat(random.choice(hs),.7); blob((.165,.165,.2),h,T(x,y,z),.8); 
            if random.random()<.4: blob((.19,.12,.27),h,T(x,y-.07,z-.1),.75)
            if random.random()<.2: blob((.08,.08,.08),h,T(x,y,z+.24),.9)
            blob((.3,.17,.28),mat(random.choice(['#2b2733','#23303a','#3a2430','#2a2a2e']),.9),T(x,y,z-.45),.7)
def check(eps=.012):
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); G={}
    for o in bpy.data.objects:
        t=o.get('tag','') if o.type=='MESH' else ''
        if not t: continue
        vs=[o.matrix_world@v.co for v in o.data.vertices]; b=BVHTree.FromPolygons(vs,[p.vertices[:] for p in o.data.polygons])
        lo=[min(v[i] for v in vs) for i in range(3)];hi=[max(v[i] for v in vs) for i in range(3)]
        G.setdefault(t,[]).append((vs,b,lo,hi,o))
    sh=SHO
    D=V((.613,.337,.714)).normalized()
    def inside(b,p):
        n=0;q=p
        for _ in range(40):
            h=b.ray_cast(q,D)
            if h[0] is None: break
            n+=1;q=h[0]+D*1e-5
        return n%2==1
    def ok(a,b):
        ca,pa=a.split(':');cb,pb=b.split(':')
        if ca!=cb: return True
        S={pa,pb}
        if pa==pb: return False
        if S in({'armL','armR'},{'legL','legR'}): return True
        if pa.startswith('arm') and pb in('torso','head','legL','legR','pelvis'): return True
        return False
    bad=[];ks=list(G)
    for a in ks:
        for b in ks:
            if a==b or not(ok(a,b) or (a.split(':')[0]!=b.split(':')[0] and ok(b,a)) or {a.split(':')[1],b.split(':')[1]} in({'armL','armR'},{'legL','legR'})): continue
            m=0;at=None
            for va,_,la,ha,oa in G[a]:
                for vb,tb,lb,hb,ob in G[b]:
                    if any(ha[i]<lb[i] or hb[i]<la[i] for i in range(3)): continue
                    for p in va[::(3 if len(va)<9000 else 31)]:
                        if any(p[i]<lb[i] or p[i]>hb[i] for i in range(3)): continue
                        if a in sh and b.split(':')==[a.split(':')[0],'torso'] and (p-sh[a]).length<.27: continue
                        if a in sh and b.split(':')==[a.split(':')[0],'head'] and (p-sh[a]).length<.16: continue
                        if {a.split(':')[1],b.split(':')[1]}=={'legL','legR'} and a.split(':')[0]==b.split(':')[0]:
                            c=G[a.split(':')[0]+':pelvis'][0]; 
                            if (p-sum(c[0],V())/len(c[0])).length<.27: continue
                        d=tb.find_nearest(p)[3]
                        if d and d>max(m,eps) and inside(tb,p): m=d;at=p
            if m: bad.append((round(m*100,1),a,b,tuple(round(x,2) for x in at)))
    return sorted(bad,reverse=True)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); _leaf.clear(); CACHE.clear(); SEAT.clear(); SHO.clear(); TAG[0]=None
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin('#4a5a78'); b.inputs[1].default_value=.22
def camera(loc,to,lens,roll=0,fstop=None,focus=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_width=20.25;c.sensor_height=36;c.sensor_fit='VERTICAL'
    o=bpy.data.objects.new('c',c);s=bpy.context.scene;s.collection.objects.link(o);s.camera=o
    o.matrix_world=T(*loc)@(V(to)-V(loc)).to_track_quat('-Z','Y').to_matrix().to_4x4()@rot(z=roll)
    if fstop: c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.focus_distance=(V(focus or to)-V(loc)).length
def render(path,w=540,h=960,spp=48,threads=0):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.06;s.cycles.max_bounces=4;s.cycles.sample_clamp_indirect=4;s.cycles.denoising_prefilter='FAST';s.cycles.denoising_quality=os.environ.get('DQ','HIGH');s.cycles.use_auto_tile=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=float(os.environ.get('EXPO','.62'))
    if threads: s.render.threads_mode='FIXED';s.render.threads=threads
    s.render.image_settings.file_format='PNG';s.render.filepath=path;bpy.ops.render.render(write_still=True)
