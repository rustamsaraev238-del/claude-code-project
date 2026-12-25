# usage: anim.py ware|space outdir pct samples threads step
import sys,os,math,random
S=os.path.dirname(os.path.abspath(__file__));exec(open(S+'/parts.py').read().replace("return fin(o,m)\ndef cyl","return fin(o,m,bool(b))\ndef cyl").replace("(0,0,-.05),(9,9,.1)","(0,-3,-.05),(13,16,.1)").replace("(i*.6,0,.001),(.012,9,.004)","(i*.6,-3,.001),(.012,16,.004)"))
from mathutils import Matrix as X,Euler
import numpy as np
MODE,OUT,PCT,SPP,TH,STEP=sys.argv[1],sys.argv[2],*map(int,(sys.argv[3],sys.argv[4],1,sys.argv[5]));os.makedirs(OUT,exist_ok=True)
A,TT_,W0,E=54,60,216,150
W=TT_+W0
CUT=[('t',0,60),('p',0,42),('r',0,22),('p',1,38),('r',1,22),('p',2,38),('d',0,54)]
def marks():return set(bpy.data.objects)
def empty():o=bpy.data.objects.new('e',None);C.collection.objects.link(o);return o
def group(old,parent=None):
    e=empty()
    for o in set(bpy.data.objects)-old-{e}:
        if o.parent is None:o.parent=e
    if parent:e.parent=parent
    return e
