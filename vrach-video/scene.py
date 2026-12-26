"""Doctor scene in the BAZA look. World = camera space: camera at origin, looks along +Y, Z up."""
import sys,os,glob
from lib import *
Q=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'motion.npz')); q={k:Q[k] for k in Q.files}
VH=1.2; VW=VH*9/16; TZ=-.208
def up(u,v,d): return V(((u-.5)*VW*d,d,(.5-v)*VH*d))
def pp(x,y,d): return up(x/700,y/1244,d)
SK='#e2ac86'; COAT='#ece6da'; KNIT='#74452b'; HAIR='#4a3022'
def quad(a,b,c,d,mt,name='q'): return mesh(name,[a,b,c,d],[(0,1,2,3)],mt,smooth=False)
def bar(a,b,w,h,mt,bev=.004):
    d=(b-a); m=d.to_track_quat('X','Z').to_matrix().to_4x4(); return box((d.length,w,h),T((a+b)/2)@m,mt,bev)
def wood():
    m=bpy.data.materials.new('wood');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.38
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,26,1);mp.inputs['Rotation'].default_value=(0,0,.24)
    ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.2;ns.inputs['Detail'].default_value=3
    r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.36;e[0].color=lin('#9c7148');e[1].position=.64;e[1].color=lin('#c49a68')
    l.new(tc.outputs['Object'],mp.inputs[0]);l.new(mp.outputs[0],ns.inputs[0]);l.new(ns.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);return m
def room():
    wall=mat('#8fa292',.85); white=mat('#e9dfcb',.7); ceil=mat('#d8cfbc',.9); bl=mat('#8c3a40',.7); bd=mat('#c9a25a',.35,metal=.6)
    A=V((-.467,2.2,0)); Bq=V((.467,1.67,0)); d=(Bq-A).normalized(); n=V((-d.y,d.x,0)); L=(Bq-A).length
    W=M(((d.x,n.x,0,A.x),(d.y,n.y,0,A.y),(0,0,1,0),(0,0,0,1)))   # x along the wall, y away from camera
    zt=.95; wt=.85
    box((6,.05,1.6),W@T(0,.2,-.8+.03),wall,0); box((3,.3,3),W@T(-1.5,.12,0),wall,.01)   # sill wall, left pillar
    box((.5,.5,3.2),W@T(L+.27,-.05,0),wall,.01)
    box((6,.3,.12),W@T(0,.12,wt+.07),wall,.005); box((6,6,.05),W@T(0,-2.4,zt+.02),ceil,0)
    box((6,.10,.05),W@T(0,-.5,zt-.02),white,.01); box((6,.05,.035),W@T(0,-.05,zt-.02),white,.008)
    # window: frames, blinds
    gl=mat('#ffe2b4',.5,emit=2.2); box((L,.01,.9),W@T(L/2,.17,wt/2),gl,0)
    for x,w in((.02,.04),(L*.655,.075),(L-.015,.04)): box((w,.07,wt),W@T(x,.08,wt/2),white,.008)
    for z in(.02,wt-.015): box((L,.07,.04),W@T(L/2,.08,z),white,.008)
    for x0,x1 in((.045,L*.655-.04),(L*.655+.045,L-.04)):
        nn=40
        for i in range(nn): box((x1-x0,.004,.0225),W@T((x0+x1)/2,.05,.05+i*(wt-.09)/nn)@rot(x=-24),bl,0)
        for f in(.16,.5,.84): box((.006,.004,wt-.07),W@T(x0+(x1-x0)*f,.032,wt/2),bd,0)
        box((x1-x0,.03,.03),W@T((x0+x1)/2,.05,wt-.045),mat('#6d2a31',.6),.006)
    box((L+.1,.22,.03),W@T(L/2,-.02,-.005),white,.008)
    # plant on the sill
    pc=pp(557,560,1.66); blob((.05,.05,.05),mat('#7d2430',.5),T(pc+V((0,0,-.035))),.6)
    random.seed(3)
    for i in range(60):
        a=random.uniform(0,360); leaf(T(pc+V((0,0,.012)))@rot(z=a)@rot(x=random.uniform(25,85)),random.uniform(.06,.10),.2,mat(random.choice(['#2f6b42','#3f8250','#24573a']),.5))
    # chair arm, table
    tube([pp(-160,985,.85),pp(-40,975,.85),pp(52,958,.85)],lambda t:.017,mat('#22201f',.45))
    e0,e1=V((-.156,.472,TZ)),V((.127,.38,TZ)); d2=(e1-e0).normalized(); n2=V((-d2.y,d2.x,0)); c=e0.lerp(e1,.5)
    X=M(((d2.x,n2.x,0,c.x),(d2.y,n2.y,0,c.y),(0,0,1,TZ),(0,0,0,1)))
    box((2,.8,.03),X@T(0,-.4,-.015),wood(),.004)
