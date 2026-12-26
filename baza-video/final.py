import subprocess
from board import *
SRC='src.mp4'
def layer(lines,out):
    a=Image.new('RGB',(1080,1920),(0,0,0)); sh=Image.new('RGBA',a.size,(0,0,0,0)); d=ImageDraw.Draw(sh); hi=Image.new('RGBA',a.size,(0,0,0,0)); e=ImageDraw.Draw(hi)
    n=95; y=163
    for l in lines:
        text(d,543,y+6,l,n,(0,0,0,220),'m',stroke_width=9,stroke_fill=(0,0,0,220)); text(e,540,y,l,n,(255,246,222,255),'m',stroke_width=4,stroke_fill=(50,35,25,255)); y+=106
    sh=sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(hi); sh.save(out)
layer(T1,'c1.png'); layer(T2,'c2.png')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i','frames/%04d.png','-i','c1.png','-i','c2.png','-i',SRC,'-filter_complex',"[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0[v];[v][1]overlay=enable='lt(n,139)'[a];[a][2]overlay=enable='gte(n,139)',format=yuv420p[o]",'-map','[o]','-map','3:a:0','-c:v','libx264','-preset','medium','-crf','17','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','novyy_god_baza.mp4'],check=True)
