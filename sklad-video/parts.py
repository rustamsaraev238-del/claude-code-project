# generated from the still-frame scene
import bpy,math,sys,time
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context;sc=C.scene
def mat(n,c,r=.55,e=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    c=tuple((int(c[i:i+2],16)/255)**2.2 for i in(0,2,4))+(1,)
    b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r
    if e:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=e
    return m
M={k:mat(k,*v) for k,v in dict(skin=('E9A877',.5),hair=('3A2A22',.6),red=('C8402F',.6),navy=('27405E',.7),white=('F6F1E6',.35),iris=('4F8FB0',.3),blk=('14161A',.3),wall=('E6CFA8',.9),floor=('A9815B',.6),teal=('1F7A78',.45),mint=('86CDB0',.4),steel=('B9C2C8',.3),tire=('24262A',.7),yel=('F2B52E',.45),wood=('B9793F',.6),mouth=('4A1518',.6),tongue=('D9646A',.5),glass=('FFF2CF',.5,2.5)).items()}
def fin(o,m,sm=True):
    o.data.materials.append(M[m])
    if sm:
        for p in getattr(o.data,'polygons',[]):p.use_smooth=True
    return o
def box(l,s,m,b=.03,r=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=r);o=C.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if b:d=o.modifiers.new('b','BEVEL');d.width=b;d.segments=5
    return fin(o,m)
def cyl(l,r,d,m,rot=(0,0,0),b=.01):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=l,rotation=rot,vertices=64);o=C.object
    d=o.modifiers.new('b','BEVEL');d.width=b;d.segments=3;d.limit_method='ANGLE';return fin(o,m)
def sup(l,s,m,e=.55,taper=0,f=None):
    # rounded "super-ellipsoid"
    N,K=96,64;vs=[];fs=[];g=lambda x:math.copysign(abs(x)**e,x)
    for i in range(K+1):
        a=-math.pi/2+math.pi*i/K
        for j in range(N):
            t=2*math.pi*j/N;x,y,z=g(math.cos(a))*g(math.cos(t)),g(math.cos(a))*g(math.sin(t)),g(math.sin(a));k=1+taper*z
            p=(x*s[0]*k,y*s[1]*k,z*s[2]);vs.append(f(*p) if f else p)
    for i in range(K):
        for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    me=bpy.data.meshes.new('s');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('s',me);o.location=l;C.collection.objects.link(o);return fin(o,m)
def tube(ps,rs,m):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=10;cu.resolution_u=20;cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(ps)-1)
    for b,p,r in zip(sp.bezier_points,ps,rs):b.co=p;b.radius=r;b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('t',cu);C.collection.objects.link(o);cu.materials.append(M[m]);return o
