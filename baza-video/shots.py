import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
PA=(-2.98,-.3,0);PB=(-1.82,0,0);PC=(-.62,.1,0);PD=(.62,.1,0);PE=(1.78,.05,0);PF=(2.90,-.15,0)
HOME=dict(A=(PA,50),B=(PB,15),C=(PC,0),D=(PD,0),E=(PE,-12),F=(PF,-35))
def chairs(hide=''):
    for k,(p,y) in HOME.items():
        if k in hide: continue
        if k in SEAT: p,y=SEAT[k]
        o=rot(z=y)@V((0,.06,0)); chair((p[0]+o.x,p[1]+o.y,0),y,'#b9793f' if k=='A' else '#7f0c22',CH[k]['w'],k)
def A(**k): return char('A',**{**dict(loc=PA,yaw=50,pose='knees'),**k})
def B(**k): return char('B',**{**dict(loc=PB,yaw=15,legs='cross',L=(.27,-.33,.30),Rr=(-.06,-.41,.38),Ld=(-.3,-1,-.1),Rd=(.7,-.8,-.1),Lk='relax0',Rk='relax0'),**k})
def C(**k): return char('C',**{**dict(loc=PC,yaw=0,pose='knees',lid=.4),**k})
def D(**k): return char('D',**{**dict(loc=PD,yaw=0,pose='knees',lid=.3),**k})
def E(**k): return char('E',**{**dict(loc=PE,yaw=-12,pose='knees',lid=.3,mouth='smile'),**k})
def F(**k): return char('F',**{**dict(loc=PF,yaw=-35,legs='crossR',lid=.3,mouth='smile',L=(.06,-.40,.36),Rr=(-.27,-.33,.30),Ld=(-.7,-.8,-.1),Rd=(.3,-1,-.1),Lk='relax0',Rk='relax0'),**k})
def lights(cu=None,frm=None):
    warm=(1,.80,.58)
    area((-1.5,-4.5,4.6),(0,0,.9),2.2,260,warm); area((3.5,-3.5,4.4),(1,0,.9),1.5,120,(1,.72,.5)); area((0,1.2,4.3),(0,0,.6),2.5,90,(.55,.75,1)); area((-3.0,-1.6,3.4),(-3.8,.6,1.4),1.2,34,(1,.7,.42))
def wide():
    audience(8); truss(); camera((0,-10.2,2.5),(0,0,1.75),32.5); area((0,-7,4.5),(0,-3.5,0),4,45,(.5,.6,1))
def s01():
    A(head=(-10,18,0),L=(.17,-.50,.22),Rr=(-.17,-.50,.22),Ld=(-.45,-.8,.2),Rd=(.45,-.8,.2),Lk='fist',Rk='fist',lid=.75,mouth='neutral')
    B(loc=(-1.76,.02,0),yaw=-22,head=(-32,2,0),mouth='smirk')
    camera((-1.33,-3.9,1.35),(-2.42,-.1,1.0),38,fstop=4,focus=(-2.7,-.3,1.2))
def cuA(**k):
    hm=A(**k); camera((-1.38,-2.0,1.3),(-2.95,-.27,1.18),60,fstop=2.0,focus=hm@V((0,-.2,0)))
def s02(): cuA(yaw=30,head=(-14,6,3),Rr=(-.13,-.52,.36),Rk='fist',lid=.62,mouth='open',look=-.6)
def s03():
    hm=B(yaw=5,head=(-22,4,-3),mouth='open',lid=.42,look=-.6,lean=4); camera((-1.52,-2.35,1.22),(-1.84,0,1.17),60,fstop=2.0,focus=hm@V((0,-.2,0)))
def s04():
    C(head=(8,4,0),lid=.3,look=.7,brow=1); D(yaw=-12,head=(-32,4,0),Rr=(-.22,-.45,.32),Rd=(1,-.2,.2),Rk='thumb',mouth='open',lean=6,brow=-1,look=-.4,pose='knees')
    camera((-.12,-3.8,1.25),(.02,0,1.02),37,fstop=3.2,focus=(.1,-.1,1.2))
def s05(): cuA(yaw=22,head=(16,4,3),L=(.36,-.42,.56),Ld=(-1,-.1,.45),Lk='thumb',lid=.42,look=.7,mouth='smirk',Lp=(1,.1,-.9))
def s06():
    hm=D(yaw=-32,lean=12,head=(-22,8,0),mouth='o',brow=-1,lid=.38,look=-.5,pose='knees'); camera((-.88,-1.9,1.2),(.52,-.05,1.14),60,fstop=2.0,focus=hm@V((0,-.2,0)))
