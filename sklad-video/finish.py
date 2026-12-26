# Adds title, subtitles and the phone frame to rendered frames, joins them with audio.wav.
# python3 finish.py FRAMES_DIR OUT.mp4 | python3 finish.py FRAMES_DIR preview.png t1,t2,...
import sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
H=os.path.dirname(os.path.abspath(__file__));W,HH,FPS,N=1080,1920,30,528
F={}
def font(k,s):
    if(k,s)not in F:F[k,s]=ImageFont.truetype(f'{H}/fonts/russo-{k}.ttf',s)
    return F[k,s]
CREAM=(247,232,200,255)
def run(s,size):   # Cyrillic and Latin glyphs live in two files
    return [(c,font('cyr' if ord(c)>0x3ff or c==' ' else 'lat',size)) for c in s]
def line(img,s,cy,size,fill,shadow=170):
    r=run(s,size);w=sum(f.getlength(c) for c,f in r);x0=(W-w)/2
    sh=Image.new('RGBA',img.size,(0,0,0,0));d=ImageDraw.Draw(sh);x=x0
    for c,f in r:d.text((x,cy+5),c,font=f,fill=(0,0,0,shadow),anchor='ls',stroke_width=5,stroke_fill=(0,0,0,shadow));x+=f.getlength(c)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)));d=ImageDraw.Draw(img);x=x0
    for c,f in r:d.text((x,cy),c,font=f,fill=fill,anchor='ls');x+=f.getlength(c)
title=Image.new('RGBA',(W,HH),(0,0,0,0));line(title,'КОГДА МЕНЕДЖЕР',222,82,CREAM);line(title,'ОПЯТЬ НА СКЛАДЕ',312,82,CREAM)
# (start, end, text)
SUBS=[(2.88,3.62,'ЗАПРЁМ ЕГО'),(3.62,4.52,'В ПОДСОБКЕ!'),(4.56,5.2,'ЗАПРЁМ ЕГО'),(5.2,5.84,'В ПОДСОБКЕ?!'),(5.88,6.86,'ХВАТИТ, РИК,'),(6.88,7.36,'ДАВАЙ ПРОСТО'),(7.36,8.2,'УБЬЁМ ЕГО!'),
(8.42,9.0,'ДАВАЙ ПРОСТО'),(9.0,9.74,'УБЬЁМ ЕГО,'),(9.74,10.5,'И ВСЁ!'),(10.7,11.47,'Я НЕ ХОЧУ'),(11.47,12.04,'МУЧИТЬСЯ'),(12.04,12.92,'ВСЮ ДОРОГУ'),(12.95,13.8,'С ЭТИМ'),(13.8,14.78,'БАЛБЕСОМ'),(14.78,15.52,'КОНЧЕНЫМ!')]
SI={}
for a,b,s in SUBS:
    if s not in SI:SI[s]=Image.new('RGBA',(W,HH),(0,0,0,0));line(SI[s],s,1492,70,(255,255,255,255),210)
rec=Image.new('RGBA',(W,HH),(0,0,0,0));d=ImageDraw.Draw(rec)
for x,sx in((60,1),(W-60,-1)):
    for y,sy in((400,1),(1620,-1)):d.line([(x+sx*110,y),(x,y),(x,y+sy*110)],fill=(255,255,255,235),width=9,joint='curve')
d.ellipse((92,440,124,472),fill=(232,48,48,255));x=140
for c,f in run('REC',42):d.text((x,472),c,font=f,fill=(255,255,255,255),anchor='ls');x+=f.getlength(c)
def comp(fd,i):
    im=Image.open(f'{fd}/{min(i,500):05d}.png').convert('RGB').resize((W,HH),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,45,2)).convert('RGBA');t=i/FPS
    if t>=15.58:
        if t>16.62:   # slow push-in on the frozen selfie
            z=1+.05*min(1,(t-16.62)/.98);w,h=W/z,HH/z;im=im.resize((W,HH),Image.BICUBIC,box=((W-w)/2,(HH-h)/2,(W+w)/2,(HH+h)/2))
        im.alpha_composite(rec)
    if not 5.0<=t<5.94:im.alpha_composite(title)   # the store-room door sign is there
    for a,b,s in SUBS:
        if a<=t<b:
            o=SI[s];k=min(1,(t-a)/.1);z=.86+.14*k
            if z<1:o=o.resize((W,HH),Image.BICUBIC,box=(W/2-W/2/z,1465-1465/z,W/2+W/2/z,1465+(HH-1465)/z)) if 0 else o.transform((W,HH),Image.AFFINE,(1/z,0,W/2-W/2/z,0,1/z,1465-1465/z),Image.BICUBIC)
            im.alpha_composite(o)
    im=im.convert('RGB');fl=max(0,1-(t-16.62)/.22) if t>=16.62 else 0
    return Image.blend(im,Image.new('RGB',im.size,(255,250,240)),fl*.95) if fl else im
if len(sys.argv)>3:
    T=[round(float(x)*FPS) for x in sys.argv[3].split(',')];o=Image.new('RGB',(360*len(T),640))
    for k,i in enumerate(T):o.paste(comp(sys.argv[1],i).resize((360,640)),(360*k,0))
    o.save(sys.argv[2])
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(FPS),'-i','-','-i',H+'/audio.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-shortest','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(N):p.stdin.write(comp(sys.argv[1],i).tobytes())
    p.stdin.close();sys.exit(p.wait())