def ball(l,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=l,segments=48,ring_count=24);o=C.object;o.scale=r if isinstance(r,tuple) else (r,)*3;return fin(o,m)
def poly(ps,y,d,m):
    cu=bpy.data.curves.new('p','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=d;cu.bevel_depth=.004
    sp=cu.splines.new('POLY');sp.points.add(len(ps)-1);sp.use_cyclic_u=True
    for q,(x,z) in zip(sp.points,ps):q.co=(x,z,0,1)
    o=bpy.data.objects.new('p',cu);o.rotation_euler=(math.pi/2,0,0);o.location=(0,y,0);C.collection.objects.link(o);cu.materials.append(M[m]);return o
LOGO=''+S+'/sign.png'

M['card']=mat('card','C99A62',.8);M['alu']=mat('alu','AEB7BD',.35);M['dk']=mat('dk','3B4248',.45);M['org']=mat('org','E07A2B',.5)
def rack(x0,x1):
    for x in(x0,x1):
        for y in(1.3,1.95):box((x,y,1.5),(.07,.07,3),'navy',.01)
    for z in(.55,1.5,2.45):
        for y in(1.3,1.95):box(((x0+x1)/2,y,z),(x1-x0,.05,.11),'org',.01)
        box(((x0+x1)/2,1.62,z+.05),(x1-x0,.62,.03),'wood',.005)
def crate(x,z,w,h,y=1.6):
    box((x,y,z+h/2),(w,.5,h),'card',.015);box((x,y-.252,z+h/2),(.07,.006,h*.98),'yel',0);box((x+w*.27,y-.252,z+h*.3),(w*.25,.006,h*.25),'white',0)
def gbox(x,y,z,k=1):
    r=(0,math.pi/2,0)
    cyl((x-.2*k,y,z+.2*k),.2*k,.07*k,'alu',r,.015);bpy.ops.mesh.primitive_cone_add(radius1=.19*k,radius2=.12*k,depth=.2*k,location=(x-.08*k,y,z+.2*k),rotation=r,vertices=64);fin(C.object,'alu')
    box((x+.12*k,y,z+.19*k),(.3*k,.26*k,.27*k),'alu',.03*k)
    for i in range(4):box((x+(.02+i*.07)*k,y,z+.19*k),(.018*k,.29*k,.3*k),'dk',.005)
    box((x+.12*k,y,z+.03*k),(.26*k,.24*k,.06*k),'dk',.01);cyl((x+.32*k,y,z+.2*k),.05*k,.14*k,'steel',r)
def engine(x,y,z):
    f=(math.pi/2,0,0)
    box((x,y,z+.07),(.42,.5,.14),'dk',.03);box((x,y,z+.29),(.5,.56,.32),'alu',.03)
    for i in range(4):box((x+.255,y-.2+i*.13,z+.29),(.03,.04,.26),'alu',.01);box((x-.255,y-.2+i*.13,z+.29),(.03,.04,.26),'alu',.01)
    box((x,y,z+.51),(.46,.55,.13),'steel',.02);box((x,y,z+.62),(.4,.54,.12),'red',.04)
    for i in(-1,0,1):box((x+i*.1,y,z+.685),(.03,.46,.025),'red',.01)
    cyl((x+.1,y-.05,z+.72),.045,.06,'blk')
    Y=y-.32
    P=[(-.0,.14,.095),(.17,.32,.07),(.12,.53,.075),(-.13,.53,.075),(-.17,.31,.06)]
    for px,pz,pr in P:
        cyl((x+px,Y,z+pz),pr,.07,'steel',f,.012);cyl((x+px,Y-.04,z+pz),pr*.35,.03,'dk',f,.005)
    cx=sum(p[0] for p in P)/5;cz=sum(p[1] for p in P)/5;pts=[]
    pc=[(px+pr*math.cos(t*math.pi/24),pz+pr*math.sin(t*math.pi/24)) for px,pz,pr in P for t in range(48)]
    pc=sorted(set(pc));hull=[]
    for seq in(pc,pc[::-1]):
        h=[]
        for p in seq:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0:h.pop()
            h.append(p)
        hull+=h[:-1]
    cu=bpy.data.curves.new('belt','CURVE');cu.dimensions='3D';cu.bevel_depth=.016;sp=cu.splines.new('POLY');sp.points.add(len(hull)-1);sp.use_cyclic_u=True
    for q,(hx,hz) in zip(sp.points,hull):q.co=(x+hx,Y,z+hz,1)
    o=bpy.data.objects.new('belt',cu);C.collection.objects.link(o);cu.materials.append(M['blk'])
    cyl((x-.3,y-.08,z+.2),.06,.16,'yel',(0,0,0),.015)

def build_room():
    # --- room
    box((0,2.2,3),(9,.1,8),'wall',0);box((0,0,-.05),(9,9,.1),'floor',0)
    for i in range(-6,7):box((i*.6,0,.001),(.012,9,.004),'wood',0)
    rack(-1.55,.1);rack(.18,1.9)
    gbox(-.95,1.55,.62,1.15);crate(-.25,.62,.5,.5)
    crate(-1.1,1.57,.62,.55);gbox(-.35,1.55,1.57,1);crate(-1.0,2.52,.7,.5);crate(-.3,2.52,.5,.36)
    crate(.6,.62,.6,.5);crate(.55,1.57,.55,.5);gbox(1.35,1.55,1.57,1.25);crate(.7,2.52,.6,.42);crate(1.4,2.52,.55,.56)
    for i in range(5):box((.8+i*.17,.35,.13),(.14,.8,.04),'wood',.008)
    for i in(0,1,2):box((.8+i*.34,.35,.06),(.1,.8,.1),'wood',.008)
    box((1.14,.35,.4),(.8,.72,.5),'card',.015);box((1.14,-.015,.4),(.09,.01,.5),'yel',0)
    # logo sign
    im=bpy.data.images.load(LOGO);w,h=im.size;W=2.0;H=W*h/w
    bpy.ops.mesh.primitive_plane_add(size=1,location=(.33,2.05,3.56),rotation=(math.pi/2,0,0));o=C.object;o.scale=(W,H,1)
    m=bpy.data.materials.new('logo');m.use_nodes=True;nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;p=nt.nodes['Principled BSDF']
    nt.links.new(t.outputs['Color'],p.inputs['Emission Color']);nt.links.new(t.outputs['Alpha'],p.inputs['Alpha']);p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Emission Strength'].default_value=1.0;p.inputs['Roughness'].default_value=.6;o.data.materials.append(m)
    hw,hh,R=W/2,H/2,.12
    P=[(.33-hw,3.56-hh),(.33+hw-R,3.56-hh)]+[(.33+hw-R+R*math.sin(t*math.pi/20),3.56-hh+R-R*math.cos(t*math.pi/20)) for t in range(11)]+[(.33+hw,3.56+hh)]+[(.33-hw+R-R*math.sin(t*math.pi/20),3.56+hh-R+R*math.cos(t*math.pi/20)) for t in range(11)]
    poly(P,2.1,.035,'dk')
    d=bpy.data.lights.new('sg','AREA');d.shape='RECTANGLE';d.size=W;d.size_y=H;d.energy=14;d.color=(.9,.95,1);q=bpy.data.objects.new('sg',d);q.location=(.33,2.0,3.56);q.rotation_euler=(-math.pi/2,0,0);C.collection.objects.link(q)
    q=q.copy();q.data=d.copy();q.data.energy=9;q.location=(.33,2.085,3.56);q.rotation_euler=(math.pi/2,0,0);C.collection.objects.link(q)
# --- light, camera, render
def area(l,t,p,s,c):
    d=bpy.data.lights.new('a','AREA');d.energy=p;d.size=s;d.color=c;o=bpy.data.objects.new('a',d);o.location=l;o.rotation_euler=(V(t)-V(l)).to_track_quat('-Z','Y').to_euler();C.collection.objects.link(o)
def rr(cx,cz,w,h,r,sk=0):
    out=[]
    for ax,az,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(9):
            a=math.radians(a0+k*90/8);x=ax*(w-r)+r*math.cos(a);z=az*(h-r)+r*math.sin(a);out.append((cx+x*(1+.1*z/h),cz+z+sk*x))
    return out