def s07a():
    A(yaw=40,mouth='smile');B(head=(25,0,0),mouth='smile');C(head=(10,2,0),mouth='smile');D(yaw=10,lean=6,pose='knees',head=(35,4,0),mouth='open');E(Rr=(-.50,-.22,.36),Rd=(-1,-.25,.1),Rp=(0,.3,-1),head=(-30,0,0));F(head=(-20,0,0)); wide()
def s07b():
    A(yaw=40,mouth='smile');B(loc=(-1.25,-.72,0),yaw=30,sit=False,legs='stand',mouth='smile',head=(10,-8,0),L=(.10,-.38,.30),Rr=(-.10,-.42,.22),Ld=(-1,-.4,0),Rd=(1,-.4,0));C(mouth='smile');D(loc=(.45,-.72,0),sit=False,legs='stand',yaw=8,lean=6,head=(-20,8,0),mouth='open');E(mouth='smile',head=(-20,0,0));F(head=(-20,0,0)); wide()
def s07c():
    A(yaw=40,mouth='smile');B(loc=(-1.2,-.85,0),yaw=62,sit=False,legs='walk',mouth='smile',L=(.10,-.38,.30),Rr=(-.10,-.42,.22),Ld=(-1,-.4,0),Rd=(1,-.4,0));C(mouth='smile',head=(-14,-4,0));D(loc=(2.2,-1.2,0),sit=False,legs='walk',yaw=62,lean=8,head=(0,10,0),mouth='smile');E(mouth='smile',head=(20,0,0));F(head=(-20,-8,0)); wide()
def s08():
    hm=E(yaw=-10,head=(-18,-4,4),mouth='smile',lid=.22,look=-.5,brow=1); D(loc=(1.17,-1.02,0),sit=False,legs='walk',yaw=-75,mouth='neutral'); F(yaw=-20,loc=(2.88,-.1,0))
    camera((1.53,-2.75,1.15),(1.84,0,1.1),54,fstop=2.2,focus=hm@V((0,-.2,0)))
def s09():
    hm=D(yaw=-30,lean=4,head=(-16,-4,5),mouth='smile',brow=1,lid=.22,look=-.8,pose='knees'); camera((-.88,-1.9,1.22),(.57,-.05,1.16),58,fstop=2.0,focus=hm@V((0,-.2,0)))
def s10():
    hm=B(loc=(-2.44,-.22,-.1),yaw=8,sit=False,legs='stand',head=(-28,4,-3),mouth='open',lid=.42,look=-.7,L=(.27,-.44,.50),Ld=(-1,0,.3),Lk='thumb',Lp=(1,.2,-.8))
    char('A',loc=(-1.53,-.85,-.32),yaw=150,sit=True,pose='knees',head=(10,0,0))
    camera((-1.0,-2.5,1.45),(-2.32,-.15,1.24),48,fstop=1.8,focus=hm@V((0,-.2,0)))
def s11():
    hm=C(yaw=-20,lean=9,head=(14,12,4),lid=.6,mouth='open',Rr=(-.31,-.46,.40),Rd=(-.35,-1,-.15),L=(.27,-.38,.225),Ld=(-.15,-1,.05),Lk='relax0',pose='knees',look=.4); camera((-1.55,-2.15,1.2),(-.68,0,1.07),49,fstop=2.2,focus=hm@V((0,-.2,0)))
def s12():
    A(yaw=30,head=(18,0,0),mouth='smirk',look=.6); B(yaw=-12,head=(-4,-3,0),mouth='smile',lid=.4)
    camera((-1.33,-3.9,1.35),(-2.42,-.1,1.0),38,fstop=4,focus=(-2.7,-.3,1.2))
HIDE=dict(s10='AB')
if __name__=='__main__':
    w,spp=int(sys.argv[1]),int(sys.argv[2])
    for n in sys.argv[3:]:
        t=time.time();reset()
        if not w:
            globals()[n]();chairs(HIDE.get(n,''))
            for b in check(): print('HIT',n,*b,flush=True)
            print('DONE',n,round(time.time()-t,1),flush=True);continue
        setroom();lights();globals()[n]();chairs(HIDE.get(n,''))
        render(os.path.abspath(f'out/{n}.png'),w,w*16//9,spp,threads=2);print('DONE',n,round(time.time()-t,1),flush=True)
