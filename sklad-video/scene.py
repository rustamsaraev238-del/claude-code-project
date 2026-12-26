# 3D scene in the "БАЗА" look (Blender as a Python module, Cycles on CPU).
# python3 scene.py OUTDIR SCALE% SAMPLES first:last:step | t1,t2,...   -> OUTDIR/00000.png (frame number at 30 fps)
import bpy, bmesh, math, json, os, sys, random
from mathutils import Matrix, Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
MOUTH = json.load(open(HERE + '/mouth.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; COL = S.collection; random.seed(5)
pi = math.pi; sin = math.sin

# ---------- helpers ----------
def lin(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
MATS = {}
def mat(h, rough=.55, metal=0, emit=0):
    k = (h, rough, metal, emit)
    if k not in MATS:
        m = bpy.data.materials.new(h); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(h); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit: b.inputs['Emission Color'].default_value = lin(h); b.inputs['Emission Strength'].default_value = emit
        MATS[k] = m
    return MATS[k]
def link(me, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    o = bpy.data.objects.new('o', me); COL.objects.link(o)
    if m and not me.materials: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def empty(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new('e', None); COL.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
CACHE = {}
def rbox(size, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=4, taper=1):
    k = (tuple(size), r, m.name, m.roughness if 0 else id(m), seg, taper)
    if k not in CACHE:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            f = taper if v.co.z > 0 else 1
            v.co = Vector((v.co.x * size[0] * f, v.co.y * size[1] * f, v.co.z * size[2]))
        if r: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, min(size) * .49), segments=seg, profile=.5, affect='EDGES')
        me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); CACHE[k] = me
    return link(CACHE[k], m, parent, loc, rot)
def outline_plate(pts, depth, m, parent, loc, rot=(0, 0, 0)):
    """Flat shape in XZ, front face at y=0, extruded backwards."""
    bm = bmesh.new(); a = [bm.verts.new((x, 0, z)) for x, z in pts]; b = [bm.verts.new((x, depth, z)) for x, z in pts]
    bm.faces.new(a); bm.faces.new(b[::-1]); n = len(pts)
    for i in range(n): bm.faces.new((a[i], b[i], b[(i+1) % n], a[(i+1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free()
    return link(me, m, parent, loc, rot, smooth=False)
def rrect(w, h, r, cz=0, corners=(1, 1, 1, 1), n=7):
    p = []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):   # TR TL BL BR
        R = r if corners[i] else .001
        for j in range(n if corners[i] else 1):
            a = i * pi/2 + (j / (n-1) * pi/2 if corners[i] else pi/4)
            p.append((sx * (w/2 - R) + R * math.cos(a), cz + sz * (h/2 - R) + R * math.sin(a)))
    return p
def plate(w, h, r, depth, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), cz=0, corners=(1, 1, 1, 1)):
    return outline_plate(rrect(w, h, r, cz, corners), depth, m, parent, loc, rot)
def cyl(r, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, n=28):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    e = [x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > .8]
    bmesh.ops.bevel(bm, geom=e, offset=min(.012, h * .2, r * .3), segments=2, affect='EDGES')
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); return link(me, m, parent, loc, rot)
def ball(r, m, parent=None, loc=(0, 0, 0), scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=r)
    me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); o = link(me, m, parent, loc); o.scale = scale; return o
FONT = {k: bpy.data.fonts.load(f'{HERE}/fonts/russo-{k}.ttf') for k in ('cyr', 'lat')}
def text(s, size, m, parent, loc, rot=(pi/2, 0, 0), font='cyr', ext=.004):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = FONT[font]; c.size = size; c.extrude = ext
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m)
    o = bpy.data.objects.new('t', c); COL.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def hide(o, h):
    for x in [o, *o.children_recursive]: x.hide_render = h

# ---------- palette ----------
GREEN = '1F4A3C'; GREEN2 = '2C6350'; BURG = '7A2233'; OCHRE = 'D2933A'; CREAM = 'F0E2C4'; WOOD = 'A9703F'; WOOD2 = '7D4E2B'; CARD = 'C79A63'
METAL = mat('AEB2B0', .32, .75); DARKM = mat('3B3D42', .4, .6); BRASS = mat('C99A45', .3, .8); BLACK = mat('17131A', .6); WHITE = mat('F7F3EA', .5)

# ---------- props ----------
def engine(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1, cover=BURG):
    e = empty(parent, loc, rot); e.scale = (s, s, s)
    rbox((.62, .4, .34), .04, METAL, e, (0, 0, .27)); rbox((.54, .32, .12), .03, DARKM, e, (0, 0, .06))
    rbox((.6, .3, .15), .05, mat(cover, .35), e, (0, 0, .51))
    for i in range(4): cyl(.035, .05, BLACK, e, (-.21 + i*.14, 0, .6)); cyl(.032, .2, mat('8C6B4F', .4, .5), e, (-.21 + i*.14, -.25, .32), (.9, 0, 0))
    cyl(.045, .56, mat('8C6B4F', .4, .5), e, (0, -.31, .23), (0, pi/2, 0))
    for y, z, r in ((-.08, .16, .11), (.1, .33, .075), (-.09, .42, .06)): cyl(r, .05, DARKM, e, (-.34, y, z), (0, pi/2, 0)); cyl(r*.4, .07, BRASS, e, (-.345, y, z), (0, pi/2, 0))
    return e
def gearbox(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    e = empty(parent, loc, rot); e.scale = (s, s, s)
    cyl(.27, .26, METAL, e, (-.22, 0, .27), (0, pi/2, 0), .2); rbox((.38, .34, .34), .06, METAL, e, (.08, 0, .25)); cyl(.12, .3, DARKM, e, (.36, 0, .25), (0, pi/2, 0), .07)
    for i in range(4): rbox((.02, .37, .37), .008, METAL, e, (-.03 + i*.08, 0, .25))
    rbox((.3, .26, .06), .02, mat(GREEN2, .4), e, (.08, 0, .04)); return e
def box(parent, loc, sz, rot=0):
    e = empty(parent, loc, (0, 0, rot)); w, d, h = sz
    rbox(sz, .015, mat(CARD, .8), e, (0, 0, h/2), seg=2); rbox((.07, d+.006, h+.006), .004, mat('E3C48F', .4), e, (0, 0, h/2), seg=1)
    plate(w*.32, h*.3, .01, .01, mat(CREAM), e, (w*.27, -d/2-.006, h*.35)); return e
def crate(parent, loc, sz, rot=0):
    e = empty(parent, loc, (0, 0, rot)); w, d, h = sz; rbox((w*.94, d*.94, h*.96), .01, mat(WOOD2, .8), e, (0, 0, h/2), seg=1)
    for i in range(3): rbox((w, d, h*.27), .012, mat(WOOD, .7), e, (0, 0, h*(.17+.33*i)), seg=2)
    for x in (-1, 1): rbox((.06, d+.03, h), .01, mat('B98150', .7), e, (x*(w/2-.05), 0, h/2), seg=2)
    return e
def rack(x, y, rot=0, w=1.7, fill=0):
    e = empty(None, (x, y, 0), (0, 0, rot)); rnd = random.Random(fill)
    for a in (-1, 1):
        for b in (-1, 1): rbox((.07, .07, 3.5), .012, mat(BURG, .4), e, (a*w/2, b*.3, 1.75), seg=2)
    for i, z in enumerate((.12, 1.02, 1.92, 2.82)):
        rbox((w, .7, .06), .012, mat(OCHRE, .5), e, (0, 0, z), seg=2); z += .03; p = -w/2+.12; k = (i+fill) % 3
        if k == 0: engine(e, (-.38, -.02, z), (0, 0, .15), .95, (BURG, GREEN2, OCHRE)[(i+fill) % 3 if 0 else fill % 3]); box(e, (.42, 0, z), (.5, .45, .42), .06)
        elif k == 1: crate(e, (-.4, 0, z), (.66, .5, .5), .04); gearbox(e, (.36, 0, z), (0, 0, -.2))
        else:
            box(e, (-.5, 0, z), (.5, .5, .4), -.05); box(e, (-.46, 0, z+.4), (.36, .36, .24), .15); engine(e, (.3, 0, z), (0, 0, -.12), .9, GREEN2)
    return e

# ---------- warehouse ----------
WALL = mat(GREEN, .75); YB = 5.0; HW = .55; HD = 2.15
DX, CX = 1.35, -1.75     # exit door, store-room door
rbox((14, 16, .1), 0, mat('8A6A4E', .6), None, (0, 0, -.05))
for i in range(-6, 7): rbox((.015, 16, .004), 0, mat('6E523B', .7), None, (i*.9, 0, .001))
for a in (-1, 1): rbox((.09, 9, .005), 0, mat(OCHRE, .6), None, (a*1.35+.0, 1.6, .003))
def wall(x0, x1, z0, z1): rbox((x1-x0, .16, z1-z0), 0, WALL, None, ((x0+x1)/2, YB+.08, (z0+z1)/2))
wall(-7, CX-HW, 0, HD); wall(CX+HW, DX-HW, 0, HD); wall(DX+HW, 7, 0, HD); wall(-7, 7, HD, 10)
for a, b in ((-7, CX-HW), (CX+HW, DX-HW), (DX+HW, 7)): rbox((b-a, .04, .9), .01, mat('17382E', .6), None, ((a+b)/2, YB-.02, .45)); rbox((b-a, .06, .05), .015, mat(WOOD, .5), None, ((a+b)/2, YB-.03, .92))
for s in (-1, 1): rbox((.1, 14, 10), 0, WALL, None, (s*4.4, 0, 5))
for x in (-3.2, 0, 3.2): rbox((.18, 12, .2), .03, mat(WOOD2, .6), None, (x, 0, 4.6))
def doorway(x, leaf, label, lit):
    for s in (-1, 1): rbox((.1, .3, HD+.1), .02, mat(WOOD, .5), None, (x+s*(HW+.02), YB, (HD+.1)/2))
    rbox((2*HW+.24, .3, .12), .02, mat(WOOD, .5), None, (x, YB, HD+.05))
    p = empty(None, (x-HW, YB-.02, 0)); d = rbox((2*HW-.02, .06, HD-.02), .015, mat(leaf, .5), p, (HW, 0, HD/2))
    for z in (.55, 1.5): rbox((.74, .08, .62), .03, mat(leaf, .45), p, (HW, 0, z))
    ball(.045, BRASS, p, (2*HW-.12, -.07, 1.02)); plate(.8, .2, .03, .03, mat(CREAM), None, (x, YB-.17, HD+.05+.22)); text(label, .12, mat('3A1A20'), None, (x, YB-.175, HD+.27))
    return p
DOOR = doorway(DX, OCHRE, 'ВЫХОД', 1); CLOSET = doorway(CX, BURG, 'ПОДСОБКА', 0)
rbox((3, .05, 3), 0, mat('FFDFA6', emit=2.2), None, (DX, YB+1.3, 1.5))
for s in (-1, 1): rbox((.05, 1.3, 2.6), 0, mat(WOOD2, .8), None, (CX+s*.75, YB+.8, 1.3))
rbox((1.6, .05, 2.6), 0, mat('5B3A28', .8), None, (CX, YB+1.45, 1.3)); rbox((1.6, 1.3, .05), 0, mat(WOOD2, .8), None, (CX, YB+.8, 2.6))
rbox((1.5, .35, .05), .01, mat(WOOD), None, (CX, YB+1.25, 1.75))
for x, c in ((-.45, GREEN2), (-.2, OCHRE), (.35, BURG)): cyl(.09, .26, mat(c, .4), None, (CX+x, YB+1.2, 1.9))
cyl(.02, 1.6, mat(WOOD), None, (CX+.45, YB+.6, .85), (.12, .1, 0)); rbox((.2, .1, .2), .04, mat(CREAM, .9), None, (CX+.52, YB+.52, .1))
rack(-3.15, 4.0, .0, fill=0, w=1.6); rack(3.1, 4.3, 0, fill=1); rack(-3.75, 1.5, pi/2, fill=2); rack(3.75, 1.6, -pi/2, fill=0); rack(3.75, -.6, -pi/2, fill=1); rack(-3.75, -.7, pi/2, fill=0)
crate(None, (-.2, 4.5, 0), (.75, .6, .55)); box(None, (-.25, 4.5, .55), (.5, .45, .4), .2); gearbox(None, (-.95+.05, 4.35, 0), (0, 0, .3), 1.1)
# the S.MOTORS sign: dark panel, white glowing frame, top-left and bottom-right corners rounded
SG = empty(None, (-.2, YB-.1, 3.02)); GLOW = mat('FFFFFF', emit=3)
SIGNBG = mat('0B0C10', .9); SIGNBG.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
K = (0, 1, 0, 1); plate(2.3, .74, .22, .05, SIGNBG, SG, (0, 0, 0), corners=K)
o_, i_ = rrect(2.12, .56, .17, 0, K), rrect(2.05, .49, .14, 0, K)
bm = bmesh.new(); A = [bm.verts.new((x, -.02, z)) for x, z in o_]; B = [bm.verts.new((x, -.02, z)) for x, z in i_]
for q in range(len(A)): r = (q+1) % len(A); bm.faces.new((A[q], A[r], B[r], B[q]))
me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); link(me, GLOW, SG, smooth=False)
text('S.MOTORS', .33, GLOW, SG, (0, -.02, -.01), font='lat')
for x, y in ((-1.3, 1.6), (1.4, 1.2), (0, 3.6)):
    cyl(.01, 1.6, BLACK, None, (x, y, 4.1)); cyl(.3, .22, mat(GREEN2, .35), None, (x, y, 3.3), r2=.07); ball(.1, mat('FFD48A', emit=9), None, (x, y, 3.2))
# packing table
TABLE = empty(None, (0, 0, 0)); rbox((2.5, .75, .08), .025, mat(WOOD, .5), TABLE, (0, 0, .74))
for x in (-1.12, 1.12):
    for y in (-.28, .28): rbox((.09, .09, .7), .015, mat(WOOD2, .6), TABLE, (x, y, .35))
rbox((2.2, .5, .05), .01, mat(WOOD2), TABLE, (0, 0, .2)); box(TABLE, (-.5, 0, .22), (.5, .4, .3)); crate(TABLE, (.45, 0, .22), (.6, .4, .34))
TPROP = empty(TABLE); gearbox(TPROP, (-.82, -.05, .78), (0, 0, .35), .72); box(TPROP, (.85, -.02, .78), (.5, .4, .27), -.12)
tp = empty(TPROP, (.42, -.2, .78)); cyl(.08, .05, mat(OCHRE, .3), tp, (0, 0, .03)); cyl(.045, .052, mat(CREAM), tp, (0, 0, .031))
# stacks of orders; n visible sheets grows through the video
PAPERS = []
STACK = empty(None, (0, 0, .78))
for i in range(26):
    p = rbox((.34, .25, .017), .003, mat((CREAM, 'FFFDF5', 'F3D9D0')[i % 3], .8), STACK, (random.uniform(-.018, .018), random.uniform(-.015, .015), .01+i*.018), (0, 0, random.uniform(-.13, .13)), seg=1); PAPERS.append(p)
TAG = empty(STACK); plate(.36, .15, .02, .01, mat(BURG), TAG, (0, -.155, 0)); text('ЗАЯВКИ', .078, mat(CREAM), TAG, (0, -.158, 0))
def papers(n):
    for i, p in enumerate(PAPERS): p.hide_render = i >= n
    hide(TAG, n < 9); TAG.location = (0, 0, n*.018*.5)
CARRY = empty(); engine(CARRY, (0, 0, 0), s=1.15); rbox((1.0, .5, .05), .015, mat(WOOD), CARRY, (0, 0, -.02))
WRENCH = empty(); rbox((.05, .025, .4), .012, METAL, WRENCH, (0, 0, .1)); rbox((.13, .03, .09), .02, METAL, WRENCH, (0, 0, .32)); rbox((.045, .04, .08), 0, mat(BURG), WRENCH, (0, 0, .36))

# ---------- characters ----------
UZ = Vector((0, 0, 1))
def tube(o, a, b, r):
    d = b - a; o.matrix_world = Matrix.LocRotScale((a+b)/2, d.to_track_quat('Z', 'Y'), (r, r, d.length))
class Limb:
    def __init__(s, m, r, l1, l2, r2=None):
        s.r, s.l1, s.l2 = r, l1, l2; s.t = [cyl(1, 1, m, n=20) for _ in (0, 1)]; s.j = [ball(1, m), ball(1, m)]
    def pose(s, a, c, pole):
        d = c - a; L = min(d.length, (s.l1+s.l2)*.999); u = d.normalized(); c = a + u*L
        x = (s.l1**2 - s.l2**2 + L*L)/(2*L); h = math.sqrt(max(0, s.l1**2 - x*x)); p = (pole - u*pole.dot(u)); p = p.normalized() if p.length > 1e-4 else Vector((0, 1, 0))
        e = a + u*x + p*h; tube(s.t[0], a, e, s.r); tube(s.t[1], e, c, s.r)
        for o, q in zip(s.j, (a, e)): o.matrix_world = Matrix.LocRotScale(q, None, (s.r,)*3)
        return c, (c-e).normalized()
class Char:
    def __init__(s, kind, skin, sleeve, pants, shoe, wide=1.0, tall=0.0):
        s.kind = kind; s.w = wide; s.sk = SK = mat(skin, .55); s.root = R = empty(); s.hz = .56+tall; s.body = B = empty(R, (0, 0, s.hz))
        s.sh = .43; W = .52*wide; suit = mat(sleeve, .7); pm = mat(pants, .7)
        rbox((W, .36*wide, .56), .13, suit, B, (0, 0, .25), taper=.9); rbox((W*.97, .35*wide, .2), .08, pm, B, (0, 0, .02))
        rbox((.2, .2, .14), .05, SK, B, (0, 0, .53)); s.head = H = empty(B, (0, 0, .56))
        F = -.29; rbox((.66, .56, .6), .15, SK, H, (0, 0, .3), seg=6)
        for a in (-1, 1): rbox((.07, .13, .16), .034, SK, H, (a*.345, .02, .27))
        s.eyes = []
        for a in (-1, 1):
            e = empty(H, (a*.145, F, .335)); plate(.2, .17, .055, .06, WHITE, e); i = empty(e)
            cyl(.056, .012, mat('6F8A74', .4), i, (0, -.004, 0), (pi/2, 0, 0)); cyl(.029, .012, BLACK, i, (0, -.010, 0), (pi/2, 0, 0)); ball(.010, mat('FFFFFF', emit=1), i, (-.018, -.017, .02))
            lid = plate(.216, .19, .055, .07, mat(skin, .5), e, (0, -.024, .098), cz=-.095)
            s.eyes.append((i, lid))
        s.mouth = empty(H, (0, F-.004, .125)); plate(.19, .15, .06, .05, BLACK, s.mouth); s.teeth = plate(.13, .032, .012, .02, WHITE, s.mouth, (0, -.004, .05)); s.tongue = plate(.11, .045, .022, .02, mat('B4454C'), s.mouth, (0, -.003, -.043))
        s.grin = empty(H, (0, F-.006, .15)); g = lambda r, k: [(r*math.cos(t), k*math.sin(t)) for t in [pi+pi*q/16 for q in range(17)]]
        outline_plate(g(.145, .115), .05, BLACK, s.grin, (0, 0, .01)); outline_plate(g(.125, .085), .03, WHITE, s.grin, (0, -.004, .0))
        hair = dict(A='6B625C', B='C4602A', M='2A1C22')[kind]; HM = mat(hair, .5)
        s.brows = [rbox((.19, .035, .038 if kind != 'A' else .055), .017, HM, H, (a*.145, F-.02, .475)) for a in (-1, 1)]
        s.arms = [Limb(suit, .068*(1+.12*(wide-1)*5), .25, .25) for _ in (0, 1)]; s.legs = [Limb(pm, .095*wide, .26+tall/2, .26+tall/2) for _ in (0, 1)]
        s.hands = [];
        for a in (-1, 1):
            h = empty(); rbox((.12, .1, .14), .045, SK, h, (0, 0, .04)); rbox((.045, .05, .1), .021, SK, h, (a*-.07, -.02, .03), (0, a*-.5, 0)); cyl(.076, .05, mat(CREAM if kind == 'M' else OCHRE, .6), h, (0, 0, -.05)); s.hands.append(h)
        s.feet = [];
        for a in (-1, 1): f = empty(); rbox((.17, .3, .13), .055, mat(shoe, .4), f, (0, -.05, .065)); s.feet.append(f)
        y = -.18*wide
        if kind in 'AB':
            c = mat(pants, .7); rbox((W*.62, .05, .3), .02, c, B, (0, y-.002, .27)); rbox((W*.36, .03, .12), .012, mat(CREAM if 0 else pants, .5), B, (0, y-.03, .22))
            for a in (-1, 1): rbox((.065, .39*wide, .05), .02, c, B, (a*W*.27, 0, .515)); rbox((.065, .04, .2), .015, c, B, (a*W*.27, y+.004, .43)); cyl(.026, .02, BRASS, B, (a*W*.27, y-.022, .39), (pi/2, 0, 0))
            plate(.15, .066, .012, .015, mat(CREAM), B, (.0, y-.055, .335)); text('РИК' if kind == 'A' else 'СКЛАД', .05 if kind == 'A' else .034, mat('3A1A20'), B, (0, y-.057, .335), ext=.002)
        if kind == 'A':
            m = mat(OCHRE, .85); rbox((.7, .62, .3), .145, m, H, (0, .01, .57), seg=6); rbox((.73, .65, .11), .05, mat('B4772A', .85), H, (0, .0, .485)); ball(.075, mat(CREAM, .9), H, (0, 0, .75))
            for a in (-1, 1): rbox((.2, .08, .085), .04, HM, H, (a*.085, F-.02, .205), (0, a*.28, 0))
            ball(.05, mat('D98F70'), H, (0, F-.02, .26), (1.15, .9, .9))
            for b in s.brows: b.location.z = .44
        if kind == 'B':
            rbox((.71, .6, .2), .095, HM, H, (0, .02, .59), seg=6); rbox((.7, .3, .42), .12, HM, H, (0, .17, .43), seg=5)
            for x, z, r in ((-.2, .6, .5), (.0, .64, .2), (.2, .61, -.35)): rbox((.27, .22, .17), .075, HM, H, (x, -.21, z), (0, r, 0))
            rbox((.16, .16, .22), .07, HM, H, (.1, .05, .72), (.1, .5, 0))
            for a in (-1, 1):
                for x, z in ((.18, .2), (.23, .225), (.25, .18)): cyl(.011, .01, mat('B8683F'), H, (a*x, F-.002, z), (pi/2, 0, 0), n=10)
        if kind == 'M':
            rbox((.7, .58, .2), .09, HM, H, (0, .03, .57), seg=6); rbox((.7, .24, .36), .1, HM, H, (0, .2, .42), seg=5); rbox((.62, .34, .22), .1, HM, H, (.03, -.14, .68), (.25, -.16, 0), seg=6)
            plate(.2, .38, .01, .03, mat(CREAM), B, (0, y-.012, .34)); rbox((.075, .03, .3), .014, mat(OCHRE, .45), B, (0, y-.03, .31)); rbox((.09, .05, .07), .02, mat(OCHRE, .45), B, (0, y-.03, .47))
            for a in (-1, 1): rbox((.1, .035, .36), .012, mat('8E2C40', .6), B, (a*.115, y-.018, .34), (0, a*.2, 0))
            for z in (.05, .13): cyl(.02, .02, BRASS, B, (.05, y-.02, z), (pi/2, 0, 0))
            rbox((.1, .03, .06), .01, mat(OCHRE), B, (.19, y-.01, .4))
            s.phone = P = empty(); rbox((.02, .02, .2), .008, BLACK, P, (0, 0, .1)); plate(.19, .34, .03, .025, mat('26242C', .3), P, (0, .0, .36)); s.screen = plate(.17, .31, .022, .004, mat('BFE3E8', emit=1.1), P, (0, .026, .36))
            cyl(.028, .02, mat('0A0A0C', .15), P, (.05, -.005, .47), (pi/2, 0, 0)); cyl(.022, .02, mat('0A0A0C', .15), P, (.05, -.005, .41), (pi/2, 0, 0))
            bm = bmesh.new(); v = [[bm.verts.new((R_*math.cos(q*pi/12), -.02, .62+R_*math.sin(q*pi/12))) for q in range(24)] for R_ in (.075, .115)]
            for q in range(24): bm.faces.new((v[0][q], v[0][(q+1) % 24], v[1][(q+1) % 24], v[1][q]))
            me = bpy.data.meshes.new('ring'); bm.to_mesh(me); bm.free(); link(me, mat('FFF3D6', emit=8), P, smooth=False); link(me.copy(), None, P, (0, .03, 0), smooth=False)
    def objs(s):
        r = [s.root, *s.hands, *s.feet]; r += [s.phone] if s.kind == 'M' else []
        for l in s.arms+s.legs: r += l.t+l.j
        return r
    def show(s, v):
        for o in s.objs(): hide(o, not v)
    def pose(s, pos=(0, 0, 0), rot=0, head=(0, 0, 0), look=(0, 0), lid=.42, low=0, brow=(0, 0), mouth=0, wide=1, grin=0, L=(-.33, -.12, .55), R=(.33, -.12, .55), walk=None, lean=(0, 0), bob=0, phone=None, t=0, stride=.22, sit=None):
        """L/R are hand targets in body space, metres (x right on screen, y<0 forward, z from floor)."""
        z = bob
        if walk is not None: z += abs(math.sin(walk*2*pi))*.035
        s.root.location = Vector(pos)+Vector((0, 0, z)); s.root.rotation_euler = (0, 0, rot); s.body.rotation_euler = (lean[0], lean[1], 0)
        s.head.rotation_euler = (head[1], head[2], head[0]); bl = (t*.37 + ord(s.kind)*.31) % 1; blink = 1 if bl < .045 else 0
        for i, l in s.eyes: i.location = (look[0]*.05, 0, look[1]*.035-.012); l.scale.z = max(.03, 1.0 if blink else lid+low*.08)
        for b, a in zip(s.brows, (-1, 1)): b.rotation_euler = (0, a*brow[0], 0); b.location.z = (.455 if s.kind == 'A' else .478)+brow[1]*.05
        s.mouth.scale = (wide, 1, .13+.95*mouth); hide(s.mouth, bool(grin)); hide(s.grin, not grin); s.grin.scale = (grin or 1, 1, grin or 1)
        for o in (s.teeth, s.tongue): o.hide_render = bool(grin) or mouth < .22
        M = Matrix.LocRotScale(s.root.location, Euler((0, 0, rot)), None); BM = M @ Matrix.Translation((0, 0, s.hz)) @ Euler((lean[0], lean[1], 0)).to_matrix().to_4x4(); Q = M.to_3x3()
        out = []
        for k, a, tg in ((0, -1, L), (1, 1, R)):
            sh = BM @ Vector((a*.235*s.w, 0, s.sh)); hd, d = s.arms[k].pose(sh, M @ Vector(tg), Q @ Vector((a*.7, .5, -.6)))
            s.hands[k].matrix_world = Matrix.LocRotScale(hd, d.to_track_quat('Z', 'Y') @ Euler((0, 0, 0)).to_quaternion(), None); out.append(hd)
            fy, fz = 0, 0
            if walk is not None: ph = walk*2*pi+(pi if k else 0); fy = -stride*math.cos(ph); fz = max(0, math.sin(ph))*.13
            if sit is not None: fy = -.42; fz = .22+.09*sin(sit+k*pi)
            G = Matrix.LocRotScale(Vector(pos), Euler((0, 0, rot)), None); ft = G @ Vector((a*.125*s.w, fy, fz))
            s.legs[k].pose(BM @ Vector((a*.12*s.w, 0, 0)), ft+Vector((0, 0, .08)), Q @ Vector((0, -1, 0))); s.feet[k].matrix_world = Matrix.LocRotScale(ft, Euler((-fz*1.5, 0, rot)), None)
        if s.kind == 'M':
            s.phone.location = out[1]; s.phone.rotation_euler = phone or (0, 0, rot+pi)
        return out
A = Char('A', 'E0A07C', 'E9D7B0', BURG, '3C2A22', 1.18); B = Char('B', 'F0BC98', OCHRE, GREEN2, '3C2A22', .92, .1); M = Char('M', 'EFB692', '5E1C30', '3E1424', '1D1216', .95, .08)
# facing: phone front (lens) is its -Y side; the screen is on +Y.

# ---------- light and camera ----------
W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; W_.node_tree.nodes['Background'].inputs[0].default_value = lin('8C7F9E'); W_.node_tree.nodes['Background'].inputs[1].default_value = .42
def area(loc, tgt, size, power, col):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = lin(col)[:3]; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
KEY = area((-2.6, -3.2, 4.2), (0, .8, 1), 1.6, 330, 'FFD9A8'); RIM = area((2.4, 3.4, 3.9), (0, .6, 1.2), 1.0, 190, 'FFB46B'); FILL = area((3, -3.5, 2.2), (0, .8, 1), 2.2, 70, 'B7C8FF')
BACK = area((0, 2.2, 4.4), (0, 4.8, 1.2), 2.2, 170, 'FFCB8C'); PL = area((0, 0, 1), (0, 1, 1), .25, 0, 'FFF0D0')
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new('c'); CAM = bpy.data.objects.new('c', cd); COL.objects.link(CAM); S.camera = CAM; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.6
def cam(p0, t0, p1, t1, lens, u, tilt=0, focus=None):
    p = Vector(p0).lerp(Vector(p1), u); q = Vector(t0).lerp(Vector(t1), u); CAM.location = p; CAM.rotation_euler = ((q-p).to_track_quat('-Z', 'Y') @ Euler((0, 0, tilt)).to_quaternion()).to_euler(); cd.lens = lens
    cd.dof.focus_distance = (Vector(focus or q)-p).length

# ---------- shots ----------
CUTS = [0, 1.55, 2.85, 4.55, 5.0, 5.94, 6.92, 8.35, 9.62, 10.6, 12.95, 13.95, 15.58, 17.6]
ease = lambda x: (lambda c: c*c*(3-2*c))(max(0, min(1, x)))
def ramp(t, a, b): return ease((t-a)/(b-a))
def mv(s, f): a = MOUTH[s]; return a[min(f, len(a)-1)]
PA, PB = (-.62, .72, 0), (.62, .74, 0)
REST_A = dict(L=(-.36, -.42, .86), R=(.22, -.45, .86)); REST_B = dict(L=(-.24, -.45, .86), R=(.36, -.42, .86))
def film(t, **k):   # manager walking with the phone held out in front
    return dict(dict(R=(.17, -.5, 1.02+.02*sin(t*9)), L=(-.36, -.1+.1*sin(t*12), .62), grin=1.05, lid=.2, brow=(-.15, .7), walk=t*2.0), **k)
def frame(f):
    t = f/FPS; n = max(i for i, c in enumerate(CUTS[:-1]) if t >= c-1e-6); a, b = CUTS[n], CUTS[n+1]; u = (t-a)/(b-a)
    ma, mb = mv('A', f), mv('B', f); wa, wb = 1-.25*sin(f*1.9)*ma, 1-.25*sin(f*1.7)*mb; nod = .05*sin(t*11)
    for c in (A, B, M): c.show(True)
    hide(TABLE, False); hide(STACK, False); hide(CARRY, True); hide(WRENCH, True); PL.data.energy = 0
    DOOR.rotation_euler = (0, 0, -1.75); CLOSET.rotation_euler = (0, 0, 0); STACK.location = (.02, -.08, .78); papers(12); br = .008*sin(t*3)
    aim(KEY, (-2.6, -3.2, 4.2), (0, .8, 1)); KEY.data.energy = 330; RIM.data.energy = 190
    if n == 0:      # wide: he walks in
        papers(4); DOOR.rotation_euler = (0, 0, -1.75*ramp(t, 0, .3))
        k = u; p = Vector((DX, 5.6, 0)).lerp(Vector((.28, 1.5, 0)), k); M.pose(p, -.29, t=t, **film(t, L=(-.25, -.3, .85)))
        hh = ramp(t, .5, .85); A.pose((-.78, .72, 0), .1, head=(.55*hh+.1, .1-.1*hh, 0), look=(.9*hh, -.5+.7*hh), lid=.45, brow=(.1, 0), bob=br, t=t, **REST_A); B.pose((.8, .74, 0), -.1, head=(-.5*hh-.1, .12-.12*hh, 0), look=(-.9*hh, -.5+.7*hh), lid=.35, brow=(-.1, .2), bob=-br, t=t+.3, **REST_B)
        cam((-1.2, -4.6, 2.05), (.12, 1, 1.5), (-1.0, -3.7, 2.0), (.12, 1, 1.45), 36, ease(u), .02, (0, .8, 1.2))
    elif n == 1:    # slams a stack of orders on the table
        hit = 1.95; k = ramp(t, 1.6, hit) if t < hit else 1; papers(24); ay = ramp(t, 2.25, 2.5)
        z = 1.42-.62*k; STACK.location = (.0, -.1, max(.78, z-.02)); shake = .03*math.exp(-(t-hit)*14)*sin((t-hit)*70) if t > hit else 0
        M.pose((0, .78, 0), 0, head=(0, .12-.12*ay, .06*sin(t*7)), look=(0, -.4+.6*ay), t=t+.5, grin=1.05+.12*ay, lid=.22, brow=(-.2, .7), lean=(.12*k*(1-ay), 0), L=(-.2-.1*ay, -.62, max(.86, z+.1)+.0), R=(.24+.12*ay, -.62+.14*ay, max(.86, z+.1)+.36*ay))
        for c, P, s, tt in ((A, (-.86, .8, 0), 1, REST_A), (B, (.88, .82, 0), -1, REST_B)): c.pose(P, s*.3, head=(s*.42, 0, 0), look=(s*.9, -.5), lid=.4 if t < hit else .2, brow=(-.2*s*s, .3), bob=abs(shake)*2, t=0.3, **tt)
        cam((.0, -2.6, 1.5+shake), (0, .6, 1.33+shake), (.05, -2.25, 1.48+shake), (0, .6, 1.33+shake), 34, u, -.03, (0, .6, 1.3))
    elif n == 2:    # A: Запрём его в подсобке!
        p = Vector((.62, 1.9, 0)).lerp(Vector((DX, 5.4, 0)), u); M.pose(p, pi-.27, t=t, **film(t))
        A.pose((-.32, .72, 0), .28, head=(.22+nod*ma, .02+.1*ma, -.08), look=(.95 if t < 3.5 or t > 4.2 else -.1, .1), lid=.5, low=.3, brow=(.28, -.25), mouth=ma, wide=wa, lean=(.12, .08), bob=br, t=t, L=(-.38, -.42, .86), R=(.3+.05*ma, -.46, .9+.08*ma))
        B.show(False)
        cam((-.3, -1.75, 1.46), (-.02, .7, 1.33), (-.32, -1.5, 1.44), (-.04, .7, 1.33), 36, u, -.04, (-.3, .45, 1.3))
    elif n == 3:    # B: Запрём его...
        M.show(False); B.pose((.3, .72, 0), -.3, head=(-.16, -.04, .1), look=(-.75, .1), lid=.12, brow=(-.3, .9), mouth=mb, wide=wb, t=.2, bob=.02*mb, L=(-.4, -.36, 1.05), R=(.42, -.36, 1.05))
        A.pose((-.8, .8, 0), .5, head=(.3, 0, 0), look=(.8, .1), lid=.5, brow=(.2, 0), t=t, **REST_A)
        cam((-.25, -1.6, 1.45), (.1, .7, 1.42), (-.2, -1.45, 1.45), (.12, .7, 1.42), 38, u, .04, (.3, .45, 1.4))
    elif n == 4:    # ...в подсобке?!  literal store room
        A.show(False); B.show(False); hide(TABLE, True); hide(STACK, True); sl = ramp(t, 5.68, 5.82); CLOSET.rotation_euler = (0, 0, -1.9*(1-sl)); PL.data.energy = 9; aim(PL, (CX+.1, YB+.18, 1.75), (CX, YB+.7, 1.3))
        M.pose((CX-.04, YB+.68, 0), 0, head=(.12*sin(t*8), 0, .1*sin(t*10)), look=(.3, .2), grin=1.15, lid=.12, brow=(-.2, .8), t=.5, L=(-.32, -.3, 1.15+.09*sin(t*22)), R=(.22, -.42, .98), phone=(0, .1, -.5))
        aim(KEY, (CX-1.2, 1.6, 3), (CX, 5, 1.2)); KEY.data.energy = 130
        cam((CX+.35, 1.7, 1.5), (CX+.02, YB, 1.36), (CX+.25, 2.1, 1.48), (CX+.02, YB, 1.36), 40, ease(u), .03, (CX, YB+.4, 1.3))
    elif n == 5:    # B: Хватит, Рик,
        p = Vector((-1.6, 3.4, 0)).lerp(Vector((.0, 3.0, 0)), u); M.pose(p, pi/2-.3, t=t, **film(t))
        w = sin((t-a)*15); B.pose((.3, .72, 0), -.42, head=(-.2+.1*w*mb, .02, -.05), look=(-.8, .05), lid=.4, brow=(.25, -.1), mouth=mb, wide=wb, t=.3, L=(-.3+.1*w, -.5, 1.02), R=(.36, -.42, .86))
        A.pose((-.6, .6, 0), .8, head=(.35, 0, 0), look=(.6, .2), lid=.45, brow=(-.1, .3), t=t, **REST_A)
        cam((-.15, -1.7, 1.45), (-.02, .7, 1.36), (-.05, -1.6, 1.45), (.02, .7, 1.36), 35, u, .02, (.3, .45, 1.4))
    elif n == 6:    # B: давай просто убьём его!  he keeps crossing behind them
        d = 1 if (t-a) < .78 else -1; x = -1.9+(t-a)/.78*3.5 if d > 0 else 1.6-((t-a)-.78)/.65*2.6
        M.pose((x, 1.7, 0), d*pi/2-.25*d, t=t, head=(-.5*d, 0, 0), **film(t, walk=t*2.6)); lk = max(-1, min(1, x))
        A.pose((-.84, .72, 0), .15, head=(.5*lk*.4+.25, 0, 0), look=(lk, .3), lid=.45, brow=(.2, 0), t=.4, bob=br, **REST_A)
        B.pose((.84, .74, 0), -.28, head=(-.32+.1*sin(t*10)*mb, -.03, .04), look=(-.6, .0), lid=.3, brow=(.3, .1), mouth=mb, wide=wb, t=.4, bob=.02*mb, L=(-.3, -.5, 1.0+.12*mb), R=(.4, -.45, 1.0+.12*mb))
        cam((-.1, -3.35, 1.7), (0, .8, 1.36), (.1, -3.2, 1.7), (0, .8, 1.36), 35, u, -.025, (0, .55, 1.3))
    elif n == 7:    # A: Давай просто убьём его,
        M.pose(Vector((DX, 5.4, 0)).lerp(Vector((.75, 2.6, 0)), u), -.2, t=t, **film(t)); B.show(False)
        A.pose((-.18, .72, 0), .06, head=(.1+nod*ma, .03, .05), look=(.35, 0), lid=.55, low=.4, brow=(.3, -.35), mouth=ma, wide=wa, t=.4, L=(-.38, -.42, .86), R=(.36, -.42, .86))
        cam((.1, -1.55, 1.38), (-.02, .7, 1.33), (.0, -1.2, 1.36), (-.06, .7, 1.33), 36, ease(u), .035, (-.18, .42, 1.3))
    elif n == 8:    # ...и всё.  wrench in the palm, low angle
        M.show(False); hide(WRENCH, False); hide(TABLE, True); hide(STACK, True); h = abs(sin((t-9.72)*pi/.37))
        r = A.pose((-.22, .72, 0), .12, head=(.08, .1, 0), look=(.55, -.1), lid=.52, low=.4, brow=(.32, -.35), mouth=ma, wide=wa, t=.4, L=(-.08, -.45, .84), R=(.3, -.42, .86+.1*h))
        WRENCH.location = r[1]; WRENCH.rotation_euler = (.5, -1.45+.35*h, 0)
        B.pose((.66, .95, 0), -.45, head=(-.3, .05, .05), look=(-.7, -.5), lid=.18, brow=(-.3, .7), t=.4, L=(-.25, -.2, .6), R=(.33, -.1, .55))
        cam((.15, -1.9, .85), (.08, .7, 1.18), (.12, -1.75, .85), (.08, .7, 1.18), 32, u, -.04, (-.2, .45, 1.2))
    elif n == 9:    # B: Я не хочу мучиться всю дорогу  - they haul an engine, he films
        hide(TABLE, True); hide(STACK, True); hide(CARRY, False); x = .75-1.05*(t-a)*.55; w = (t-a)*1.65; y = 1.0; bb = abs(sin(w*2*pi))*.03
        CARRY.location = (x+.02, y-.1, .74+bb); CARRY.rotation_euler = (0, .03*sin(w*2*pi), 0)
        B.pose((x-.72, y, 0), .62, head=(-.42+.08*nod, -.04, .06), look=(-.2, .15), lid=.32, brow=(-.38, .4), mouth=mb, wide=wb, walk=w, t=t, lean=(-.08, 0), L=(-.05, -.42, .76+bb), R=(.42, -.24, .76+bb), stride=.14)
        A.pose((x+.78, y, 0), -.75, head=(.2, .05, -.06), look=(-.6, 0), lid=.55, low=.4, brow=(-.3, .1), walk=w+.5, t=t+.4, lean=(-.08, 0), L=(-.42, -.24, .76+bb), R=(.05, -.42, .76+bb), stride=.14)
        M.pose((x+.02, y-.06, .83+bb), 0, t=t+.6, head=(.1*sin(t*5), -.02, .07*sin(t*6)), look=(.4, .3), grin=1.15, lid=.14, brow=(-.2, .9), sit=t*8, L=(-.38, -.3, 1.2+.07*sin(t*16)), R=(.4, -.36, 1.1), phone=(0, .1, pi+.45))
        cx = x*.9+.02; cam((cx-.25, -3.5, 1.5), (cx, 1, 1.5), (cx-.2, -3.25, 1.45), (cx, 1, 1.5), 33, u, .03+.012*sin(w*4*pi), (x-.4, .7, 1.4))
    elif n == 10:   # с этим...   the manager blogging
        A.show(False); B.show(False); hide(STACK, True); hide(TABLE, True); PL.data.energy = 14; aim(PL, (.35, -.35, 1.75), (0, 1, 1.4)); g = sin(t*13)
        M.pose((0, 1.0, 0), .05, head=(.12*g, -.03, .14*sin(t*6.5)), look=(.55, .25), grin=1.2, lid=.14, brow=(-.22, .9+.2*g), t=.5, bob=.025*abs(g), lean=(0, .05*g), L=(-.36, -.38, 1.12+.05*g), R=(.42, -.46, 1.02), phone=(.0, .12, pi+.5))
        cam((-.2, -1.45, 1.45), (.08, .9, 1.4), (-.1, -1.15, 1.45), (.08, .9, 1.4), 36, u, -.05, (0, .7, 1.4))
    elif n == 11:   # B: ...балбесом конченым!
        M.pose((-1.1+1.0*u, 3.2, 0), pi/2-.4, t=t, **film(t)); k = ramp(t, 14.35, 14.6); sh = .012*mb*sin(t*80)
        A.pose((-.78, .8, 0), .5, head=(.25, .04+.1*k, 0), look=(.8, .1), lid=.5-.3*k, brow=(-.2*k, .5*k), t=.4, **REST_A)
        B.pose((.2, .72, 0), -.1, head=(-.05+.12*sin(t*9)*mb, -.1*mb, .05*sin(t*7)), look=(-.15, .2), lid=.16, brow=(.42, .1), mouth=min(1.25, mb*1.25), wide=wb*1.08, t=.4, bob=.02*mb, L=(-.42, -.32, 1.12+.12*mb), R=(.42, -.32, 1.12+.12*mb))
        cam((.02+sh, -1.75, 1.42), (.08, .7, 1.42), (.08+sh, -1.2, 1.4), (.14, .7, 1.42), 36, ease(u), .04, (.2, .42, 1.4))
    else:           # finale: he pops up between them with a selfie
        hide(TPROP, True); papers(26); STACK.location = (-.62, -.1, .78); t2 = min(t, 16.62); k = ramp(t2, 15.6, 15.95); ov = .06*sin(k*pi)
        M.pose((.05, .72, -.1-1.0*(1-k)+ov), 0, head=(0, -.02, .1), look=(.1, .15), grin=1.25, lid=.1, brow=(-.2, 1), t=.5, L=(-.42, -.25, 1.22), R=(.4, -.62, 1.3)); hide(M.phone, True)
        s = ramp(t2, 15.95, 16.3)
        A.pose((-.84, .85, 0), .12, head=(.5-.5*s, 0, .08), look=(.9-.9*s, .1), lid=.3+.28*s, low=.4*s, brow=(.1, -.2), t=.4, L=(-.36, -.1, .6), R=(.3, -.1, .6))
        B.pose((.88, .9, 0), -.12, head=(-.5+.5*s, 0, -.08), look=(-.9+.9*s, .1), lid=.15+.4*s, low=.4*s, brow=(-.15, .1), t=.4, L=(-.3, -.1, .6), R=(.36, -.1, .6))
        cam((.1, -2.75, 1.8), (.03, .8, 1.42), (.08, -2.6, 1.76), (.03, .8, 1.42), 31, ramp(t2, 15.58, 16.62), .07+.01*sin(t2*9), (0, .4, 1.4))

# ---------- render ----------
if __name__ == '__main__':
    out, scale, spp, spec = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    os.makedirs(out, exist_ok=True); r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, scale
    c = S.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 0; c.sample_clamp_indirect = 3; c.caustics_reflective = False; c.caustics_refractive = False
    r.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35
    r.image_settings.file_format = 'PNG'; r.image_settings.compression = 15
    if len(sys.argv) > 5: r.threads_mode = 'FIXED'; r.threads = int(sys.argv[5])
    if ':' in spec: x = [int(v) for v in spec.split(':')]; fr = range(*x)
    else: fr = [round(float(v)*FPS) for v in spec.split(',')]
    for f in fr:
        p = f'{out}/{f:05d}.png'
        if os.path.exists(p) and ':' in spec: continue
        frame(f); r.filepath = p; bpy.ops.render.render(write_still=True)
