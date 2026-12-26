# Traces the S.MOTORS letters from ../cvt-video/logo.png into sign.json (outlines, width = 1, centred).  Needs opencv.
import cv2,json,numpy as np
a=cv2.imread('../cvt-video/logo.png',cv2.IMREAD_UNCHANGED)[...,3]; m=np.zeros_like(a); m[74:333,66:1856]=a[74:333,66:1856]
n,l,st,_=cv2.connectedComponentsWithStats((m>128).astype('uint8')); keep=[i for i in range(1,n) if st[i,4]>2500 and st[i,1]+st[i,3]<332]
m=np.where(np.isin(l,keep),255,0).astype('uint8'); m=cv2.GaussianBlur(cv2.resize(m,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),(0,0),5)
c,_=cv2.findContours((m>127).astype('uint8'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); c=[cv2.approxPolyDP(q,1.6,True)[:,0].astype(float) for q in c if cv2.contourArea(q)>800]
p=np.concatenate(c); lo,hi=p.min(0),p.max(0); w=hi[0]-lo[0]
json.dump([[[round((x-(lo[0]+hi[0])/2)/w,5),round(-(y-(lo[1]+hi[1])/2)/w,5)] for x,y in q] for q in c],open('sign.json','w')); print(len(c),'outlines',sum(map(len,c)),'points, aspect',w/(hi[1]-lo[1]))
