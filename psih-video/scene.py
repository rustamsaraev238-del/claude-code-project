# Low-poly "ПСИХ" scene: builds the set and characters, renders frames.
# Usage: python scene.py <out dir> <percent> <samples> <frame> [<frame> ...]   (12 fps frame numbers)
import bpy, math, random, sys, json, os
from mathutils import Vector as V, Matrix
D=os.path.dirname(os.path.abspath(__file__))
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
# ---------- materials: snapped-coordinate noise = "pixel" texture
def mat(name,rgb,px=.045,var=.5,rough=.75,emit=0,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; L=n.links.new
    b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED')
    tc=n.nodes.new('ShaderNodeTexCoord')
    ad=n.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; ad.inputs[1].default_value=(.0131,.0173,.0117)
    sn=n.nodes.new('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(px,)*3
    L(tc.outputs['Object'],ad.inputs[0]); L(ad.outputs[0],sn.inputs[0])
    wn=n.nodes.new('ShaderNodeTexWhiteNoise'); L(sn.outputs[0],wn.inputs['Vector'])
    ns=n.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=3.2; ns.inputs['Detail'].default_value=3; L(sn.outputs[0],ns.inputs['Vector'])
    a=n.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=var*.45; a.inputs[2].default_value=1-var*.85
    L(wn.outputs['Value'],a.inputs[0])
    c=n.nodes.new('ShaderNodeMath'); c.operation='MULTIPLY_ADD'; c.inputs[1].default_value=var*1.3; L(ns.outputs[0],c.inputs[0]); L(a.outputs[0],c.inputs[2])
    mx=n.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=rgb; L(c.outputs[0],mx.inputs['Scale'])
    L(mx.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: L(mx.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m
M=dict(
 skin=mat('skin',(.27,.50,.52),var=.55), skind=mat('skind',(.20,.25,.36)), lip=mat('lip',(.22,.15,.22)),
 eye=mat('eye',(.86,.82,.68),var=.14,rough=.4), blk=mat('blk',(.008,.007,.010)), hair=mat('hair',(.055,.028,.022)),
 jac=mat('jac',(.62,.25,.035),px=.055), jacd=mat('jacd',(.30,.10,.02),px=.055), shirt=mat('shirt',(.60,.56,.48)),
 cap=mat('cap',(.035,.075,.085),px=.055), capd=mat('capd',(.015,.03,.036)), tie=mat('tie',(.05,.10,.11)),
 tooth=mat('tooth',(.82,.78,.62),var=.18), brass=mat('brass',(.75,.42,.08),rough=.4,metal=.4),
 skinM=mat('skinM',(.40,.27,.52),var=.45), skindM=mat('skindM',(.20,.11,.30)), suit=mat('suit',(.03,.10,.13),px=.055), suitd=mat('suitd',(.012,.045,.06),px=.055), hairM=mat('hairM',(.012,.012,.022)), roll=mat('roll',(.62,.57,.47)),
 tongue=mat('tongue',(.55,.10,.12)),
 sweat=mat('sweat',(.45,.80,.95),rough=.08,emit=.25,var=.1),
 metal=mat('metal',(.30,.29,.30),px=.07,rough=.45,metal=.5), dark=mat('dark',(.075,.06,.07),px=.07), alu=mat('alu',(.34,.33,.34),px=.06,rough=.4,metal=.45),
 con=mat('con',(.17,.13,.145),px=.07), cond=mat('cond',(.06,.045,.055),px=.07), wall=mat('wall',(.13,.08,.09),px=.16), rack=mat('rack',(.13,.075,.08),px=.08),
 wood=mat('wood',(.36,.18,.08),px=.08), red=mat('red',(.85,.02,.015),rough=.35,emit=.35,px=.07),
 bR=mat('bR',(.95,.05,.02),emit=1.3,px=.05), bG=mat('bG',(.05,.75,.13),emit=1.1,px=.05), bY=mat('bY',(.95,.48,.04),emit=1.2,px=.05),
 sign=mat('sign',(.94,.97,1),emit=16,var=0), signb=mat('signb',(.016,.017,.017),var=.1,rough=1), beacon=mat('beacon',(1,.05,.02),emit=9,var=.05))
def obj(name,vs,fs,m,par=None,loc=(0,0,0),rot=(0,0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); me.update()
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(M[m]); o=bpy.data.objects.new(name,me); col.objects.link(o); o.location=loc; o.rotation_euler=rot
    if par: o.parent=par
    return o
def empty(loc,par=None):
    o=bpy.data.objects.new('e',None); col.objects.link(o); o.location=loc
    if par:o.parent=par
    return o
def box(c,s,m,par=None,rot=(0,0,0),taper=1):
    x,y,z=[a/2 for a in s]; vs=[(sx*x*(taper if sz>0 else 1),sy*y*(taper if sz>0 else 1),sz*z) for sz in(-1,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    return obj('box',vs,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,par,c,rot)
def rings(R,m,par=None,loc=(0,0,0),rot=(0,0,0)):
    n=len(R[0]); vs=[p for r in R for p in r]; fs=[]
    for i in range(len(R)-1):
        for j in range(n):
            a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j
            fs+= [(a,b,c),(a,c,d)] if (i+j)%2 else [(a,b,d),(b,c,d)]
    fs+=[tuple(range(n)),tuple(range(len(vs)-n,len(vs)))]
    return obj('loft',vs,fs,m,par,loc,rot)
def loft(L,m,n=10,par=None,loc=(0,0,0),rot=(0,0,0),jit=0,ph=.5):
    # L: (z, rx, ry, cx, cy)
    R=[]
    for z,rx,ry,cx,cy in L:
        R.append([(cx+rx*math.cos((j+ph)*2*math.pi/n)+random.uniform(-jit,jit),cy+ry*math.sin((j+ph)*2*math.pi/n)+random.uniform(-jit,jit),z+random.uniform(-jit,jit)) for j in range(n)])
    return rings(R,m,par,loc,rot)
def tube(P,rad,m,n=6,par=None,flat=1,up=V((0,0,1)),loc=(0,0,0)):
    P=[V(p) for p in P]; rad=rad if isinstance(rad,(list,tuple)) else [rad]*len(P); R=[]
    for i,p in enumerate(P):
        d=((P[min(i+1,len(P)-1)]-P[max(i-1,0)])).normalized()
        u=up if abs(d.dot(up))<.95 else V((0,1,0)); a=d.cross(u).normalized(); b=a.cross(d)
        R.append([p+a*rad[i]*math.cos((j+.5)*2*math.pi/n)+b*rad[i]*flat*math.sin((j+.5)*2*math.pi/n) for j in range(n)])
    return rings(R,m,par,loc)
def ball(c,s,m,par=None,seg=12,rg=8,rot=(0,0,0)):
    L=[(-math.cos(math.pi*i/rg)*s[2],max(.03,math.sin(math.pi*i/rg))*s[0],max(.03,math.sin(math.pi*i/rg))*s[1],0,0) for i in range(rg+1)]
    return loft(L,m,seg,par,c,rot)

def poly(pts,y0,y1,m,par):
    n=len(pts); return obj('poly',[(x,y0+abs(x)*.35,z) for x,z in pts]+[(x,y1+abs(x)*.35,z) for x,z in pts],[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,par)
RT=lambda a,x:Matrix.Rotation(a,3,x)
def hand(par,side,curl,spread,m):
    loft([(-.27,.135,.05,0,0),(-.14,.13,.06,0,0),(0,.075,.055,0,0)],m,8,par,jit=.004)
    for k in range(4):
        x=(k-1.5)*.07; ln=(.10,.115,.11,.09)[k if side>0 else 3-k]; P=[V((x,0,-.24))]; a=0
        for q in range(3): a+=curl[q]; P.append(P[-1]+V((x*spread*(q+1)*.5,-math.sin(a),-math.cos(a)))*ln)
        tube(P,[.036,.036,.034,.026],m,4,par,1,V((1,0,0)))
    tube([(-side*.09,0,-.07),(-side*.17,-.06,-.14),(-side*.20,-.12,-.23),(-side*.18,-.16,-.31)],[.042,.04,.036,.026],m,4,par,1,V((0,1,0)))
class Char: pass
LU,LV=12,7
def grid(nu,nv,m,par,loc):
    n=nu+1; o=obj('lid',[(i*.01,j*.01,0) for j in range(nv+1) for i in range(n)],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(nv) for i in range(nu)],m,par,loc); return o
def setverts(o,vs): o.data.vertices.foreach_set('co',[x for v in vs for x in v]); o.data.update()
def setlid(o,er,deg):  # lid edge elevation in degrees: 75 wide open, 0 half, -70 shut
    a,b,vs=er*1.07,.125+.035,[]
    for j in range(LV+1):
        p=math.radians(125+(deg-125)*j/LV)
        for i in range(LU+1): u=-math.pi/2+math.pi*i/LU; vs.append((a*math.sin(u),-b*math.cos(u)*math.cos(p),a*math.cos(u)*math.sin(p)))
    setverts(o,vs)
# mouth shapes: half width, opening, corner lift, upper teeth, lower teeth
VIS=dict(A=(.155,.25,0,1,0),O=(.095,.20,0,.35,0),U=(.060,.10,0,0,0),E=(.175,.15,.01,1,0),I=(.195,.085,.02,1,1),M=(.150,.0,0,0,0),F=(.150,.045,0,1,0),C=(.150,.075,0,1,.5))
LET={**dict.fromkeys('ая','A'),**dict.fromkeys('оё','O'),**dict.fromkeys('ую','U'),**dict.fromkeys('эе','E'),**dict.fromkeys('иый','I'),**dict.fromkeys('мбп','M'),**dict.fromkeys('фв','F')}
NM=9
class Mouth:
    def __init__(m,par,y,skew,k):
        m.y,m.skew,m.k=y,skew,k; n=2*NM; mk=lambda q:obj('mouth',[(i*.01,0,(i%3)*.01) for i in range(n)],[(i,i+1,n-2-i,n-1-i) for i in range(NM-1)],q,par)
        m.lip,m.blk,m.ton=mk('lip'),mk('blk'),mk('tongue'); m.up=[box((0,0,0),(.04,.02,.04),'tooth',par) for _ in range(6)]; m.lo=[box((0,0,0),(.04,.02,.04),'tooth',par) for _ in range(6)]
    def set(m,v,rest):
        w,o,c,tu,tl=v; w*=m.k; c+=rest
        f=lambda x:max(0,1-(x/w)**2)**.6; zu=lambda x:.035+.18*o*f(x)+c*(x/w)**2+m.skew*x; zl=lambda x:.030-.82*o*f(x)+c*(x/w)**2+m.skew*x
        X=[-w+2*w*i/(NM-1) for i in range(NM)]; Y=lambda x,d,z:m.y+d+abs(x)*.35+max(0,-z)*.10
        def line(e,d,lo=zl,hi=zu):
            g=1+e/w; return [(x*g,Y(x*g,d,0),hi(x)+e*(.45+.55*f(x))) for x in X]+[(x*g,Y(x*g,d,lo(x)),lo(x)-e*(.45+.55*f(x))) for x in reversed(X)]
        setverts(m.lip,line(.024,0)); setverts(m.blk,line(.0,-.010)); open_=o>.02
        m.blk.hide_render=not open_
        m.ton.hide_render=o<.12; setverts(m.ton,line(-.02,-.014,hi=lambda x:zl(x)+.30*o*f(x)))
        for row,T,amt in((0,m.up,tu),(1,m.lo,tl)):
            for i,q in enumerate(T):
                x=(i-2.5)/2.5*w*.74; g=zu(x)-zl(x); h=min(.052,g*.47)*amt; q.hide_render=not open_ or h<.008
                z=zu(x)-h/2 if row==0 else zl(x)+h/2; q.scale=(w*.74/2.5/.04*.93,.5,max(.01,h/.04)); q.location=(x,Y(x,-.020,z),z)
def viseme(sn,fr):  # letters of each word spread over its spoken time -> mouth shape for this frame
    t=(fr+.5)/12; mo=T['mouth']; W=[q for q in sn['say'] if q[0]<=t<q[1]]
    if not W or mo[fr]<.05: return None
    a,b,w=W[0]; L=[LET.get(q,'C') for q in w if q not in 'ьъ']; p=lambda x:min(len(L)-1,max(0,int((x-a)/(b-a)*len(L)))); i=p(t); q=L[p(t-.042):p(t+.042)+1]
    pr='AOEUMIFC'; q=min(q,key=pr.index); n=L[min(len(L)-1,i+1)]; g=.75+.45*mo[fr]
    v=[.82*x+.18*y for x,y in zip(VIS[q],VIS[n])] if q!='M' else list(VIS['M']); v[1]*=g*(1.3 if sn['who']=='P' else 1.1); return v
def character(kind):
    P=kind=='P'; c=Char(); random.seed(4 if P else 11)
    sk,sd,cl,cd_=('skin','skind','jac','jacd') if P else ('skinM','skindM','suit','suitd')
    root=c.root=empty((0,0,0)); H=c.H=empty((0,.05,-.05),root)
    w=1 if P else 1.10
    if P: J=[(-.02,.17,.15,0,-.12),(.07,.25,.24,0,-.08),(.22,.31,.33,0,-.01),(.42,.36,.38,0,.02),(.62,.375,.40,0,.03),(.84,.39,.41,0,.04),(1.02,.36,.38,0,.05)]
    else: J=[(-.04,.22,.17,0,-.15),(.05,.33,.27,0,-.08),(.20,.375,.34,0,-.01),(.42,.38,.38,0,.02),(.62,.38,.40,0,.03),(.84,.385,.41,0,.04),(1.0,.35,.37,0,.05)]
    c.skull=loft(J,sk,12,H,jit=.007); c.base=[tuple(v.co) for v in c.skull.data.vertices]; c.pup=[]; c.lid=[]; c.brow=[]; c.sweat=[]
    ex,ey,ez,er=(.185,-.335,.63,.165) if P else (.17,-.325,.62,.125)
    for s in(-1,1):
        loft([(-.15,.03,.05,0,0),(-.06,.055,.10,s*.02,0),(.07,.075,.13,s*.05,.02),(.15,.04,.08,s*.05,.03)],sk,7,H,(s*.385*(1 if P else 1.02),.03,.50),jit=.006)
        loft([(-.07,.02,.03,0,0),(.03,.03,.06,s*.02,0),(.09,.02,.04,s*.03,0)],sd,6,H,(s*.435,-.06,.51))
        ball((s*ex,ey+.02,ez-.015),(er*1.12,.09,er*1.06),sd,H,10,6); ball((s*ex,ey,ez),(er,.125,er),'eye',H,12,8)
        p=box((s*ex,ey-.127,ez-.005),(.05,.014,.055),'blk',H); p['h']=(s*ex,ez-.005); c.pup.append(p)
        c.lid.append(grid(LU,LV,sd,H,(s*ex,ey,ez))); c.eye=(er,ey)
        if P: b=tube([(s*.36,-.37,.72),(s*.22,-.50,.815),(s*.07,-.52,.90)],[.022,.040,.026],'hair',5,H)
        else: b=tube([(s*.33,-.37,.80),(s*.20,-.47,.835),(s*.06,-.47,.79)],[.022,.048,.036],'hairM',5,H)
        c.brow.append(b)
        if P: tube([(s*.10,-.40,.40),(s*.20,-.375,.32),(s*.235,-.33,.20)],[.010,.017,.008],sd,5,H)
        for k in range(4):
            x=s*(.375-.015*k)*(1 if P else 1.02); y=-.17+.14*k
            loft([(.60-.05*(k%2),.012,.02,x+s*.02,y-.02),(.74,.05,.09,x+s*.01,y),(.95,.05,.10,x,y)],'hair' if P else 'hairM',6,H,jit=.012)
    n=1 if P else 1.12
    obj('nose',[(-.035,-.40,.70),(.035,-.40,.70),(-.085*n,-.38,.40),(.085*n,-.38,.40),(0,-.60,.42),(0,-.47,.69),(0,-.40,.365)],[(0,5,4,2),(5,1,3,4),(2,4,6),(4,3,6),(0,1,5),(0,2,6,3,1)],sk,H)
    MO=c.MO=empty((0,-.355,.17 if P else .185),H); c.mouth=Mouth(MO,-.062,0 if P else .16,1.05 if P else .95)
    if not P:
        for s in(-1,1): tube([(s*.01,-.445,.30),(s*.10,-.44,.305),(s*.20,-.38,.27),(s*.27,-.33,.315)],[.035,.05,.034,.008],'hairM',5,H)
        for q in ((0,-.10,1.02,.40,.40,.16),(-.12,-.22,1.10,.27,.24,.15),(.12,-.26,1.14,.30,.25,.17),(.0,-.33,1.17,.24,.20,.13),(.05,.10,1.08,.33,.33,.17)): ball(q[:3],q[3:],'hairM',H,8,5,(random.uniform(-.2,.2),.12,random.random()))
    if P:
        C=empty((0,.05,1.0),H); C.rotation_euler=(-.05,.07,0)
        loft([(-.06,.435,.45,0,0),(.09,.445,.46,0,0)],'capd',12,C); loft([(.09,.44,.455,0,0),(.27,.60,.59,0,.01),(.33,.585,.57,0,.02),(.42,.30,.33,0,.05)],'cap',10,C,jit=.012)
        Q=[(-.43,-.12),(-.36,-.44),(-.15,-.63),(.15,-.63),(.36,-.44),(.43,-.12)]; zz=[-.03,-.075,-.12,-.12,-.075,-.03]
        obj('visor',[(x,y,z) for (x,y),z in zip(Q,zz)]+[(x,y,z+.045) for (x,y),z in zip(Q,zz)],[tuple(range(6)),tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],'capd',C)
        gb=[((.105 if i%4<2 else .08)*math.cos(i*math.pi/8),(.105 if i%4<2 else .08)*math.sin(i*math.pi/8)) for i in range(16)]
        obj('gear',[(x,0,z) for x,z in gb]+[(x,-.05,z) for x,z in gb],[tuple(range(16)),tuple(range(16,32))]+[(i,(i+1)%16,16+(i+1)%16,16+i) for i in range(16)],'brass',C,(0,-.545,.225),(-.35,0,0)); box((0,-.60,.225),(.06,.03,.06),'capd',C,(-.35,.78,0))
        for i,(x,z,y) in enumerate(((-.28,.42,-.31),(.29,.34,-.30),(.02,.84,-.39),(-.10,.80,-.39),(.33,.78,-.27),(-.345,.80,-.25))):
            d=loft([(-.030,.012,.010,0,0),(-.012,.022,.016,0,0),(.012,.015,.012,0,0),(.045,.003,.003,0,0)],'sweat',6,H,(x,y-.03,z)); d['z']=z; d['i']=i; c.sweat.append(d)
        loft([(-.62,.19,.18,0,.10),(-.40,.13,.13,0,.09),(.05,.14,.15,0,.02)],sk,8,root,jit=.006)
    else: loft([(-.60,.24,.22,0,.10),(-.40,.20,.19,0,.09),(-.12,.19,.19,0,.04)],'roll',9,root,jit=.006); loft([(-.3,.17,.17,0,.07),(.06,.2,.18,0,.0)],sk,8,root)
    T=[(-2.4,.56,.34,0,.1),(-1.9,.52,.33,0,.1),(-1.4,.58,.35,0,.1),(-.95,.68,.36,0,.1),(-.66,.66,.31,0,.1),(-.52,.44,.25,0,.1),(-.43,.20,.19,0,.1)]
    loft([(z,rx*w,ry*w,a,b) for z,rx,ry,a,b in T],cl,12,root,jit=.014)
    if P:
        obj('shirt',[(-.19,-.13,-.46),(.19,-.13,-.46),(.07,-.30,-1.15),(-.07,-.30,-1.15),(0,-.27,-.62)],[(0,4,3),(4,1,2),(4,2,3)],'shirt',root,(0,-.015,0))
        obj('tie',[(-.05,-.24,-.56),(.05,-.24,-.56),(.035,-.30,-.66),(-.035,-.30,-.66),(.085,-.345,-1.1),(0,-.345,-1.2),(-.085,-.345,-1.1)],[(0,1,2,3),(3,2,4,5,6)],'tie',root,(0,-.03,0))
    else: obj('shirt',[(-.22,-.16,-.46),(.22,-.16,-.46),(.09,-.36,-1.2),(-.09,-.36,-1.2),(0,-.31,-.62)],[(0,4,3),(4,1,2),(4,2,3)],'roll',root,(0,-.02,0))
    f=0 if P else -.05
    for s in(-1,1):
        obj('lapel',[(s*.20,-.06,-.41),(s*.34*w,-.13,-.56),(s*.27*w,-.27,-.80),(s*.06,-.345,-1.2),(s*.10,-.24,-.62)],[(0,1,2,4),(4,2,3)],cd_,root,(0,-.035+f,0))
        box((s*.36,-.285+f,-1.02),(.24,.04,.05),cd_,root,(0,0,s*.25))
    box((.36,-.30+f,-.92),(.13,.03,.15),'brass' if P else 'red',root,(0,0,.25),.8)
    c.arm={}
    def arm(name,side,pts,cuff,wr,rot,curl,spread):
        g=empty((0,0,0),root); s=side; X=lambda p:(p[0]*s,p[1],p[2])
        tube([X(p) for p in [(.46,.09,-.60),(.66,.06,-.72)]+pts],[.17,.20,.18,.175,.15,.13],cl,8,g); tube([X(p) for p in cuff],[.147,.147],cd_,8,g)
        h=empty(X(wr),g); h.rotation_euler=rot(s).to_euler(); hand(h,-s,curl,spread,sk); c.arm[name+('L' if s<0 else 'R')]=(g,h)
    up=[(.88,0,-1.04),(.97,-.16,-1.12),(.91,-.28,-.74),(.80,-.30,-.30)]
    if P:
        arm('press',-1,[(.86,-.02,-1.10),(.84,-.22,-1.26),(.60,-.62,-1.12),(.42,-.84,-1.0)],[(.44,-.82,-1.01),(.37,-.90,-.965)],(.36,-.90,-.965),lambda s:RT(-s*.45,'Z')@RT(-1.0,'X')@RT(math.pi,'Z'),(.12,.30,.30),.10)
        for s in(-1,1): arm('panic',s,up,[(.81,-.30,-.34),(.785,-.30,-.24)],(.78,-.30,-.24),lambda s:RT(-.10,'X')@RT(math.pi-s*.16,'Y'),(.10,.32,.30),.35)
    else:
        arm('palm',1,up,[(.81,-.30,-.34),(.785,-.30,-.24)],(.78,-.30,-.24),lambda s:RT(-.06,'X')@RT(math.pi-s*.08,'Y'),(.03,.07,.07),.30)
    for s in(-1,1): arm('down',s,[(.84,.02,-1.15),(.88,-.02,-1.45),(.84,-.12,-1.85),(.80,-.2,-2.1)],[(.81,-.18,-2.05),(.79,-.2,-2.15)],(.79,-.2,-2.15),lambda s:RT(-s*math.pi/2,'Z'),(.2,.3,.3),.1)
    return c
P_=character('P'); M_=character('M')
GR=empty((0,0,0)); tube([(1.75,-.55,.10),(1.15,-.75,-.38),(.42,-.90,-.72)],[.21,.18,.14],'suit',8,GR); tube([(.47,-.89,-.70),(.36,-.91,-.745)],[.158,.158],'suitd',8,GR)
gh=empty((.36,-.95,-.72),GR); gh.scale=(1.18,)*3; gh.rotation_euler=(RT(-.50,'Y')@RT(.95,'X')@Matrix(((0,0,1),(1,0,0),(0,1,0)))).to_euler(); hand(gh,1,(.40,.75,.70),.0,'skinM')
# ---------- console
K=empty((0,-1.12,-1.74)); K.rotation_euler=(.16,0,0)
box((0,0,-.25),(5,1.25,.5),'con',K); box((0,-.02,.012),(1.10,.88,.06),'cond',K)
for x in(-.47,.47):
    for y in(-.38,.34): loft([(0,.045,.045,x,y),(.04,.035,.035,x,y)],'metal',6,K,(0,0,.04))
loft([(.03,.34,.34,0,0),(.09,.34,.34,0,0)],'dark',12,K,(-.02,-.02,0))
B=empty((-.02,-.02,.09),K); loft([(0,.285,.285,0,0),(.13,.29,.29,0,0),(.165,.25,.25,0,0)],'red',12,B)
random.seed(8)
for s in(-1,1):
    for i in range(4):
        for j in range(4):
            x=s*(.72+i*.20); y=-.42+j*.20; box((x,y,.01),(.18,.18,.04),'cond',K); box((x,y,.05),(.145,.145,.06),random.choice(('bR','bG','bY','bY','bR','bG','dark')),K,taper=.93)
# ---------- warehouse
box((0,9,2),(16,.3,14),'wall'); box((0,4,-4.2),(16,14,.2),'wall')
for i in range(-6,7): box((i*1.0,8.8,2),(.12,.15,14),'cond')
for y in(3.4,6.2):
    box((0,y,5.0),(14,.12,.12),'cond'); box((0,y,5.6),(14,.12,.12),'cond')
    for i in range(-7,7): box((i+.5,y,5.3),(.07,.07,1.1),'cond',None,(0,.95*(1 if i%2 else -1),0))
def engine(c,s,rz):
    e=empty(c); e.scale=(s,)*3; e.rotation_euler=(0,0,rz)
    loft([(0,.30,.26,0,0),(.12,.34,.30,0,0)],'dark',8,e); box((0,0,.42),(.80,.52,.60),'metal',e); box((0,0,.80),(.86,.44,.18),'alu',e); box((0,0,.95),(.80,.32,.14),'dark',e,taper=.85)
    for k in range(4):
        x=-.30+k*.2; tube([(x,-.2,.78),(x,-.42,.76),(x,-.50,.60),(x,-.46,.40)],.06,'alu',6,e); box((x,0,1.04),(.10,.12,.06),'rack',e)
        box((x,-.27,.32),(.04,.04,.42),'dark',e)
    tube([(-.40,-.48,.38),(.42,-.48,.38)],.085,'metal',7,e)
    for x,z,r in((-.1,.30,.20),(.12,.66,.13),(-.18,.70,.10)):
        q=loft([(0,r,r,0,0),(.07,r,r,0,0),(.08,r*.4,r*.4,0,0),(.13,r*.4,r*.4,0,0)],'alu',10,e,(.42,x,z),(0,math.pi/2,0))
    return e
def gearbox(c,s,rz):
    e=empty(c); e.scale=(s,)*3; e.rotation_euler=(0,0,rz)
    loft([(-.55,.42,.42,0,0),(-.35,.40,.40,0,0),(-.1,.28,.28,0,0),(.35,.25,.25,0,0),(.42,.15,.15,0,0),(.75,.11,.11,0,0)],'alu',10,e,(0,0,.45),(0,math.pi/2,0))
    box((0,0,.1),(.5,.4,.16),'dark',e)
    for k in range(3): box((-.02+k*.15,0,.45),(.04,.56,.56),'metal',e)
    return e
for s in(-1,1):
    for y in(2.6,5.4):
        for x in(1.05,3.4):
            for dy in(-.45,.45): box((s*x,y+dy,0),(.11,.11,8.5),'rack')
        for z in(-1.9,-.25,1.4,3.05):
            for dy in(-.5,.5): box((s*2.2,y+dy,z),(2.5,.09,.15),'bY' if 0 else 'rack')
            for i in range(6): box((s*(1.2+i*.4),y,z+.10),(.32,1.0,.06),'wood')
            (engine if (int(z*2)+int(y)+s)%2 else gearbox)((s*1.72,y,z+.14),.98,s*.35+random.uniform(-.2,.2)); (gearbox if random.random()>.5 else engine)((s*2.8,y,z+.14),.9,random.uniform(-.5,.5))
# sign: TL & BR rounded, TR & BL square
def frame(w,h,r):
    P=[]
    for k in range(7): a=math.pi-k*math.pi/12; P.append((-w+r+r*math.cos(a),h-r+r*math.sin(a)))
    P.append((w,h))
    for k in range(7): a=-k*math.pi/12; P.append((w-r+r*math.cos(a),-h+r+r*math.sin(a)))
    P.append((-w,-h)); return P
SG=empty((0,2.0,2.42))
# the panel ignores coloured scene light so that it stays neutral dark grey like the real sign
q=next(x for x in M['signb'].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
for l in list(q.inputs['Base Color'].links)+list(q.inputs['Emission Color'].links): M['signb'].node_tree.links.remove(l)
q.inputs['Base Color'].default_value=(0,0,0,1); q.inputs['Specular IOR Level'].default_value=0; q.inputs['Emission Color'].default_value=(.95,1,.98,1); q.inputs['Emission Strength'].default_value=.022
o=frame(1.29,.315,.17); i_=frame(1.220,.245,.105); n=len(o)
obj('panel',[(x,0,z) for x,z in o]+[(x,.12,z) for x,z in o],[tuple(range(n)),tuple(range(n,2*n))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],'signb',SG)
obj('frame',[(x,-.03,z) for x,z in o]+[(x,-.03,z) for x,z in i_],[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],'sign',SG)
# letters traced from the company logo (trace_logo.py)
cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.015; cu.materials.append(M['sign'])
for q in json.load(open(D+'/sign.json')):
    sp=cu.splines.new('POLY'); sp.points.add(len(q)-1); sp.use_cyclic_u=True
    for a,(x,y) in zip(sp.points,q): a.co=(x*2.19,y*2.19*1.08,0,1)
t=bpy.data.objects.new('t',cu); col.objects.link(t); t.parent=SG; t.location=(0,-.04,0); t.rotation_euler=(math.pi/2,0,0)
for x in(-.8,.8): box((x,2.06,4.2),(.04,.04,2.8),'cond')
# beacons
for x,y,z in((-1.55,1.9,2.75),(1.55,1.9,2.75)):
    loft([(0,.17,.17,0,0),(.08,.17,.17,0,0)],'cond',8,None,(x,y,z)); loft([(.08,.12,.12,0,0),(.27,.115,.115,0,0),(.34,.06,.06,0,0)],'beacon',8,None,(x,y,z))

# hero engine / gearbox on a pallet (inserts)
def pallet(par):
    for i in range(6): box((-.62+i*.248,0,-.03),(.20,1.1,.06),'wood',par)
    for x in(-.55,0,.55): box((x,0,-.14),(.16,1.1,.16),'wood',par)
HE=engine((0,-.6,-1.0),1.45,0); pallet(HE)
HG=gearbox((0,-.6,-1.0),1.55,0); pallet(HG)
for a in range(12): q=a*math.pi/6; box((-.56,.37*math.cos(q),.45+.37*math.sin(q)),(.05,.06,.06),'dark',HG)
loft([(0,.06,.06,0,0),(.13,.05,.05,0,0)],'brass',8,HG,(.74,0,.45),(0,math.pi/2,0)); loft([(0,.30,.30,0,0),(.03,.29,.29,0,0)],'dark',12,HG,(-.60,0,.45),(0,math.pi/2,0))
tube([(-.2,-.36,.70),(.1,-.36,.74),(.35,-.28,.62)],.03,'bR',5,HG)
# button label
lb=box((-.02,-.655,-.17),(1.02,.05,.24),'bY',K); cu=bpy.data.curves.new('l','FONT'); cu.body='ПАНИКА'; cu.font=bpy.data.fonts.load(D+'/fonts/mont-cyr.ttf'); cu.size=.20; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.008; cu.materials.append(M['blk'])
t=bpy.data.objects.new('l',cu); col.objects.link(t); t.parent=K; t.location=(-.02,-.69,-.17); t.rotation_euler=(math.pi/2,0,0)
# ---------- lights
def area(loc,tgt,size):
    l=bpy.data.lights.new('a','AREA'); l.size=size; o=bpy.data.objects.new('a',l); col.objects.link(o); o.location=loc; o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); return l
keyL=area((-1.6,-4.2,2.6),(0,0,.2),1.4); fill=area((2.6,-2.5,.3),(0,0,0),1.4); r1=area((-2.0,1.5,1.8),(0,0,.3),.8); r2=area((2.0,1.5,2.0),(0,0,.3),.8)
bk=area((0,1.0,4.6),(0,5,0),3); bk2=area((0,-1,4),(0,4.5,1),2.5); cl=area((0,-3.2,.4),(0,-1.1,-1.9),1)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[1].default_value=.35
RED=dict(key=(125,(.80,.86,1)),fill=(48,(1,.30,.42)),r1=(170,(1,.05,.07)),r2=(170,(1,.05,.09)),bk=(130,(1,.10,.13)),bk2=(60,(1,.35,.40)),cl=(26,(1,.75,.72)),w=(.25,.04,.08))
GRN=dict(key=(150,(1,.90,.74)),fill=(50,(.35,1,.55)),r1=(200,(.06,1,.32)),r2=(200,(.10,1,.45)),bk=(170,(.10,1,.38)),bk2=(90,(.45,1,.60)),cl=(26,(.85,1,.80)),w=(.03,.17,.09))
bcM=[n for n in M['beacon'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; bcV=[n for n in M['beacon'].node_tree.nodes if n.type=='VECT_MATH' and n.operation=='SCALE'][0]
def light(g,t,alarm):
    mix=lambda a,b:tuple(x+(y-x)*g for x,y in zip(a,b))
    for n,l in dict(key=keyL,fill=fill,r1=r1,r2=r2,bk=bk,bk2=bk2,cl=cl).items(): l.energy=RED[n][0]+(GRN[n][0]-RED[n][0])*g; l.color=mix(RED[n][1],GRN[n][1])
    if alarm: a=math.sin(t*2*math.pi/.9); r1.energy*=1+.85*a; r2.energy*=1-.85*a; bk.energy*=1+.35*math.sin(t*2*math.pi/.45)
    bg.inputs[0].default_value=(*mix(RED['w'],GRN['w']),1); bcV.inputs[0].default_value=mix((1,.05,.02),(.05,1,.25))
# ---------- camera & render settings
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=24; cd.dof.use_dof=True
def shoot(p,t,lens,roll=0,focus=None,f=.75):
    cam.location=p; q=(V(t)-V(p)).to_track_quat('-Z','Y'); cam.rotation_euler=(q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')).to_euler(); cd.lens=lens; cd.dof.focus_distance=(V(focus or t)-V(p)).length; cd.dof.aperture_fstop=f
r=sc.render; r.engine='CYCLES'; r.resolution_x=720; r.resolution_y=1280
c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.max_bounces=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.05
r.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
def show(o,v):
    o.hide_render=not v
    for k in o.children: show(k,v)
def pose(c,at,rot=(0,0,0),look=(0,0),lid=72,brow=0,mouth=0,arms=(),t=0,jit=0,nod=0,vis=None,rest_=None):
    j=lambda k,a:a*math.sin(t*k)*jit
    c.root.location=(at[0]+j(41,.012),at[1],at[2]+j(33,.008)); c.root.rotation_euler=(0,0,at[3])
    c.H.rotation_euler=(rot[0]+nod*mouth*.10+j(37,.015),rot[1]+j(29,.02),rot[2]+j(23,.02))
    er,ey=c.eye; bl=(t+(0 if c is P_ else 1.1))%2.6; bl=1 if bl<.09 else .5 if bl<.18 else 0; lid+=(-72-lid)*bl if lid>-60 else 0
    for p in c.pup: x,z=look[0]*er/.165,look[1]*er/.165; p.location=(p['h'][0]+x,ey-.125*math.sqrt(max(.05,1-(x*x+z*z)/er**2))-.004,p['h'][1]+z)
    for l in c.lid: setlid(l,er,lid)
    br=brow if isinstance(brow,tuple) else (brow,brow)
    for k,b in enumerate(c.brow): b.location=(0,0,br[k]+.045*mouth)
    v=vis or (rest_ if rest_ else VIS['M']); c.mouth.set(v,-.055 if c is P_ else .02)
    J=max(0,v[1]-.05)*.75; setverts(c.skull,[(x,y,z-J*max(0,min(1,(.20-z)/.16))*(1 if y<.12 else .3)) for x,y,z in c.base])
    if c is P_:
        for d in c.sweat: u=(t*.55+d['i']*.37)%1; d.location.z=d['z']-u*(.13 if d['z']>.7 else .05); d.scale=(min(1,u*5),)*3
    for k,(g,h) in c.arm.items(): show(g,k in arms)
T=json.load(open(D+'/timing.json')); SC=T['scenes']
es=lambda x:(lambda u:u*u*(3-2*u))(max(0,min(1,x)))
def setup(fr):
    t=fr/12; s=[q for q in SC if q['t']<=t+1e-4][-1]; i=s['id']; u=(t-s['t'])/s['d']; l=t-s['t']; m=T['mouth'][min(fr,len(T['mouth'])-1)]
    talkP=m if s['who']=='P' else 0; talkM=m if s['who']=='M' else 0
    vis=dict(wide='P',face='P',button='P',boss='M',engine='E',gearbox='G',two='PM',smirk='M',end='PM')[i]
    for o,k in((P_.root,'P'),(M_.root,'M'),(HE,'E'),(HG,'G')): show(o,k in vis)
    show(K,i not in('engine','gearbox')); B.location.z=.09
    red=i in('wide','face','button'); light(0 if red else (es(l/.35) if i=='boss' else 1),t,red)
    v=viseme(s,fr); vP=v if s['who']=='P' else None; vM=v if s['who']=='M' else None; show(GR,i=='button')
    pn=dict(t=t,mouth=talkP,jit=1,vis=vP,rest_=(.150+.012*(fr%2),0,0,0,0))
    if i=='wide':
        k=math.sin(t*7); pose(P_,(0,0,0,0),(.02,.05*k,.22*math.sin(t*5)),(.05*k,0),arms=('panicL','panicR'),**pn)
        for n,q in(('panicL',-1),('panicR',1)): P_.arm[n][0].location=(q*(-.05),0,.10*math.sin(t*15+q)+.16*talkP); P_.arm[n][1].rotation_euler=(RT(-.10,'X')@RT(math.pi-q*(.16+.10*math.sin(t*19)),'Y')).to_euler()
        q=.012+.045*talkP; dx,dz=q*math.sin(t*47),q*math.sin(t*39+1); shoot((dx,-6.3+.5*u,-.10+dz),(dx*.5,0,-.05+.07*u+dz*.5),33.5,.012*math.sin(t*11)+.02*talkP*math.sin(t*31))
    elif i=='face':
        q=.055 if int(l*3.2)%2 else -.055; pose(P_,(0,0,0,0),(.03,.06,.10*(1 if q>0 else -1)),(q,-.01),arms=('panicL','panicR'),**pn)
        shoot((.12,-3.3+.35*u,.42),(.0,-.2,.54),40,.07-.03*u,(0,-.4,.6),.45)
    elif i=='button':
        hit=s['v0']+s['vd']-s['t']+.02; d=es((l-hit+.45)/.45); k=max(0,l-hit); pose(P_,(.02,0,0,0),(-.18,0,0),(0,-.06),arms=('pressL','downR'),**pn)
        jolt=.05*math.exp(-7*k)*math.cos(k*30) if l>hit else 0; lift=.10*es((k-.25)/.4)
        off=(.12+jolt,-.06,.26+.025*math.sin(t*38)*(1-d)-.20*d+lift); P_.arm['pressL'][0].location=off
        g=es((l-hit+.22)/.22); GR.location=(off[0]-.30+1.7*(1-g),off[1]+.02,off[2]-.03+.45*(1-g)); 
        shoot((.50-.1*u,-4.35,-.50+jolt*.4),(-.02,-1.1,-1.36),35,-.05,(-.1,-1.15,-1.1),.5)
        if l>hit: light(.45*es(k/.5),t,k<.1)
    elif i=='boss':
        pose(M_,(0,.0,0,-.10+.06*u),(-.05,.05,.12-.14*es(l/1.6)),(.02,0),lid=18,brow=(0,.05*es(l/.6)),mouth=talkM,vis=vM,arms=('downL','palmR'),t=t,nod=1)
        M_.arm['palmR'][0].location=(0,0,-.35*(1-es(l/.5))); shoot((-.35+.25*u,-5.7+.4*u,-.45),(0,0,-.02),33.5,.02)
    elif i=='engine': HE.rotation_euler=(0,0,-.55+.5*u); shoot((-.45+.3*u,-6.3+.4*u,.55),(0,-.6,.42),33.5,.03,(0,-1.1,-.2),.8)
    elif i=='gearbox': HG.rotation_euler=(0,0,.75-.65*u); shoot((.45-.3*u,-6.3+.4*u,.55),(0,-.6,.42),33.5,-.03,(0,-1.0,-.2),.8)
    elif i=='two':
        pose(P_,(-.72,.0,-.08,.22),(.0,.10,.42),(.05,.01),lid=28,brow=.04,mouth=talkP,vis=vP,arms=('downL','downR'),t=t)
        pose(M_,(.74,.12,.08,-.2),(-.04,.04,-.12),(.0,0),lid=16,brow=0,arms=('downL','downR'),t=t); shoot((0,-7.1+.2*u,.05),(0,0,-.10),33.5)
    elif i=='smirk':
        a=es((l-.15)/.35); pose(M_,(0,0,0,0),(.03,-.07,.10-.10*a),(-.045*(1-a),0),lid=14+10*a,brow=(0,.075*a),mouth=talkM,vis=vM,arms=('downL','downR'),t=t,nod=1)
        shoot((-.15,-3.35+.3*u,.30),(.0,-.2,.46),40,-.05,(0,-.4,.6),.45)
    else:
        q=s['v0']+s['vd']-s['t']; e=es((l-q)/.35)-es((l-q-.95)/.3)   # breathes out after the last line
        pose(P_,(-.70,0,-.05-.05*e,.12),(.02+.10*e,.05,-.02),lid=34-106*e,brow=.05,mouth=0,vis=(.075,.07*e,0,0,0) if e>.2 else None,arms=('downL','downR'),t=t)
        pose(M_,(.74,.12,.08,-.12),(0,-.03,.02),lid=16,brow=(0,.05),mouth=talkM,vis=vM,arms=('downL','downR'),t=t,nod=1); shoot((0,-6.9+.45*es(u),-.35),(0,0,.12),33.5)
if __name__=='__main__':
    A=sys.argv[1:]; out=A[0]; r.resolution_percentage=int(A[1]); c.samples=int(A[2])
    for f in map(int,A[3:]):
        p=f'{out}/{f:04d}.png'
        if os.path.exists(p): continue
        setup(f); r.filepath=p; bpy.ops.render.render(write_still=True)
