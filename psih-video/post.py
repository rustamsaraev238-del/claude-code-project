# Adds bloom, haze, vignette, grain, one-word subtitles and the end title.  Usage: python post.py <raw dir> <out dir>
import sys,glob,os,json,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageFilter,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); src,dst=sys.argv[1:3]; os.makedirs(dst,exist_ok=True); T=json.load(open(D+'/timing.json')); g0=next(s['t'] for s in T['scenes'] if s['id']=='boss')
W,H=1080,1920; ft=lambda n,z:ImageFont.truetype(f'{D}/fonts/{n}.ttf',z)
C,L,E=ft('mont-cyr',58),ft('mont-latin',58),ft('mont-cyr',50)
def text(im,xy,t,f,a=1):
    o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o); d.text((xy[0]+3,xy[1]+4),t,font=f,fill=(8,4,6,int(210*a)),anchor='mm'); d.text(xy,t,font=f,fill=(250,248,244,int(255*a)),anchor='mm'); return Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
def go(p):
    f=int(os.path.basename(p)[:4]); t=(f+.5)/12; im=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,70,2)); a=np.asarray(im).astype(np.float32)/255
    b=Image.fromarray((np.clip((a-.55)/.45,0,1)*255).astype('uint8')).resize((W//4,H//4))
    for r,k in((4,.28),(17,.38)): a=1-(1-a)*(1-k*np.asarray(b.filter(ImageFilter.GaussianBlur(r)).resize((W,H),Image.BILINEAR))/255.)
    y,x=np.mgrid[0:H,0:W]; d=((x/W-.5)*2)**2*.5+((y/H-.47)*2)**2*.7; h=np.clip(1-y/(H*.7),0,1)[...,None]
    a=1-(1-a)*(1-h*np.array([.07,.012,.02] if t<g0 else [.012,.06,.03])); a*=np.clip(1.06-.42*d,0,1)[...,None]; a+=np.random.default_rng(f).normal(0,.007,(H,W,1))
    im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
    for s in T['scenes']:
        for i,(u,v,w) in enumerate(s['words']):
            if u<=t<v: im=text(im,(W//2,1700 if s['id'] in('face','smirk') else 1440),w,L if w[0]=='S' else C)
        if s['id']=='end' and t>s['t']+.4:
            q=min(1,(t-s['t']-.4)/.35); 
            for k,w in enumerate(('ДВИГАТЕЛИ','КОРОБКИ ПЕРЕДАЧ','ДЛЯ КИТАЙСКИХ АВТОМОБИЛЕЙ')): im=text(im,(W//2,1330+k*78),w,E,q)
    im.save(f'{dst}/{f:04d}.png',compress_level=1)
if __name__=='__main__':
    with Pool(4) as P: P.map(go,sorted(glob.glob(src+'/*.png')))
