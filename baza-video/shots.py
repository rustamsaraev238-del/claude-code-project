import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
PA=(-2.72,-.3,0);PB=(-1.68,0,0);PC=(-.52,.1,0);PD=(.55,.1,0);PE=(1.62,.05,0);PF=(2.62,-.15,0)
def chairs():
    chair((PA[0],PA[1]+.08,0),50,'#b9793f');chair((PB[0],PB[1]+.08,0),15);chair((PC[0],PC[1]+.08,0),0);chair((PD[0],PD[1]+.08,0),0);chair((PE[0],PE[1]+.08,0),-12);chair((PF[0],PF[1]+.08,0),-35)
FOLD=dict(L=(.05,-.3,.06),Rr=(-.05,-.31,.05),Lk='relax',Rk='relax')
def A(**k): return char('A',**{**dict(loc=PA,yaw=50,**FOLD),**k})
def B(**k): return char('B',**{**dict(loc=PB,yaw=15,legs='cross',L=(.25,-.25,.12),Rr=(-.1,-.33,.12)),**k})
def C(**k): return char('C',**{**dict(loc=PC,yaw=0,L=(.04,-.38,.03),Rr=(-.05,-.38,.03),Lk='relax',Rk='relax',lid=.4),**k})
def D(**k): return char('D',**{**dict(loc=PD,yaw=0,L=(.05,-.33,.1),Rr=(-.05,-.34,.1),Lk='relax',Rk='relax',lid=.3),**k})
def E(**k): return char('E',**{**dict(loc=PE,yaw=-12,**FOLD,lid=.3,mouth='smile'),**k})
def F(**k): return char('F',**{**dict(loc=PF,yaw=-35,legs='crossR',lid=.3,mouth='smile',L=(.1,-.3,.1),Rr=(-.1,-.3,.1)),**k})
def lights(cu=None,frm=None):
    warm=(1,.80,.58)
    area((-1.5,-4.5,4.6),(0,0,.9),2.2,260,warm); area((3.5,-3.5,4.4),(1,0,.9),1.5,120,(1,.72,.5)); area((0,1.2,4.3),(0,0,.6),2.5,90,(.55,.75,1)); area((-3.0,-1.6,3.4),(-3.8,.6,1.4),1.2,34,(1,.7,.42))
def wide():
    audience(8); truss(); camera((0,-10.2,2.5),(0,0,1.75),35); area((0,-7,4.5),(0,-3.5,0),4,45,(.5,.6,1))
def s01():
    A(head=(-10,18,0),L=(.05,-.27,.2),Rr=(-.05,-.27,.2),Lk='fist',Rk='fist',lid=.75,mouth='neutral')
    B(yaw=-28,head=(-26,2,0),mouth='smirk')
    camera((-1.15,-3.9,1.35),(-2.2,-.1,1.0),39,fstop=4,focus=(-2.5,-.3,1.2))
def cuA(**k):
    hm=A(**k); camera((-1.12,-2.0,1.3),(-2.69,-.27,1.18),60,fstop=2.0,focus=hm@V((0,-.2,0)))
def s02(): cuA(yaw=30,head=(-14,6,3),Rr=(-.23,-.31,.33),Rk='fist',L=(.1,-.3,.05),lid=.62,mouth='open',look=-.6)
def s03():
    hm=B(yaw=5,head=(-22,4,-3),mouth='open',lid=.42,look=-.6,Rr=(-.42,-.2,.12),lean=6); camera((-1.38,-2.35,1.22),(-1.7,0,1.17),60,fstop=2.0,focus=hm@V((0,-.2,0)))
def s04():
    C(head=(8,4,0),lid=.3,look=.7,brow=1); D(yaw=-12,head=(-32,4,0),Rr=(-.2,-.3,.3),Rk='thumb',L=(.06,-.33,.12),mouth='open',lean=10,brow=-1,look=-.4)
    camera((-.1,-3.75,1.25),(.03,0,1.02),40,fstop=3.2,focus=(.1,-.1,1.2))
def s05(): cuA(yaw=22,head=(16,4,3),L=(.31,-.3,.56),Lk='thumb',lid=.42,look=.7,mouth='smirk',Lp=(1,.1,-.9))
def s06():
    hm=D(yaw=-32,lean=14,head=(-22,10,0),mouth='o',brow=-1,lid=.38,Rr=(-.36,-.3,.05),look=-.5); camera((-.95,-1.9,1.2),(.45,-.05,1.14),60,fstop=2.0,focus=hm@V((0,-.2,0)))
