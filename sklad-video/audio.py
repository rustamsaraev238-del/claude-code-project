import numpy as np,wave
SR=44100;D=690/24;N=int(D*SR);rng=np.random.default_rng(3);mu=np.zeros(N+SR);fx=np.zeros(N+SR);F=lambda f:(f+min(60,max(0,f-54))+max(0,f-330))/24  # top view and carousel run at half speed
tt=lambda d:np.arange(int(d*SR))/SR
def add(b,t,a,g=1):
    i=int(max(0,t)*SR);a=a[:max(0,len(b)-i)];b[i:i+len(a)]+=a*g
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=.35,k=9):x=tt(d);f=hz(m);return (np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-x*8)+.2*np.sin(8*np.pi*f*x)*np.exp(-x*20))*np.exp(-x*k)*np.minimum(1,x*300)
def bass(m,d=.2):x=tt(d);f=hz(m);return np.tanh(2*np.sin(2*np.pi*f*x)+.6*np.sin(4*np.pi*f*x))*np.exp(-x*9)*np.minimum(1,x*250)
def noise(d,k,sm=1):x=tt(d);n=rng.normal(size=len(x));n=np.convolve(n,np.ones(sm)/sm**.5,'same');return n*np.exp(-x*k)
def thump(f0=55,d=.35,k=11):x=tt(d);return np.sin(2*np.pi*(f0*x+f0*.17*(1-np.exp(-x*30))))*np.exp(-x*k)
def whoosh(d=.4,sm=14):x=tt(d);n=np.convolve(rng.normal(size=len(x)),np.ones(sm)/sm,'same');return n*np.sin(np.pi*x/d)**2*2.4
def organ(m,d):x=tt(d);f=hz(m)*(1+.004*np.sin(2*np.pi*5.5*x));p=2*np.pi*np.cumsum(f)/SR;e=np.minimum(1,x*40)*np.minimum(1,(d-x)*18);return sum(a*np.sin(k*p) for k,a in((1,1),(2,.55),(3,.3),(4,.22),(6,.1)))*e*.5
def pop():x=tt(.13);return np.sin(2*np.pi*(380*x+2200*x*x))*np.exp(-x*24)
# door: tiptoe
b=.27
for i,m in enumerate((57,64,60,64,56,64,59,64)):add(mu,i*b,pluck(m),.42);(i%2==0) and add(mu,i*b,pluck(m-12,.3),.3)
for f in(10,17):add(fx,F(f),thump(80,.25,16),.8);add(fx,F(f),noise(.08,50,6),.35)
x=tt(.7);cr=np.sin(2*np.pi*np.cumsum(260+120*x/.7+40*np.sin(2*np.pi*11*x))/SR)*np.sin(np.pi*x/.7)*(.5+.5*np.sign(np.sin(2*np.pi*38*x)));add(fx,F(26),cr,.13);add(fx,F(44),whoosh(.5),.5)
# warehouse: fast comic polka, speeds up a little
t=F(52);i=0;E_=F(288);ch=[(45,(57,60,64)),(45,(57,60,64)),(50,(57,62,65)),(40,(56,59,64))];mel=[69,72,76,72,69,72,76,77,74,77,81,77,76,74,71,68]
while t<E_-.05:
    b=.19-.035*(t-F(52))/(E_-F(52));r,c=ch[(i//8)%4]
    if i%2==0:add(mu,t,bass(r-(5 if i%4==2 else 0)),.5);add(mu,t,thump(60,.15,24),.5)
    else:[add(mu,t,pluck(m,.12,26),.2) for m in c];add(mu,t,noise(.05,70),.1)
    add(mu,t,pluck(mel[i%16],.22,13),.34)
    if i%8 in(3,6):add(mu,t+b/2,pluck(mel[i%16]+3,.15,18),.22)
    t+=b;i+=1
def steps(a,b_,w):
    for f in np.arange(a,b_,np.pi/w):add(fx,F(f),thump(95,.1,34),.5);add(fx,F(f),noise(.04,90,3),.16)
steps(52,112,1.0);steps(154,176,.92);steps(214,236,.78);steps(274,286,.85)
x=tt(22/24);add(fx,F(214),np.convolve(rng.normal(size=len(x)),np.ones(5)/5,'same')*(.6+.4*np.sin(2*np.pi*13*x))*np.sin(np.pi*x/x[-1])**.4,.22)
for s,L in((112,42),(176,38),(236,38)):
    q=lambda v:F(s+v*L/66)
    steps(s,s+11*L/66,.62*66/L);steps(s+48*L/66,s+L,.62*66/L)
    add(fx,q(18),whoosh(.25,10),.35);add(fx,q(30),thump(62,.35,12),1.1);add(fx,q(30),noise(.14,28,8),.4);(s!=176) and (add(fx,q(38),thump(110,.16,24),.8),add(fx,q(38),noise(.05,60,3),.3))
for k in range(26):add(fx,F(176+38*(13+rng.uniform(0,22))/66),pop()[:int(.03*SR)],rng.uniform(.12,.35))
# stop: music slides down, sigh, whistle fall
x=tt(1.0);f=np.linspace(1,.25,len(x));p=2*np.pi*np.cumsum(hz(57)*f)/SR;add(mu,E_,(np.sin(p)+.5*np.sin(1.5*p)+.4*np.sin(2*p))*(1-x),.4)
x=tt(.75);add(fx,F(298),np.convolve(rng.normal(size=len(x)),np.ones(9)/9,'same')*np.sin(np.pi*x/.75)**1.5,.5)
x=tt(.75);add(fx,F(312),np.sin(2*np.pi*np.cumsum(1250-850*(x/.75)**1.3+18*np.sin(2*np.pi*7*x))/SR)*np.sin(np.pi*x/.75)**.6,.2)
add(fx,F(331),thump(45,.6,7),1.7);add(fx,F(331),noise(.25,16,12),.8)
# carousel: rising sweep, then fairground organ waltz that speeds up
x=tt(1.3);add(fx,F(367)-1.3,np.sin(2*np.pi*np.cumsum(120*2**(x*2.1))/SR)*(x/1.3)**2*.5+np.convolve(rng.normal(size=len(x)),np.ones(6)/6,'same')*(x/1.3)**2,.35)
t=F(367);i=0;add(fx,t,thump(48,.6,6),1.2);add(fx,t,noise(.9,5,2),.22)
wm=[76,79,84,83,79,76,77,81,86,84,81,77,74,77,83,81,79,77,76,79,84,88,84,79];wc=[(48,(60,64,67)),(48,(60,64,67)),(53,(60,65,69)),(53,(60,65,69)),(43,(59,62,65)),(43,(59,62,65)),(48,(60,64,67)),(48,(60,64,67))]
while t<D-.1:
    b=.2-.03*min(1,(t-F(367))/4);r,c=wc[(i//3)%8]
    if i%3==0:add(mu,t,bass(r,.28),.6);add(mu,t,thump(55,.2,18),.7)
    else:[add(mu,t,organ(m,b*.6),.13) for m in c];add(mu,t,noise(.05,60),.1)
    add(mu,t,organ(wm[i%24],b*.95),.3);add(mu,t,pluck(wm[i%24]+12,.3,10),.1);t+=b;i+=1
for k in range(9):add(fx,F(368+k*11.5),whoosh(.38,9),.22);add(fx,F(368+k*11.5),pop(),.16)
add(fx,F(328+82),whoosh(.4),.4);add(fx,F(328+115),whoosh(.4),.4)
for name,x,g in(('audio.wav',mu*.6+fx*.75,.88),('audio_fx.wav',fx*.75,.6)):
    m=x[:N].copy();k=int(.5*SR);m[-k:]*=np.linspace(1,0,k)**1.5;m=np.tanh(m*1.2);m*=g/abs(m).max()
    w=wave.open(name,'wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes());w.close()
