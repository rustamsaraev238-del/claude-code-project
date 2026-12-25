import subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys
F=lambda n:(ImageFont.truetype('m-cyrillic.ttf',n),ImageFont.truetype('m-latin.ttf',n))
def runs(t,n):
    c,l=F(n)
    return [(ch,c if 'Ѐ'<=ch<='ӿ' else l) for ch in t]
def width(t,n): return sum(f.getlength(c) for c,f in runs(t,n))
def text(d,x,y,t,n,fill,anchor='l',**k):
    if anchor=='m': x-=width(t,n)/2
    for c,f in runs(t,n): d.text((x,y),c,font=f,fill=fill,anchor='ls',**k); x+=f.getlength(c)
def caption(im,lines):
    W=im.width; sh=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(sh); hi=Image.new('RGBA',im.size,(0,0,0,0)); e=ImageDraw.Draw(hi)
    n=int(W*.088); y=int(im.height*.115)
    for l in lines:
        text(d,W/2+1,y+3,l,n,(0,0,0,210),'m',stroke_width=4,stroke_fill=(0,0,0,210)); text(e,W/2,y,l,n,(255,246,222,255),'m',stroke_width=2,stroke_fill=(50,35,25,255)); y+=int(n*1.12)
    im=im.convert('RGBA'); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5))); im.alpha_composite(hi); return im.convert('RGB')
T1=['ВСЯ СЕМЬЯ','В НГ'];T2=['Я В 00:01']
S=[('s01','0:00.0–0:00.3',.1,T1,'Общий план двоих: стеллаж, кресла'),
('s02','0:00.3–0:04.7',1.0,T1,'«Я три кольца поменял…»'),
('s03','0:04.7–0:05.8',5.1,T1,'«Не сохранялись?»'),
('s04','0:05.8–0:08.5',7.0,T2,'Третий заговорил – надпись сменилась'),
('s05','0:08.5–0:09.9',9.5,T2,'Реакция, большой палец'),
('s06','0:09.9–0:10.8',10.3,T2,'Третий крупно: «Спасло, сохраняло»'),
('s07a','0:10.8–0:13.5',11.4,T2,'Общий: «Я погнал, давайте»'),
('s07b','0:13.5–0:16.5',15.5,T2,'Третий встаёт, прощаются'),
('s07c','0:16.5–0:20.2',19.2,T2,'Третий идёт вправо вдоль сцены'),
('s08','0:20.2–0:22.3',20.9,T2,'Третий проходит мимо, улыбка'),
('s09','0:22.3–0:24.2',23.3,T2,'Третий крупно, смеётся'),
('s10','0:24.2–0:25.5',24.7,T2,'Из-за плеча: «Сейчас заехал…»'),
('s11','0:25.5–0:29.3',26.4,T2,'«Вот эти бутылочки оставите»'),
('s12','0:29.3–0:29.5',29.35,T2,'Финал: снова двое')]
CW,CH_=400,711; SH=239; G=26; HD=52; FT=64
def page(items,out,first):
    cols=len(items)//2+len(items)%2; rows=2; cell=HD+SH+8+CH_+FT
    P=Image.new('RGB',(G+cols*(CW+G),110+rows*(cell+G)),'#17262a'); d=ImageDraw.Draw(P)
    text(d,G,70,'Раскадровка · стиль БАЗА · '+('часть 1' if first==1 else 'часть 2'),42,'#fff6de')
    for i,(n,tm,t,cap,desc) in enumerate(items):
        x=G+(i%cols)*(CW+G); y=110+(i//cols)*(cell+G)
        text(d,x,y+36,f'{first+i}',34,'#e0a24a'); text(d,x+58,y+34,tm,23,'#fff6de')
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i','src.mp4','-frames:v','1','-vf',f'crop=412:246:58:349,scale={CW}:{SH}','_s.png'],check=True)
        P.paste(Image.open('_s.png'),(x,y+HD))
        im=caption(Image.open(f'out/{n}.png').convert('RGB'),cap); im.save(f'out/{n}_cap.jpg',quality=93)
        P.paste(im.resize((CW,CH_),Image.LANCZOS),(x,y+HD+SH+8))
        z=20
        while width(desc,z)>CW: z-=1
        text(d,x,y+HD+SH+8+CH_+34,desc,z,'#fff6de')
    P.save(out,quality=92)
if __name__=='__main__': page(S[:8],'board1.jpg',1); page(S[8:],'board2.jpg',9)