def merge(old):
    obs=[o for o in bpy.data.objects if o not in old];bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    C.view_layer.objects.active=obs[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join();return C.object
def ss(x):x=min(1,max(0,x));return x*x*(3-2*x)
def K(t,*ks):
    if t<=ks[0][0]:v=ks[0][1];return V(v) if isinstance(v,tuple) else v
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:
            u=ss((t-a)/(b-a));return V(x).lerp(V(y),u) if isinstance(x,tuple) else x+(y-x)*u
    v=ks[-1][1];return V(v) if isinstance(v,tuple) else v
def piv(p,rot=(0,0,0),sc=(1,1,1),off=(0,0,0)):
    p=V(p);return X.Translation(p+V(off))@Euler(rot).to_matrix().to_4x4()@X.Diagonal((*sc,1))@X.Translation(-p)
def setp(o,ps):
    sp=o.data.splines[0]
    if sp.type=='POLY':
        for q,(x,z) in zip(sp.points,ps):q.co=(x,z,0,1)
    else:
        for q,p in zip(sp.bezier_points,ps):q.co=p
HZ=2.03;hy=-.03;F=hy-.33
class Man:
    def __init__(m):
        M['glove']=mat('glove','F2B52E',.7);M['bag']=mat('bag','B97F62',.6);M['blush']=mat('blush','E0856A',.6)
        m.root=empty();z=marks()
        m.legs={}
        for s in(-1,1):
            z=marks();tube([(s*.17,0,.85),(s*.18,0,.45),(s*.19,0,.1)],[.155,.14,.135],'navy');sup((s*.2,-.07,.08),(.14,.23,.09),'blk',.7);m.legs[s]=group(z,m.root)
        z=marks();sup((0,0,1.15),(.37,.235,.46),'red',.62,-.06)
        box((0,0,.79),(.66,.45,.09),'blk',.03);box((0,-.235,.79),(.1,.03,.075),'steel',.012);box((0,-.243,1.42),(.075,.02,.24),'white',.008)
        for q in(1.36,1.44):cyl((0,-.257,q),.013,.01,'navy',(math.pi/2,0,0),.002)
        for s in(-1,1):box((s*.085,-.245,1.535),(.17,.03,.07),'white',.012,(0,s*.45,0));ball((s*.32,0,1.455),(.14,.14,.135),'red')
        box((.2,-.245,1.33),(.17,.02,.06),'blk',.006);box((.2,-.257,1.33),(.12,.006,.012),'white',0)
        m.arms={}
        for s in(-1,1):
            a={};p=[(0,0,0),(0,0,1),(0,0,2)];a['s']=tube(p,[.135,.13,.128],'red');a['c']=tube(p[:2],[.137,.137],'white');a['f']=tube(p+[(0,0,3)],[.095,.092,.082,.062],'skin');m.arms[s]=a
        m.body=group(z,m.root)
        for s in(-1,1):
            z=marks();ball((0,0,0),(.088,.068,.09),'glove')
            for d in((-.075,-.075,.03),(-.08,-.075,-.005),(-.08,-.07,-.04)):
                d=V((d[0]*s,d[1],d[2]));tube([d*.2,d*.75,d*1.12],[.036,.034,.028],'glove');ball(d*1.12,.0285,'glove')
            t=V((0,.01,.12));tube([V((0,0,0)),t*.7,t],[.04,.037,.031],'glove');ball(t,.0315,'glove');m.arms[s]['fist']=group(z,m.body)
            z=marks();ball((0,0,.02),(.085,.05,.092),'glove')
            for x,h in((-.05,.17),(0,.19),(.05,.17)):tube([(x*.8,0,.06),(x*1.2,-.01,.12),(x*1.45,-.02,h)],[.036,.035,.03],'glove');ball((x*1.45,-.02,h),.0305,'glove')
            tube([(-s*.05,0,.0),(-s*.1,-.01,.05),(-s*.125,-.02,.09)],[.038,.036,.03],'glove');ball((-s*.125,-.02,.09),.0305,'glove');m.arms[s]['open']=group(z,m.body)
        z=marks();sup((0,hy,HZ),(.45,.33,.5),'skin',.5,.03)
        for s in(-1,1):ball((s*.45,hy+.02,HZ-.02),(.06,.07,.1),'skin')
        hf=lambda x,y,q:(x,y,q+(.02*math.sin(x*22)+.012*math.sin(x*41) if q<0 else .025*math.sin(x*9+y*8)))
        sup((0,hy+.05,HZ+.36),(.475,.36,.2),'hair',.5,0,hf);sup((0,hy+.15,HZ+.12),(.475,.24,.32),'hair',.5)
        sup((.02,hy,HZ+.5),(.46,.37,.13),'hair',.6,.12,lambda x,y,q:(x,y,q+.03*math.sin(x*7+1)+.012*math.sin(x*30)))
        m.eye={}
        for s in(-1,1):
            ex=s*.185;ez=HZ+.09;poly(rr(ex,ez,.128,.1,.04),F,.012,'blk');poly(rr(ex,ez,.119,.09,.036),F-.008,.012,'white')
            z2=marks();f=(math.pi/2,0,0);cyl((ex,F-.024,ez),.064,.012,'iris',f,.003);cyl((ex,F-.031,ez),.034,.012,'blk',f,.003);cyl((ex-.024,F-.039,ez+.026),.013,.006,'white',f,.001)
            m.eye[s]=dict(p=group(z2),lid=poly(rr(ex,ez,.134,.03,.02),F-.034,.014,'skin'),b=tube([(0,0,0),(1,0,0),(2,0,0)],[.012,.019,.012],'hair'))
        ball((0,F-.02,HZ-.045),(.05,.05,.042),'skin')
        pp=[(math.cos(i),math.sin(i)) for i in range(40)]
        m.mo=poly(pp,F-.002,.01,'mouth');m.te=poly(pp+pp[:2],F-.01,.008,'white');m.to=poly(pp[:13],F-.009,.008,'tongue')
        M['drop']=mat('drop','7CC8F0',.1);m.drop=sup((0,0,0),(.034,.024,.055),'drop',1,-.5);m.drop2=sup((0,0,0),(.03,.022,.05),'drop',1,-.5)
        for s in(-1,1):
            tube([(s*.185-.085,F-.012,HZ-.045),(s*.185,F-.018,HZ-.068),(s*.185+.085,F-.012,HZ-.045)],[.007,.013,.007],'bag');ball((s*.31,F+.012,HZ-.13),(.07,.02,.045),'blush')
        for a,q in((-.25,.16),(-.08,.2),(.12,.15),(.28,.19)):tube([(a,hy,HZ+.56),(a+.03,hy-.02,HZ+.56+q*.6),(a+.1,hy-.03,HZ+.56+q)],[.05,.035,.006],'hair')
        m.head=group(z,m.body)
        for s in(-1,1):m.eye[s]['p'].parent=m.head
    def pose(m,root=None,sq=0,lean=(0,0,0),head=(0,0,0),look=(0,0),lid=(.25,.25),brow=(0,0),mouth=(.5,.6,1),L=((-.38,-.26,.9),(0,0,0),0),R=((.38,-.26,.9),(0,0,0),0),pL=(-1,.15,-.3),pR=(1,.15,-.3),drop=None,world=False,legs=(0,0)):
        for i,s in enumerate((-1,1)):m.legs[s].matrix_basis=piv((0,0,.85),(legs[i],0,0),off=(0,0,.1*abs(math.sin(legs[i]))))
        m.root.matrix_basis=root or X()
        m.body.matrix_basis=piv((0,0,.75),lean,(1-sq*.5,1-sq*.5,1+sq))
        m.head.matrix_basis=piv((0,0,1.55),head,(1-sq*.3,1-sq*.3,1+sq*.6))
        for s,(ha,ro,op),po in((-1,L,pL),(1,R,pR)):
            sh=V((s*.33,0,1.47));ha=V(ha)
            if world:ha=(m.root.matrix_basis@m.body.matrix_basis).inverted()@ha
            a,b=.47,.44;d=ha-sh;D=min(d.length,(a+b)*.985);n=d.normalized();ha=sh+n*D
            x=(a*a-b*b+D*D)/(2*D);h=math.sqrt(max(0,a*a-x*x));q=V(po);q=(q-n*q.dot(n)).normalized();el=sh+n*x+q*h;A=m.arms[s]
            c=sh.lerp(el,.62);u=(c-sh).normalized();setp(A['s'],[sh,sh.lerp(el,.35),c]);setp(A['c'],[c-u*.03,c+u*.012]);setp(A['f'],[c-u*.05,el,el.lerp(ha,.5),ha])
            for k,v in(('fist',0),('open',1)):
                e=A[k];e.matrix_basis=X.Translation(ha)@Euler(ro).to_matrix().to_4x4()
                for o in e.children:o.hide_render=(op!=v)
        for i,s in enumerate((-1,1)):
            e=m.eye[s];ex=s*.185;ez=HZ+.09;e['p'].matrix_basis=X.Translation((look[0]*.045,0,look[1]*.03))
            hh=.012+.098*min(1,max(0,lid[i]));setp(e['lid'],rr(ex,ez+.108-hh,.135,hh,min(.02,hh*.9)))
            dz=brow[i];tl=.02*s;setp(e['b'],[(ex-.1,F-.014,ez+.15+dz*.07-tl*(dz<0)),(ex,F-.024,ez+.18+dz*.08),(ex+.1,F-.014,ez+.15+dz*.07+tl*(dz<0))])
        o,sm,w=mouth;o=max(.07,o);W=.16*w;ar=max(0,-sm)*.07*min(1,o*1.6)
        tp=[(-W+2*W*i/20,HZ-.17+sm*.045*(((i-10)/10)**2)-.015+ar*(1-((i-10)/10)**2)) for i in range(21)];bt=[(W-2*W*i/20,HZ-.185+sm*.045*(((i-10)/10)**2)-(.15*o-ar*1.1)*(1-abs((i-10)/10)**2.4)-.004) for i in range(1,20)]
        setp(m.mo,tp+bt);k=min(1,o*2)*.034;setp(m.te,[(x*.84,z-.005) for x,z in tp]+[(-x*.84,z-.005-k) for x,z in tp])
        setp(m.to,[(.5*W*math.cos(a/12*math.pi),HZ-.185-.143*o+.05*o*math.sin(a/12*math.pi)) for a in range(13)])
        m.te.hide_render=o<.22;m.to.hide_render=o<.4
        m.drop.hide_render=m.drop2.hide_render=drop is None
        if drop is not None:m.drop.location=(.36,F-.005,HZ+.3-.5*(drop%1));m.drop2.location=(-.35,F-.005,HZ+.32-.5*((drop+.45)%1))
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background']
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.collection.objects.link(cam);sc.camera=cam
def aim(l,t,roll=0):
    cam.location=l;cam.rotation_euler=((V(t)-V(l)).to_track_quat('-Z','Y').to_matrix()@Euler((0,0,roll)).to_matrix()).to_euler()
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SPP;cy.use_denoising=True;cy.max_bounces=4;cy.sample_clamp_indirect=3;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05
r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=TH;r.resolution_x=720;r.resolution_y=1280;r.resolution_percentage=PCT;sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG'
blink=lambda t,*c:max([0]+[1-abs(t-k)/3 for k in c])

def poster(path,c,W,em,hv=None):
    im=bpy.data.images.load(path);w,h=im.size;bpy.ops.mesh.primitive_plane_add(size=1,location=c,rotation=(math.pi/2,0,0));o=C.object;o.scale=(W,W*h/w,1)
    m=bpy.data.materials.new('ps');m.use_nodes=True;nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.5
    nt.links.new(t.outputs['Alpha'],p.inputs['Alpha'])
    if em:nt.links.new(t.outputs['Color'],p.inputs['Emission Color']);p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Emission Strength'].default_value=em
    else:nt.links.new(t.outputs['Color'],p.inputs['Base Color'])
    o.data.materials.append(m);return o
def carton(w=.74,d=.7,h=.76):
    z=marks();box((0,0,h/2),(w,d,h),'card',.012);box((0,-d/2-.002,h/2),(.1,.006,h*.99),'yel',0);box((0,0,h+.002),(.1,d,.006),'yel',0);box((w*.29,-d/2-.002,h*.27),(w*.24,.006,h*.2),'white',0);return merge(z)
if MODE=='door':
    M['door']=mat('door','F7F6F2',.35);M['base']=mat('base','8A6A4A',.6)
    box((-2.55,.1,3.5),(4,.2,7.4),'wall',0);box((2.55,.1,3.5),(4,.2,7.4),'wall',0);box((0,.1,4.7),(1.1,.2,5),'wall',0)
    box((0,0,-.05),(9,9,.1),'floor',0)
    for i in range(-6,7):box((i*.6,0,.001),(.012,9,.004),'wood',0)
    for s in(-1,1):box((s*2.62,-.02,.07),(4,.04,.14),'white',.01);box((s*.585,-.02,1.09),(.11,.07,2.2),'white',.015)
    box((0,-.03,2.205),(1.3,.085,.13),'white',.015)
    z=marks();box((.535,.05,1.07),(1.05,.07,2.12),'door',.012)
    for q,h in((.42,.5),):box((.535,.012,q),(.8,.012,h),'door',.01)
    box((.95,.0,1.0),(.05,.02,.2),'steel',.01);tube([(.95,-.0,1.03),(.95,-.07,1.03),(.8,-.075,1.03)],[.014]*3,'steel')
    box((.525,.004,1.5),(.94,.012,.52),'white',.012);poster(S+'/plate.png',(.525,-.004,1.5),.92,0);hinge=group(z)
    # glimpse of the warehouse behind the door
    box((0,3.4,2),(6,.1,4.4),'wall',0);rack0=marks()
    for q in(.5,1.35,2.2):box((0,2.7,q),(3,.6,.1),'org',.01)
    for x,q,w,h in((-.45,.55,.6,.5),(.3,.55,.6,.62),(-.3,1.4,.7,.5),(.45,1.4,.5,.4)):box((x,2.65,q+h/2),(w,.5,h),'card',.015);box((x,2.395,q+h/2),(.07,.006,h),'yel',0)
    area((-1.8,-3.2,3.4),(0,0,1.4),95,1.4,(1,.9,.76));area((2.6,-3,2),(0,0,1.4),32,2.5,(.8,.9,1));area((0,1.2,3.3),(0,2.6,1),70,1,(1,.85,.62))
    bg.inputs[0].default_value=(1,.92,.82,1);bg.inputs[1].default_value=.3;cd.lens=38;frames=list(range(A))
    def pose(f):
        k=sum(math.exp(-(f-a)*.35)*math.sin((f-a)*1.9) for a in(10,17) if f>=a);op=K(f,(26,0),(44,1.5))
        hinge.matrix_basis=X.Translation((-.53+.006*k,0,0))@Euler((0,0,.022*k+op)).to_matrix().to_4x4()
        u=f/(A-1);g=.45*u+.55*u**2.6;y=-6.6+7.3*g;aim((.35*(1-ss(u*1.3)),y,1.75-.1*u),(0,max(0,y+2.5) if y>-2.5 else 0,1.6))

FONT=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
CODES=['GW4B15','HFC4GA3.3D','SQRE4T15C','SQR481F','GW4C20B','GW4C20','SQRE4T15B','SQR481FC','LFB479Q','JL473ZQ','GW4C20A']
BOXES=['VT2i','VT3+','VT2','LIFAN MYWAY','JAC J7\nVT3S','CHERY TIGGO\nCVT25','CHERY TIGGO\nQR019CHA']
def label(t,m,sz=.2):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.font=FONT;c.size=sz;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.003;o=bpy.data.objects.new('t',c);C.collection.objects.link(o);c.materials.append(M[m]);return o
if MODE=='ware':
    build_room()
    for x0,x1 in((-3.4,-1.63),(1.98,3.8)):
        rack(x0,x1)
        for j,q in enumerate((.62,1.57,2.52)):crate(x0+.5,q,.6,.5);(gbox(x1-.55,1.55,q,1) if j==1 else crate(x1-.5,q,.62,.42))
    engs=[]
    for c in('F6574A','3578D8','F2B52E'):
        z=marks();sv=M['red'];M['red']=mat('v',c,.4);engine(0,0,0);engs.append(merge(z));M['red']=sv
    car=carton(.96,.96,1.04);tags=[]
    for t in('SQR481FC','VT3S','GW4C20A'):
        z=marks();box((0,0,0),(.86,.24,.006),'white',0);label(t,'blk',.15 if len(t)<9 else .128).location=(0,0,.006);tags.append(merge(z))
    TAG=X.Translation((0,-.487,.64))@Euler((math.pi/2,0,0)).to_matrix().to_4x4()
    KE=1.3;TOP=.15;ES=X.Diagonal((KE,KE,KE,1))
    def pallet(x,y,r_=0):
        z=marks()
        for i in range(5):box((-.42+i*.21,0,.13),(.17,1.0,.04),'wood',.008)
        for u in(-.42,0,.42):box((u,0,.055),(.11,1.0,.11),'wood',.008)
        o=merge(z);o.matrix_basis=X.Translation((x,y,0))@Euler((0,0,r_)).to_matrix().to_4x4();return o
    def put(d,x,y,r_=0,k=1.3):o=bpy.data.objects.new('pe',d);C.collection.objects.link(o);o.matrix_basis=X.Translation((x,y,TOP))@Euler((0,0,r_)).to_matrix().to_4x4()@X.Diagonal((k,k,k,1));return o
    z=marks();gbox(-.08,0,0,2.2);gbd=merge(z);gbd.rotation_euler=(0,0,0)
    # bubble wrap: the roll he fetches and the film around the gearbox
    M['bub']=mat('bub','CFE6F2',.12);M['core']=mat('core','A9784A',.8);fm=mat('film','D8EEF8',.08);fm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.42;M['film']=fm
    z=marks();ry_=(0,math.pi/2,0);cyl((0,0,0),.25,1.0,'bub',ry_,.03);cyl((0,0,0),.09,1.03,'core',ry_,.005)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=.034,subdivisions=2);b0=fin(C.object,'bub');bm_=b0.data;bpy.data.objects.remove(b0)
    def dot(x,y,q):o=bpy.data.objects.new('b',bm_.copy());C.collection.objects.link(o);o.location=(x,y,q)
    for i in range(12):
        for j in range(20):a_=(j+.5*(i%2))*2*math.pi/20;dot(-.44+i*.08,.25*math.cos(a_),.25*math.sin(a_))
    roll=merge(z);z=marks();sup((0,0,.5),(.6,.46,.5),'film',.35)
    bm_=bm_.copy();bm_.materials.clear();bm_.materials.append(mat('fd','EAF6FC',.1))
    for i in range(11):
        for j in range(9):dot(-.5+i*.1+.025*(j%2-.5),-.458,.1+j*.1)
    wrap=merge(z)
    man=Man()
    # background row: engines on pallets turn into packed boxes as the work goes on
    row=[]
    for x,j in((-1.3,1),(1.35,2)):pallet(x,.72);row.append((put(engs[2].data,x,.72) if j==1 else put(gbd.data,x,.72,0,1),put(car.data,x,.72,0,1)))
    stack=put(car.data,-1.3,.72,.08,1);stack.location.z=TOP+1.04
    main=pallet(0,-.95)
    side=[pallet(-1.0,-1.0,.1),pallet(1.0,-1.05,-.08),put(gbd.data,-.98,-1.0,.1,1),put(engs[0].data,.98,-1.05,-.08)]
    # hand truck for the second run
    z=marks();box((0,0,.13),(.95,1.05,.06),'org',.02)
    for u in(-.38,.38):
        for y in(-.4,.4):cyl((u,y,.06),.06,.07,'blk',(0,math.pi/2,0))
    for u in(-.3,.3):tube([(u,.5,.14),(u,.6,.6),(u,.72,1.02)],[.025]*3,'steel')
    tube([(-.42,.72,1.02),(0,.72,1.02),(.42,.72,1.02)],[.03]*3,'blk');cart=merge(z)
    z=marks();topset=[]
    for x,y,j,r_ in((0,-3,0,0),(-2.05,-3.3,2,.1),(2.05,-2.7,1,-.1),(1.55,-5.1,0,.2)):topset+=[pallet(x,y,r_),put(engs[j].data,x,y,r_) if j!=1 else put(gbd.data,x,y,r_,1)]
    for x,y,r_ in((-1.7,-4.9,-.2),(2.1,-4.0,.1)):topset+=[pallet(x,y,r_),put(car.data,x,y,r_,1)]
    d_=bpy.data.lights.new('tl','AREA');d_.energy=150;d_.size=2.5;d_.color=(1,.9,.76);o=bpy.data.objects.new('tl',d_);o.location=(-1.5,-5,5.5);o.rotation_euler=(V((0,-2.8,0))-V(o.location)).to_track_quat('-Z','Y').to_euler();C.collection.objects.link(o);topset.append(o)
    for l,p in((V((-2.6,-2.6,3.6)),150),):area(l,(0,0,1.5),p,1.2,(1,.86,.68))
    area((2.8,-3,2),(0,0,1.4),50,3,(.75,.87,1));area((1.6,1.4,3.4),(0,0,1.9),34,.8,(1,.8,.6))
    bg.inputs[0].default_value=(1,.9,.78,1);bg.inputs[1].default_value=.26;cd.lens=43;frames=sorted(list(range(A,A+W))+[f+.5 for f in range(A,A+TT_)])  # top view at half speed
    def pose(f):
        t=f-A;i=0
        while t>=CUT[i][2]:t-=CUT[i][2];i+=1
        kind,sh,L_=CUT[i];tir=(0,.5,1)[sh] if kind=='p' else (.25,.75)[sh] if kind=='r' else 0 if kind=='t' else 1;done=sum(1 for k in CUT[:i] if k[0]=='p')
        for j,(e_,c_) in enumerate(row):e_.hide_render=done>j+(0 if kind!='t' else 9);c_.hide_render=not e_.hide_render
        stack.hide_render=done<3
        for o in engs+tags+[car,cart,gbd,roll,wrap]:o.hide_render=True
        main.hide_render=kind!='p'
        for o in side:o.hide_render=kind!='d'
        for o in topset:o.hide_render=kind!='t'
        pant=math.sin(t*(.85+.15*tir));mp=.45+.3*pant;b=blink(t,9,37);dr=t/26+.2
        if kind=='t':
            a=.6+t*.158;cx,cy,rx,ry=0,-3.0,1.3,1.42;pt=lambda a:V((cx+rx*math.cos(a),cy+ry*math.sin(a),0));p0=pt(a);v_=pt(a+.05)-p0;yaw=math.atan2(v_.y,v_.x)+math.pi/2;ph=t*1.0
            root=X.Translation(p0+V((0,0,.1*abs(math.cos(ph)))))@Euler((0,0,yaw)).to_matrix().to_4x4();it=car;it.hide_render=False
            it.matrix_basis=root@X.Translation((0,-.8,.5))@Euler((0,.06*math.sin(ph),0)).to_matrix().to_4x4();tags[0].hide_render=False;tags[0].matrix_basis=it.matrix_basis@TAG
            man.pose(root=root,sq=.05*math.cos(ph*2),lean=(.05,.13,0),head=(-.12,.1*math.sin(ph),.12),look=(.3,.2),lid=(max(b,.05),)*2,brow=(1,1),mouth=(.6+.2*math.sin(t*.7),-.7,.75),L=((-.5,-.5,.98),(0,0,0),1),R=((.5,-.5,.98),(0,0,0),1),pL=(-1,.3,-.6),pR=(1,.3,-.6),drop=t/12,legs=(.9*math.sin(ph),-.9*math.sin(ph)))
            u=ss(t/30);aim(V((.0,-8.2,3.6)).lerp(V((.5-.9*t/60,-7.3,7.9)),u),V((0,-1.6,1.2)).lerp(V((0,-2.55,.35)),u))
        elif kind=='p':
            q=t*66/L_;en=engs[sh] if sh!=1 else gbd;go=ss(q/14);out=max(0,(q-49)/17)**1.7;x=-2.2*(1-go)+2.6*out;yaw=.95*(1-ss((q-7)/7))+1.1*ss((q-46)/6);runs=max(1-ss((q-9)/5),ss((q-47)/4));ph=q*.62
            en.hide_render=q>31 and sh!=1;en.matrix_basis=X.Translation((0,-.89,TOP))@ES if sh!=1 else X.Translation((0,-.95,TOP))
            sl=.05*math.exp(-max(0,q-31)*.35)*math.cos((q-31)*1.1) if q>=31 else 0;sl+=.06*math.exp(-max(0,q-38)*.5) if q>=38 else 0
            root=X.Translation((x,.02,.08*abs(math.cos(ph))*runs))@Euler((0,0,yaw)).to_matrix().to_4x4()
            cz=K(q,(0,.5),(6,.6),(14,1.2),(19,1.22),(30,TOP));lock=ss((q-9)/6);carry=root@V((0,-.86,0));cp=V((carry.x,carry.y,cz)).lerp(V((0,-.95,cz)),lock)
            car.hide_render=tags[sh].hide_render=False;car.matrix_basis=X.Translation(cp)@Euler((0,(.03+.07*tir)*math.sin(q*.5)*(1-ss((q-20)/8)),yaw*(1-lock)+.07*tir*ss((q-20)/10))).to_matrix().to_4x4()@X.Diagonal((1+sl,1+sl,1-sl*1.6,1));tags[sh].matrix_basis=car.matrix_basis@TAG
            hz=min(1.62,max(1.05,cz+.45));l_=cp+V((-.53,.3,0));r_=cp+V((.53,.3,0));l_.z=r_.z=hz
            if lock<1:
                M_=root;l0=M_@V((-.52,-.5,cz+.45));r0=M_@V((.52,-.5,cz+.45));l_=l0.lerp(l_,lock);r_=r0.lerp(r_,lock)
            if sh==1:
                sl=0;gw=ss((q-13)/21);sg_=math.sin((q-12)*.62)*ss((q-12)/3)*(1-ss((q-34)/4));car.hide_render=True;roll.hide_render=False;wrap.hide_render=q<14;tags[1].hide_render=q<36
                pp=.06*math.exp(-max(0,q-34)*.4)*math.cos((q-34)*1.2) if q>=34 else 0
                wrap.matrix_basis=X.Translation((0,-.95,TOP))@X.Diagonal((1+pp,1+pp,max(.03,gw)*(1-pp),1));tags[1].matrix_basis=X.Translation((0,-1.44,TOP+.55))@Euler((math.pi/2,0,0)).to_matrix().to_4x4()
                bz=K(q,(0,1.12),(12,1.12),(16,1.2),(34,1.42),(44,1.12));loc=root@V((.42*sg_,-.6+.02*abs(sg_),0));roll.matrix_basis=X.Translation((loc.x,loc.y,bz))@Euler((0,.3*sg_,yaw-.25*sg_)).to_matrix().to_4x4()@Euler((q*.5*(12<q<36),0,0)).to_matrix().to_4x4()
                hr=X.Translation((loc.x,loc.y,bz))@Euler((0,.3*sg_,yaw-.25*sg_)).to_matrix().to_4x4();l1=hr@V((-.5,.04,-.02));r1=hr@V((.5,.04,-.02))
            slap=K(q,(31,0),(36,1),(39,0));on=ss((q-29)/4);r_=r_.lerp(V((.2,-.62,1.26+.5*slap)),on);l_=l_.lerp(V((-.28,-.6,1.25)),on)
            wipe=ss((q-41)/3)*(1-ss((q-50)/4)) if sh!=1 else 0;down=ss((q-41)/4);sw=.32*math.sin(ph)*runs
            rr_=root@V((.52,-.12-sw,.74+.1*runs));ll_=root@V((-.52,-.12+sw,.74+.1*runs));r_=r_.lerp(rr_,down).lerp(root@V((.3,-.62,2.3)),wipe);l_=l_.lerp(ll_,down)
            if sh==1:l_,r_=l1,r1
            ln=K(q,(0,-.05),(14,-.04),(20,.0),(30,.2),(39,.2),(46,.04+.1*tir))
            man.pose(root=root,sq=.02*pant-(.05*math.exp(-(q-31)*.4) if q>31 else 0),lean=(ln,.03*math.sin(q*.17)*(1+tir),0),head=(K(q,(0,.0),(20,.1),(31,.02),(41,-.05),(48,.06)),.05*math.sin(q*.15)*(1+tir),K(q,(0,-.3),(12,0),(44,0),(52,-.5))),
              look=(K(q,(0,.4),(12,0),(44,0),(50,.7)),K(q,(0,-.2),(14,-.7),(31,-.7),(40,-.1))),lid=(max(b,.12+.36*tir),)*2,brow=(K(q,(0,.8),(46,.4),(56,1.2)),K(q,(0,.4),(46,.2),(56,1.2))),mouth=(mp,-.75,.72),
              L=(l_,(0,0,0),1),R=(r_,(0,0,0),1),pL=(root.to_3x3()@V((-1,.25,-.5))),pR=(root.to_3x3()@V((1,.25,-.5+1.2*wipe))),drop=dr,world=True,legs=(.8*math.sin(ph)*runs,-.8*math.sin(ph)*runs))
            u=ss(t/L_)
            if sh==0:aim((-.4+.3*u,-6.4+.3*u,1.95),(.1,0,1.74))
            elif sh==1:aim((1.6-.3*u,-5.8,2.2),(.12,0,1.8))
            else:aim((-.9+.2*u,-5.4+.3*u,1.7),(.08,0,1.76))
        elif kind=='r':
            d=1 if sh==0 else -1;u=t/(L_-1);x=d*(-2.35+4.7*u);ph=t*(.92-.14*sh);yaw=d*.98;hop=.09*abs(math.cos(ph))
            root=X.Translation((x,-.55,hop))@Euler((0,0,yaw)).to_matrix().to_4x4();
            if sh==0:
                roll.hide_render=False;roll.matrix_basis=root@X.Translation((0,-.58,1.12+.03*math.sin(ph*2)))@Euler((0,.1*math.sin(ph),0)).to_matrix().to_4x4()
            else:
                flat=X.Translation((x,-.55,0))@Euler((0,0,yaw)).to_matrix().to_4x4()@X.Translation((0,-1.42,0));cart.hide_render=engs[2].hide_render=False;cart.matrix_basis=flat;engs[2].matrix_basis=flat@X.Translation((0,0,.16))@Euler((0,.025*math.sin(t*1.9),0)).to_matrix().to_4x4()@ES
            man.pose(root=root,sq=.05*math.cos(ph*2),lean=(-.06+.24*sh,.05*math.sin(ph),0),head=(.04*math.sin(ph*2),.06*math.sin(ph+1),-.35*d),look=(.6*d if sh==0 else .1,-.1),lid=(max(b,.05+.35*sh),)*2,brow=(1.1,1.1),mouth=(.62+.25*math.sin(t*.7),-.8,.75),
              L=((-.5,-.54,1.1),(0,0,0),1) if sh==0 else ((-.34,-.68,1.06),(0,0,0),0),R=((.5,-.54,1.1),(0,0,0),1) if sh==0 else ((.34,-.68,1.06),(0,0,0),0),pL=(-1,.3,-.6),pR=(1,.3,-.6),drop=t/12+.1,legs=(.85*math.sin(ph),-.85*math.sin(ph)))
            aim((x*.62,-6.5,1.75),(x*.7+.25*d,0,1.62),.015*math.sin(ph*2))
        else:
            go=min(1,t/13);go=1-(1-go)**1.6;ph=t*.85;run=1-ss((t-8)/6);x=-2.1*(1-go);T=t-14
            fa=max(0,(T-24)/19)**2.1;sway=.1*math.sin(T*.42)*ss(T/6)*(1-ss((T-22)/6)) if T>0 else 0;lift=ss((T-26)/11)
            r_=V((.52,-.1,.68)).lerp(V((.85,-.35,1.75)),lift)+V((0,-.35*math.sin(ph),.12))*run;l_=V((-.52,-.1,.68)).lerp(V((-.85,-.35,1.75)),lift)+V((0,.35*math.sin(ph),.12))*run
            man.pose(root=X.Translation((x,0,.08*abs(math.cos(ph))*run))@Euler((0,0,.8*run)).to_matrix().to_4x4()@X.Translation((0,-.95*fa,0))@piv((0,.12,0),(-1.15*fa,sway*.8,0)),sq=.02*pant-.05*math.exp(-abs(T)*.4),lean=(.12*(1-lift)-.2*math.exp(-abs(T-1)*.4),sway,0),head=(K(T,(0,.16),(12,.02),(26,-.12)),sway*1.4,K(T,(0,-.2),(5,-.35),(12,0))),look=(K(T,(0,-.3),(5,-.9),(12,0)),K(T,(0,-.3),(14,.1),(26,.9))),
              lid=(K(T,(0,.35),(14,.45),(24,.8)),K(T,(0,.35),(14,.5),(24,.8))),brow=(1.3,1.3),mouth=(K(T,(0,.55),(14,.25),(26,.85)),-.85,.7),L=(l_,(0,0,0),1),R=(r_,(0,0,0),1),pL=(-1,.2,-.3),pR=(1,.2,-.3),drop=dr,legs=(.8*math.sin(ph)*run,-.8*math.sin(ph)*run))
            aim((.1,-6.1+.6*ss(t/40),1.95),(.04,0,1.76))