def ring(t):
    TH=.36; wd=.150+.012*math.sin(math.pi*t); dp=.088+.014*math.sin(math.pi*t)
    if t>.74: s=(t-.74)/.26; f=math.sqrt(max(1-(s*.95)**2.1,0)); wd*=.30+.70*f; dp*=.55+.45*f
    return wd,dp,t*TH-.33
def surf(x,t,g=0):
    wd,dp,z=ring(t); wd+=g;dp+=g; u=min(abs(x)/wd,.999); return V((x,-dp*(1-u**(2/.8))**(.8/2),z))
def torso():
    """Built around origin = middle of the shoulders."""
    n,nu=40,120; kn=mat(KNIT,.9,sheen=.3); ct=mat(COAT,.8,sheen=.15)
    def sh(g,mt,mask=None):
        vs=[];ks=[]
        for j in range(n+1):
            t=j/n; wd,dp,z=ring(t)
            for i in range(nu):
                a=2*math.pi*i/nu; x=(wd+g)*sp(math.cos(a),.8); y=(dp+g)*sp(math.sin(a),.8); vs.append((x,y,z+g*.6*(t>.8))); ks.append(mask is None or mask(x,y,t))
        return mesh('torso',vs,[f for f in gridfaces(nu,n+1) if all(ks[k] for k in f)],mt)
    opn=lambda t:float(np.interp(t,[0,.25,.5,.75,.92,1],[.085,.066,.047,.049,.062,.065]))
    sh(0,kn); o=sh(.010,ct,lambda x,y,t:not(y<0 and abs(x)<opn(t))); md=o.modifiers.new('s','SOLIDIFY');md.thickness=.010;md.offset=0
    for s in(-1,1):
        tube([surf(s*(opn(t)+.002),t,.011) for t in np.linspace(.02,.95,30)],lambda t:.0065,ct,nu=10)
        # lapel: a thick flap lying on the coat
        rows=[]; 
        for t in np.linspace(.40,.93,18):
            k=(t-.40)/.53; w=.054*min(k*1.5,1)*(1 if k<.86 else .72)+.002; rows.append([surf(s*(opn(t)-.003+w*j/7),t,.021-.004*(j/7)) for j in range(8)])
        vs=[p for r in rows for p in r]; o=mesh('lapel',vs,[(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(17) for j in range(7)],ct)
        md=o.modifiers.new('s','SOLIDIFY');md.thickness=.007;md.offset=0; md=o.modifiers.new('b','BEVEL');md.width=.002;md.segments=2
        # collar wing
        tube(bez([V((s*.070,.050,.050)),V((s*.092,-.005,.044)),V((s*.084,-.062,.020)),V((s*.064,-.092,-.006))],8),lambda t:.017-.005*t,ct)
    tube([V((.075*math.cos(a),.045+.03*math.sin(a),.05)) for a in np.linspace(0,math.pi,12)],lambda t:.018,ct)
    blob((.008,.004,.008),mat('#cbbf9f',.35),T(surf(.066,.36,.02)),1)
    # pocket with a pen
    P=T(surf(-.105,.36,.016))@rot(z=-30); box((.058,.006,.062),P,ct,.003); box((.060,.008,.010),P@T(0,-.001,.031),ct,.003)
    tube([P@V((.008,-.004,.0)),P@V((.006,-.004,.052))],lambda t:.0035,mat('#3a2f8f',.4),nu=10)
HS=.43
def head():
    sk=mat(SK,.5); hm=mat(HAIR,.45); vs=headpt(); n1=vs/np.array([HX,HY,HZ]); face=vs.copy(); face[:,0]*=1+.03*n1[:,2]
    mesh('head',face,gridfaces(400,268),sk)
    for s in(-1,1):
        em=T(s*(HX+.010),.03,-.03)@rot(z=s*-15); blob((.026,.044,.060),sk,em,.95); blob((.008,.022,.036),mat('#b06f52',.6),em@T(s*.022,-.008,0),1)
    u,f,v=n1[:,0],-n1[:,1],n1[:,2]; a=np.arctan2(u,f); b=np.abs(a)
    # side-parted hair swept towards the character's right (screen left)
    hl=np.interp(b,[0,.72,.98,1.25,1.65,2.1,3.2],[.56,.54,.22,-.05,-.02,-.5,-.65])+.10*np.sin(a*1.4+.5)*(b<.95)
    m=ss(0,.12,v-hl); top=ss(.35,.9,v)
    ph=.10*np.sin(u*9+f*5+v*4)*top+.05*np.sin(u*22+f*9)*top
    th=(.042*(.5+.5*ss(-.1,.4,v))+.035*top*(1-.35*u)+.030*top*ss(.2,.9,f))*(1+ph); shell(face,m,th,hm,T(0))
fr=lambda x,z:-HY*(1-abs(x/HX)**3.2)**(1/3.2)*min(1,(1-abs(z/HZ)**3.2)**(1/3.2))
def eyesmouth(i,hm):
    sk=mat(SK,.5); fc=q['face'][i]; gx,gy=q['gx'][i],q['gy'][i]; bwm=mat('#3d271b',.7); dk=mat('#2a0f10',.5)
    for s in(-1,1):
        lid=float(q['lid'][i,0 if s<0 else 1]); ez=.05; ex=s*.095; E_=hm@T(ex,fr(ex,ez)+.004,ez)@rot(z=s*14)
        blob((.056,.016,.042),mat('#f3f0ea',.25),E_,.35)
        I=E_@T(float(np.clip(gx*.045,-.028,.028)),-.0135,float(np.clip(gy*.024-.002,-.017,.014)))
        blob((.0245,.006,.0275),mat('#6f5a3a',.3),I,1); blob((.013,.004,.0145),mat('#0c0b0c',.2),I@T(0,-.0045,0),1); blob((.0045,.003,.005),mat('#ffffff',.2,emit=.6),I@T(.008,-.0075,.009),1)
        lh=max(.084*lid,.004); vs=superell(.062,.0245,1,.35,.35,32,20); vs[:,2]*=lh/2; mesh('lid',vs,gridfaces(32,20),sk,mw=E_@T(0,0,.047-lh/2))
        tube([E_@V((x,-.0235+.008*(abs(x)/.058)**4,.047-lh)) for x in np.linspace(-.057,.057,14)],lambda t:.0042,mat('#5a3527',.6),nu=8)
        br=fc[5]*.03-fc[4]*.03+(.012 if gy>-.05 else 0)
        tube(bez([E_@V((s*(-.054+.027*k),-.016+(.004*k if k>2 else 0),.074+.010*math.sin(k/4*math.pi)+br-(.012*fc[4] if k<2 else 0))) for k in range(5)],5),lambda t:.0076*(1.1-.5*t),bwm,nu=10)
    mz=-.44*HZ; sh=float(np.clip(fc[2]*.05,-.03,.03)); cr=float(np.clip(fc[1]*.03-fc[0]*.028,-.026,.026)); jo=float(fc[3])
    X=lambda x,z:hm@V((x+sh,fr(x+sh,mz+z)-.002,mz+z))
    if jo<.045: tube(bez([X(-.055,cr),X(-.028,cr*.25),X(0,-.0),X(.028,cr*.25),X(.055,cr*1.1)],8),lambda t:.0066,dk,nu=10)
    else:
        g=min(jo*.16,.035); pts=[(.05*sp(math.cos(a),.7),g*sp(math.sin(a),.8)) for a in np.linspace(0,2*math.pi,28,endpoint=False)]
        mesh('mouth',[X(x,z) for x,z in pts]+[X(0,0)],[(k,(k+1)%28,28) for k in range(28)],dk,smooth=False)
def hand3(lm,d,clamp,push=None,el=None):
    """21 landmarks -> one clay-like hand"""
    p=[up(l[0],l[1],d+l[2]*VW*d*.75) for l in lm]
    if push: p=[up(l[0],l[1],min(x.y,push)) for l,x in zip(lm,p)]
    S=np.mean([(p[5]-p[0]).length,(p[17]-p[0]).length,(p[9]-p[0]).length]); r=.125*S
    if clamp: p=[V((x.x,x.y,max(x.z,TZ+r*.9))) for x in p]
    vs=[];fs=[]
    def add(path,rad):
        nonlocal vs,fs
        o=tube(path,rad,mat(SK,.5),nu=12); k=len(vs); vs+=[tuple(v.co) for v in o.data.vertices]; fs+=[tuple(k+j for j in f.vertices) for f in o.data.polygons]
        fs+=[tuple(range(k+11,k-1,-1)),tuple(range(len(vs)-12,len(vs)))]; bpy.data.objects.remove(o)
    for a in(1,5,9,13,17): add([p[0],p[0].lerp(p[a],.5),p[a]],lambda t:(.14+.05*min(t*1.6,1))*S)
    if el:
        w=(el-p[0]).normalized(); add([p[0]-w*.01,p[0]+w*.03,p[0]+w*.06],lambda t:.145*S)
    for a,b in((5,9),(9,13),(13,17),(1,5)): add([p[a],p[a].lerp(p[b],.5),p[b]],lambda t:.165*S)
    for a in(1,5,9,13,17): add(bez([p[a],p[a+1],p[a+2],p[a+3]],5),lambda t:(1.28-.24*t)*r*(1.08 if a==1 else 1 if a!=17 else .9))
    o=mesh('hand',vs,fs,mat(SK,.5)); md=o.modifiers.new('r','REMESH');md.mode='VOXEL';md.voxel_size=.0021;md.use_smooth_shade=True
    md=o.modifiers.new('s','SMOOTH');md.factor=.5;md.iterations=5
    return p,S
def pen(i):
    b1=mat('#5f78b8',.35);b2=mat('#2c2a9c',.35);cl=mat('#e8ecef',.15);w=mat('#efe9dc',.5); r=.0098
    if i<167:
        c=up(*q['cap'][i],.418); b=up(*q['body'][i],.418); e=b+V((.10,0,-.002)); ax=(e-b).normalized(); hl=up(*q['rh'][i][8][:2],.418); dr=(c-hl).normalized() if (c-hl).length>.02 else ax; dr=(dr+ax*2).normalized()
        tube([c-dr*.14,c],lambda t:r*1.08,b1); tube([c-dr*.12+V((0,-r*1.2,r*.3)),c-dr*.03+V((0,-r*1.2,r*.3))],lambda t:.0022,b1)
        tube([b,e],lambda t:r,b1); tube([b+ax*.001,b+ax*.007],lambda t:r*1.05,w); tube([b+ax*.010,b+ax*.055],lambda t:r*1.03,b2)
        for z in(-.0025,.0025): tube([b+ax*.014+V((0,-r*1.02,z)),b+ax*.050+V((0,-r*1.02,z))],lambda t:.0008,w,nu=6)
        if (b-c).length>.004:
            tube([c-ax*.004,b],lambda t:r*.72,cl); 
            for k in range(int((b-c).length/.005)): 
                x=c.lerp(b,(k+.5)*.005/(b-c).length); tube([x,x+ax*.0012],lambda t:r*.78,mat('#9fb0c4',.3),cap=False)
        return
    if i>390: return
    air=lambda uv:TZ/((.5-uv[1])*VH) if uv[1]>.55 else 9
    k=float(np.clip((i-167)/19,0,1)); dep=lambda uv:min(.415,(1-k)*.415+k*(min(air(uv),.415)*.955))
    c,t=up(*q['cap'][i],dep(q['cap'][i])),up(*q['tip'][i],dep(q['tip'][i])); ax=(t-c).normalized()
    tube([c-ax*.09,c],lambda x:r*1.08,b1); tube([c,c+ax*.006],lambda x:r*1.12,b2); tube([c+ax*.006,t-ax*.012],lambda x:r,b1); tube([t-ax*.014,t-ax*.009],lambda x:r*1.03,w); tube([t-ax*.008,t],lambda x:r*.95,b2)
def fast():
    c=bpy.context.scene.cycles; c.use_light_tree=False; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=0; c.transparent_max_bounces=1; c.caustics_reflective=c.caustics_refractive=False
def setup():
    reset(); room(); base=set(bpy.data.objects)
    torso(); tr=[o for o in bpy.data.objects if o not in base]; bpy.context.view_layer.update(); b2=set(bpy.data.objects)
    head(); hd=[o for o in bpy.data.objects if o not in b2]; bpy.context.view_layer.update()
    for o in tr+hd: o['m0']=[x for r in o.matrix_world for x in r]
    bpy.context.scene.view_settings.exposure=.6; camera((0,0,0),(0,1,0),50); c=bpy.context.scene.camera.data; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.sensor_width=20.25; c.lens=36/VH; c.clip_start=.01
    c.dof.use_dof=True; c.dof.focus_distance=.50; c.dof.aperture_fstop=9
    area((-.75,-.1,.75),(0,.6,0),.5,9,(1,.86,.68)); area((.9,.1,.25),(0,.6,-.05),.6,3.2,(.72,.85,1)); area((.30,1.35,.8),(0,.6,.1),.4,9,(1,.72,.46)); area((-.2,.9,.92),(.1,1.9,.4),.7,9,(1,.88,.72))
    w=bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value=lin('#9a9284'); w.inputs[1].default_value=.35
    return tr,hd,set(bpy.data.objects)
def m0(o): v=list(o['m0']); return M([v[0:4],v[4:8],v[8:12],v[12:16]])
def frame(i,st):
    tr,hd,keep=st
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):
        if me.users==0: bpy.data.meshes.remove(me)
    p=q['pose'][i]; ls,rs=up(*p[0],.665),up(*p[1],.665); mid=(ls+rs)/2+V((0,0,-.005)); roll=math.atan2(ls.z-rs.z,ls.x-rs.x)*.8
    TM=T(mid)@rot(y=-math.degrees(roll))
    for o in tr: o.matrix_world=TM@m0(o)
    R3=M(q['R'][i].tolist()).to_4x4(); d=.515*float(np.clip(q['tz'][i],.9,1.1))
    HM=T(up(*q['eyes'][i],d))@R3@M.Scale(HS,4)@T(0,HY,-.05)
    for o in hd: o.matrix_world=HM@m0(o)
    eyesmouth(i,HM); kn=mat(KNIT,.9,sheen=.3); ct=mat(COAT,.8,sheen=.15)
    nb=TM@V((0,.0,.015)); nt=HM@V((0,.05,-HZ*.75)); tube([nb,nb.lerp(nt,.5),nt],lambda t:.060-.004*t,kn); 
    c0=nb.lerp(nt,.35); tube([c0+V((.060*math.cos(a),.060*math.sin(a),0)) for a in np.linspace(0,2*math.pi,49)],lambda t:.011,kn,cap=False)
    late=float(np.clip((i-396)/14,0,1)); late=late*late*(3-2*late); up_=float(np.clip((i-405)/18,0,1))
    eL=up(float(np.clip(p[2][0],.98,1.08))*(1-late)+.93*late,.80*(1-late)+.865*late,.47); eR=up(min(p[3][0],.02)-.04*(1-up_),p[3][1],.50)
    LP,_=hand3(q['lh'][i],.400,True,el=eL); RP,_=hand3(q['rh'][i],.405+.035*up_,up_<.5,push=.452 if up_>.5 else None,el=eR)
    # left arm (screen right)
    sh=TM@V((.142,.0,-.035)); el=eL; wr=LP[0]; fd=(wr-LP[9]).normalized(); cu=wr+(el-wr).normalized()*.022
    if late>.5: cu.z=max(cu.z,TZ+.036); el.z=max(el.z,TZ+.05)
    P_=bez([sh,sh.lerp(el,.5)+V((.02,0,.0)),el,el.lerp(cu,.5),cu],10); tube(P_,lambda t:.056-.017*t,ct,nu=28); tube([P_[-6],P_[-1]+(wr-cu)*.25],lambda t:.030,kn)
    # right arm (screen left)
    sh=TM@V((-.142,.0,-.035)); el=eR; wr=RP[0]; cu=wr+(el-wr).normalized()*.03
    P_=bez([sh,sh.lerp(el,.5)+V((-.015,0,0)),el,el.lerp(cu,.5),cu],10); n=24 if up_>.5 else 32
    tube(P_[:n],lambda t:.056-.012*t,ct,nu=28); tube(P_[n-3:],lambda t:.036-.004*t,kn)
    pen(i)
def go(out,w,h,spp,threads,frames):
    st=setup(); fast(); os.makedirs(out,exist_ok=True)
    for i in frames:
        f=f'{out}/{i:04d}.png'
        try: os.close(os.open(f+'.lock',os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        frame(i,st); render(f,w,h,spp,threads); print('done',i,flush=True)
if __name__=='__main__':
    a=sys.argv; fr_=[int(x) for x in a[6].split(',')] if ',' in a[6] or a[6].isdigit() else list(range(*map(int,a[6].split(':'))))
    go(a[1],int(a[2]),int(a[2])*16//9,int(a[3]),int(a[4]),fr_[int(a[5])::1])