def s07a():
    A(yaw=40,L=(.1,-.42,.12),mouth='smile');B(head=(25,0,0),mouth='smile');C(head=(10,2,0),mouth='smile');D(yaw=10,lean=10,legs='cross',head=(35,4,0),mouth='open');E(Rr=(-.62,-.25,.42),Rp=(0,.3,-1),head=(-30,0,0));F(head=(-20,0,0)); wide()
def s07b():
    A(yaw=40,mouth='smile');B(loc=(-1.3,-.4,0),yaw=30,sit=False,legs='stand',mouth='smile',head=(10,-8,0),L=(.1,-.26,.25),Rr=(-.08,-.27,.25));C(mouth='smile');D(loc=(.3,-.35,0),sit=False,legs='stand',yaw=8,lean=6,head=(-20,8,0),mouth='open',L=(.32,-.1,.02),Rr=(-.34,-.1,.12));E(mouth='smile',head=(-20,0,0));F(head=(-20,0,0)); wide()
def s07c():
    A(yaw=40,mouth='smile');B(loc=(-1.12,-.6,0),yaw=62,sit=False,legs='walk',mouth='smile',L=(.08,-.3,.25),Rr=(-.08,-.3,.25));C(mouth='smile',head=(-14,-4,0));D(loc=(2.12,-.8,0),sit=False,legs='walk',yaw=48,lean=12,head=(10,14,0),mouth='smile',L=(.2,-.32,.1),Rr=(-.3,-.05,.02));E(mouth='smile',head=(20,0,0));F(head=(-20,-8,0)); wide()
def s08():
    hm=E(yaw=-10,head=(-18,0,4),mouth='smile',lid=.25,look=-.5); D(loc=(1.03,-.85,0),sit=False,legs='walk',yaw=-75,mouth='neutral'); F(yaw=-20,loc=(2.42,-.2,0))
    camera((1.37,-2.75,1.15),(1.68,0,1.1),54,fstop=2.2,focus=hm@V((0,-.2,0)))
def s09():
    hm=D(yaw=-30,lean=5,head=(-16,-4,5),mouth='smile',brow=1,lid=.22,look=-.8,L=(.2,-.32,.08),Rr=(-.24,-.3,.06)); camera((-.95,-1.9,1.22),(.5,-.05,1.16),58,fstop=2.0,focus=hm@V((0,-.2,0)))
def s10():
    hm=B(loc=(-2.44,-.22,-.1),yaw=8,sit=False,legs='stand',head=(-28,4,-3),mouth='open',lid=.42,look=-.7,L=(.2,-.27,.56),Lk='thumb',Lp=(1,.2,-.8))
    char('A',loc=(-1.53,-.85,-.32),yaw=150,sit=True,head=(10,0,0))
    camera((-1.0,-2.5,1.45),(-2.32,-.15,1.24),48,fstop=1.8,focus=hm@V((0,-.2,0)))
def s11():
    hm=C(yaw=-20,lean=9,head=(14,14,4),lid=.66,mouth='open',Rr=(-.36,-.36,.14),L=(.2,-.3,.05),look=.4); camera((-1.42,-2.1,1.2),(-.5,0,1.13),58,fstop=2.2,focus=hm@V((0,-.2,0)))
def s12():
    A(yaw=30,head=(18,0,0),L=(.2,-.34,.05),Rr=(-.24,-.3,.06),mouth='smirk',look=.6); B(yaw=-12,head=(-4,-3,0),mouth='smile',lid=.4,Rr=(-.3,-.25,.12))
    camera((-1.15,-3.9,1.35),(-2.2,-.1,1.0),39,fstop=4,focus=(-2.5,-.3,1.2))
if __name__=='__main__':
    w,spp=int(sys.argv[1]),int(sys.argv[2])
    for n in sys.argv[3:]:
        t=time.time();reset();setroom();chairs();lights();globals()[n]();render(os.path.abspath(f'out/{n}.png'),w,w*16//9,spp,threads=2 if w<500 else 2);print('DONE',n,round(time.time()-t,1),flush=True)