if MODE=='swirl':
    man=Man();rnd=random.Random(7);vs=[]
    for c in('F6574A','3578D8','6FBF4B','F2B52E'):
        z=marks();sv=M['red'];M['red']=mat('v','%s'%c,.4);engine(0,0,0);o=merge(z);M['red']=sv;vs.append(o.data);bpy.data.objects.remove(o)
    z=marks();gbox(0,0,0,1.35);o=merge(z);gb=o.data;bpy.data.objects.remove(o);o=carton(.6,.55,.55);ct=o.data;bpy.data.objects.remove(o)
    M['lab']=mat('lab','FFFFFF',.5,1.3);M['lbk']=mat('lbk','0B1030',.6)
    its=[];ne=ng=0
    for i in range(46):
        d=ct if i%9==5 else gb if i%5 in(1,3) else vs[i%4];o=bpy.data.objects.new('i',d);C.collection.objects.link(o);lb=None
        if d!=ct:
            tx_=CODES[ne%len(CODES)] if d!=gb else BOXES[ng%len(BOXES)]
            if d==gb:ng+=1;ne-=1
            z=marks();label(tx_,'lab',.24);k_=label(tx_,'lbk',.24);k_.location=(.012,-.014,-.012);k_.data.offset=.016;lb=merge(z);ne+=1
        if lb:lb['t']=tx_
        its.append((o,34+i*3.4,i*2.399+rnd.uniform(-.2,.2),[rnd.uniform(-1,1) for _ in range(3)],rnd.uniform(.95,1.2),lb))
    NI=1100;HALF=7.;RIM=3.9;yy,xx=np.mgrid[-HALF:HALF:NI*1j,-HALF:HALF:NI*1j];RR=np.hypot(xx,yy)+1e-3;TT=np.arctan2(yy,xx);LG=np.log(RR+.25)
    GI=[None]
    bpy.ops.mesh.primitive_plane_add(size=2*HALF,location=(0,0,0));disk=C.object;mm=bpy.data.materials.new('d');mm.use_nodes=True;nt=mm.node_tree;p=nt.nodes['Principled BSDF'];a=nt.nodes.new
    tx,em,mx,wv=a('ShaderNodeTexImage'),a('ShaderNodeEmission'),a('ShaderNodeMixShader'),nt.nodes['Material Output'];p.inputs['Roughness'].default_value=.6
    pl=bpy.data.images.new('pl',NI,64);u=((xx[0]%.6)<.015)[None,:].repeat(64,0);tone=(.5+.5*np.sin(np.floor(xx[0]/.6)*12.9))[None,:].repeat(64,0)
    ca=np.array([.66,.505,.357]);px=ca*(.94+.1*tone[...,None]);px[u]=[.5,.33,.2];pl.pixels.foreach_set(np.dstack([px,np.ones((64,NI))]).astype('f').ravel());pl.pack();t2=a('ShaderNodeTexImage');t2.image=pl
    nt.links.new(t2.outputs[0],p.inputs['Base Color']);nt.links.new(tx.outputs[0],em.inputs[0]);nt.links.new(tx.outputs[1],mx.inputs[0]);nt.links.new(p.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],wv.inputs[0]);disk.data.materials.append(mm)
    M['rim']=mat('rim','14306E',.3);M['rim2']=mat('rim2','2C6BFF',.4,1.4)
    bpy.ops.mesh.primitive_torus_add(major_radius=RIM+.1,minor_radius=.13,major_segments=128);rimo=[fin(C.object,'rim')];bpy.ops.mesh.primitive_torus_add(major_radius=RIM+.02,minor_radius=.025,location=(0,0,.12),major_segments=128);rimo.append(fin(C.object,'rim2'))
    props=[]
    for x,y,rz in((-1.75,1.9,.2),(1.8,1.3,-.3),(1.7,-2.0,.15),(-1.8,-1.7,-.1)):o=bpy.data.objects.new('c',ct);C.collection.objects.link(o);props.append((o,x,y,rz))
    area((-2.5,-2.5,6),(0,0,0),330,1.6,(1,.9,.78));area((3.5,3,5),(0,0,0),120,3,(.6,.72,1));bg.inputs[0].default_value=(1,.9,.8,1);cd.lens=40;frames=[A+W+i/2 for i in range(2*E)]  # carousel at half speed
    lights=[o for o in bpy.data.objects if o.type=='LIGHT'];le=[o.data.energy for o in lights]
    def floor(t,w):
        rot=w*1.6;ph=3*TT-5.6*LG+rot*3;bl=.5+.5*np.cos(ph);line=bl**40;glow=bl**7;r1=max(0,(t-22)/26)**1.6*8;m1=np.clip((r1-RR)/.5,0,1)
        r2=max(0,(t-50)/46)**1.7*7;edge=RR-.35*np.cos(ph)*min(1,r2);m2=np.clip((r2-edge)/.28,0,1)[...,None]
        navy=np.array([.004,.008,.05]);blue=np.array([.05,.32,1.]);c=navy+blue*(glow*.3+line*.95)[...,None]+line[...,None]*.22
        s1=(.5+.5*np.cos(ph))[...,None];s2=(.5+.5*np.cos(2*TT-3.6*LG+rot*2+1))[...,None]**2;y=min(1,max(0,(t-95)/45));pk=np.array([.86,.012,.17])*(1-s1)+np.array([1.,.13,.30])*s1
        pk=pk*(1-s2*(.25+.6*y))+np.array([1.,.42,.03])*s2*(.25+.6*y)+line[...,None]*np.array([.25,.3,.25]);co=c*(1-m2)+pk*m2*.92
        rim=np.exp(-((r2-edge)/.12)**2)[...,None]*np.array([1,.6,.8])*(1 if r2>.05 else 0);ins=np.clip((RIM-RR)/.06,0,1)[...,None];out=np.array([.003,.005,.028]);tot=np.clip(co+rim*.6,0,1.4)*ins+out*(1-ins)+np.exp(-((RR-RIM)/.5)**2)[...,None]*np.array([.02,.05,.22])*(1-ins)
        im=bpy.data.images.new('g%d'%int(t*100),NI,NI,alpha=True,float_buffer=True);pass
        im.pixels.foreach_set(np.dstack([tot,m1]).astype('f').ravel());im.pack();tx.image=im
        if GI[0]:bpy.data.images.remove(GI[0])
        GI[0]=im
    def pose(f):
        t=(f-A-W)*190/E;w=.0 if t<22 else .00022*(t-22)**2 if t<100 else .00022*78**2+.0343*(t-100);floor(t,w);dk=ss((t-24)/24);rs=ss((t-30)/22)
        for o in rimo:o.hide_render=t<30;o.location.z=(.12 if o is rimo[1] else 0)-.45*(1-rs)
        for l,e in zip(lights,le):l.data.energy=e*(1+.25*dk)
        bg.inputs[1].default_value=.3*(1-.8*dk);bg.inputs[0].default_value=(1-.96*dk,.9-.86*dk,.8-.6*dk,1)
        for o,x,y,rz in props:
            g=ss((t-30)/26);v=V((x,y,0))*(1+1.6*g);v.rotate(Euler((0,0,w+g*1.0)));o.hide_render=t>58;o.matrix_basis=X.Translation(v+V((0,0,1.6*g)))@Euler((g*1.5,g,rz)).to_matrix().to_4x4()
        LB=[]
        for o,t0,an,rv,k,lb in its:
            a=(t-t0)/64
            if lb:lb.hide_render=not .12<a<1.25
            if not 0<a<1.25:o.hide_render=True;continue
            o.hide_render=False;LB.append((o,lb));r=.75+4.6*a**1.25;th=an+w*1.3+1.5*a;s=k*(.12+.88*ss(a/.45))
            o.matrix_basis=X.Translation((r*math.cos(th),r*math.sin(th),.1+1.5*ss(a/.8)))@Euler((.5+rv[0]*t*.07,rv[1]*t*.07,rv[2]*t*.08)).to_matrix().to_4x4()@X.Diagonal((s,s,s,1))
        im0=math.exp(-t*.3)*math.cos(t*.8);dz=ss((t-26)/14);pant=math.sin(t*.42);b=blink(t,14)
        fl=.10*math.sin(t*.16)*dz+.32*dz;drop=max(0,1-t/4)**2*1.0
        root=Euler((0,0,w)).to_matrix().to_4x4()@X.Translation((0,-1.45,.31+fl*.55+drop))@Euler((-math.pi/2,0,0)).to_matrix().to_4x4()
        arm=.07*math.sin(t*.21)*dz
        man.pose(root=root,sq=.022*pant-.08*im0,head=(0,.12*math.sin(t*.13)*dz,.1*math.sin(t*.1)*dz),look=(.8*math.cos(t*.42)*dz,.8*math.sin(t*.42)*dz+.0),lid=(max(b,K(t,(0,1),(8,.95),(20,.5),(30,.12))),max(b,K(t,(0,1),(8,.95),(20,.6),(30,.12)))),brow=(1.1,1.1),
          mouth=(K(t,(0,.9),(12,.4),(30,.5),(60,.65))+.15*pant,-.55,.72),L=((-1.12,-.02,1.62+arm+.05*im0),(0,-1.2,0),1),R=((1.12,-.02,1.62-arm+.05*im0),(0,1.2,0),1),pL=(-.2,.1,-1),pR=(.2,.1,-1),drop=.35)
        def top(h,y=0,rl=0):cam.location=(0,y,h);cam.rotation_euler=(0,0,rl)
        if t<104:
            u=ss((t-22)/34);v=ss((t-62)/42);dist=K(t,(0,4.6),(22,4.4),(54,15.2),(70,14.6),(104,9.2));el=math.pi/2-(.86*u);az=w*.35-.25*u
            c_=V((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*dist;tg=V((0,.5*(1-u),.2))
            if u<.02:top(dist,.5,0)
            else:aim(c_+tg*(1-u*.0),tg+V((0,0,.55*u)))
        elif t<146:
            u=(t-104)/42;q=w-1.1+.8*u;aim((3.9*math.sin(q),-3.9*math.cos(q),2.7-.3*u),V((0,.3,.6)),.06*math.sin(u*3))
        else:
            u=(t-146)/44;top(3.6+5.2*ss(u),0,w*.6-1.3*u*u)
        cr=cam.rotation_euler.to_matrix()
        for o,lb in LB:
            if (o.matrix_basis.translation-cam.location).length<2.3:
                o.hide_render=True
                if lb:lb.hide_render=True
                continue
            if lb:
                k=o.matrix_basis.to_scale()[0];c0=o.matrix_basis@V((0,0,.33));z_=min(1.0,k)*max(.62,min(2.1,(c0-cam.location).length/6.2));lb.matrix_basis=X.Translation(c0+cr@V((0,.5*k+.2*z_,.45*k)))@cr.to_4x4()@X.Diagonal((z_,z_,z_,1))
import time;t0=time.time();n=0
if os.environ.get('CHECK') and MODE=='swirl':
    from bpy_extras.object_utils import world_to_camera_view as W2C
    from collections import Counter
    seen=Counter()
    for f in frames:
        pose(f);C.view_layer.update()
        for o,_,_,_,_,lb in its:
            if lb is None or lb.hide_render:continue
            q=[W2C(sc,cam,lb.matrix_world@V(c)) for c in lb.bound_box];xs=[p.x for p in q];ys=[p.y for p in q];h=(max(ys)-min(ys))*1280/(1+lb['t'].count('\n'))
            if q[0].z>0 and min(xs)>.01 and max(xs)<.99 and min(ys)>.02 and max(ys)<.86 and h>17:seen[lb['t'].replace('\n',' ')]+=1
    for c in CODES+[b.replace('\n',' ') for b in BOXES]:print('SEEN',c,round(seen[c]/24,2),'s')
    sys.exit()
sel=[float(x) for x in os.environ['F'].split(',')] if os.environ.get('F') else frames[::STEP]
for f in sel:
    if f not in frames:continue
    p=f'{OUT}/{f:06.1f}.png'
    try:os.close(os.open(p+'.lock',os.O_CREAT|os.O_EXCL))
    except FileExistsError:continue
    pose(f);r.filepath=p;bpy.ops.render.render(write_still=True);n+=1
print('DONE',MODE,n,'frames',round((time.time()-t0)/max(1,n),2),'s/frame')
