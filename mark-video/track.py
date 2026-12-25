# track.py WORKDIR : motion capture from src.mp4 (576x326 strip at y=348) -> raw.json, one record per frame
import sys,json,cv2,numpy as np,mediapipe as mp
from concurrent.futures import ProcessPoolExecutor
W=sys.argv[1]+'/';N=1206;Y0,H,WW=348,326,576
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as Vn
def part(rg):
    B=P.BaseOptions;M=Vn.RunningMode.VIDEO
    F=Vn.FaceLandmarker.create_from_options(Vn.FaceLandmarkerOptions(base_options=B(W+'face_landmarker.task'),running_mode=M,output_face_blendshapes=True,output_facial_transformation_matrixes=True,min_face_detection_confidence=.3,min_tracking_confidence=.3,min_face_presence_confidence=.3))
    D=Vn.HandLandmarker.create_from_options(Vn.HandLandmarkerOptions(base_options=B(W+'hand_landmarker.task'),running_mode=M,num_hands=2,min_hand_detection_confidence=.3,min_tracking_confidence=.3))
    Q=Vn.PoseLandmarker.create_from_options(Vn.PoseLandmarkerOptions(base_options=B(W+'pose_landmarker_full.task'),running_mode=M,min_pose_detection_confidence=.3,min_tracking_confidence=.3))
    c=cv2.VideoCapture(W+'src.mp4');c.set(cv2.CAP_PROP_POS_FRAMES,rg[0]);sift=cv2.SIFT_create(1500,contrastThreshold=.015);out=[]
    def feats(g,m):
        k,d=sift.detectAndCompute(g,m);return np.float32([q.pt for q in k]) if k else np.zeros((0,2),'f'),d
    def mask(bgr,pose):
        m=np.full((H,WW),255,'u1');m[:4]=0
        if pose:xs=[p[0] for p in pose[11:17]];x0,x1=min(pose[11][0],pose[12][0])-45,max(pose[11][0],pose[12][0])+45;m[20:,int(max(0,x0)):int(max(0,x1))]=0
        m[250:,:]=0;m[100:215,:110]=0  # hand / watermark area
        h=cv2.cvtColor(bgr,cv2.COLOR_BGR2HSV);b=cv2.inRange(h,(100,130,110),(118,255,255));b[:200]=0;m[cv2.dilate(b,np.ones((15,15),'u1'))>0]=0;return m
    ref=None;rc=cv2.VideoCapture(W+'src.mp4');refs=[]
    for n in(400,700,20,1000):
        rc.set(cv2.CAP_PROP_POS_FRAMES,n);im=rc.read()[1][Y0:Y0+H];r=Q0(im);refs.append((n,)+feats(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),mask(im,r)))
    bf=cv2.BFMatcher()
    for n in range(*rg):
        ok,fr=c.read()
        if not ok:break
        im=fr[Y0:Y0+H];big=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);I=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(big,cv2.COLOR_BGR2RGB).copy());ts=int(n*1000/30);o={'n':n}
        f=F.detect_for_video(I,ts)
        if f.face_landmarks:
            L=f.face_landmarks[0];o['bs']={b.category_name:round(b.score,3) for b in f.face_blendshapes[0]};o['M']=np.round(f.facial_transformation_matrixes[0],4).tolist();o['face']=[[round(L[i].x*WW,1),round(L[i].y*H,1)] for i in(1,10,152,234,454,13,14,61,291)]
        p=Q.detect_for_video(I,ts)
        if p.pose_landmarks:o['pose']=[[round(q.x*WW,1),round(q.y*H,1),round(q.z*WW,1),round(q.visibility,2)] for q in p.pose_landmarks[0][:25]]
        h=D.detect_for_video(I,ts);o['hands']=[{'s':h.handedness[i][0].category_name,'p':[[round(q.x*WW,1),round(q.y*H,1),round(q.z*WW,1)] for q in l]} for i,l in enumerate(h.hand_landmarks)]
        hs=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
        b=cv2.inRange(hs,(100,130,110),(118,255,255));b[:190]=0;k,lab,st,ce=cv2.connectedComponentsWithStats(b)
        if k>1:
            j=1+st[1:,4].argmax()
            if st[j,4]>250:o['mic']=[int(v) for v in st[j]]
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);pt,ds=feats(g,mask(im,o.get('pose')));best=None
        for rn,rp,rd in refs:
            if ds is None or rd is None or len(pt)<8:continue
            mm=[a for a,b2 in (x for x in bf.knnMatch(rd,ds,k=2) if len(x)==2) if a.distance<.78*b2.distance]
            if len(mm)<6:continue
            T,inl=cv2.estimateAffinePartial2D(rp[[a.queryIdx for a in mm]],pt[[a.trainIdx for a in mm]],ransacReprojThreshold=2.5)
            if T is not None and (best is None or inl.sum()>best[1]):best=(rn,int(inl.sum()),np.round(T,4).tolist())
        o['bg']=best;out.append(o)
    return out
def Q0(im):
    q=Vn.PoseLandmarker.create_from_options(Vn.PoseLandmarkerOptions(base_options=P.BaseOptions(W+'pose_landmarker_full.task')));r=q.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB).copy()));return [[a.x*WW,a.y*H] for a in r.pose_landmarks[0]] if r.pose_landmarks else None
if __name__=='__main__':
    k=4;s=[(N*i//k,N*(i+1)//k) for i in range(k)]
    with ProcessPoolExecutor(k) as ex:R=sum(ex.map(part,s),[])
    json.dump(R,open(W+'raw.json','w'));print(len(R),'face',sum('M' in r for r in R),'pose',sum('pose' in r for r in R),'mic',sum('mic' in r for r in R),'hands',sum(bool(r['hands']) for r in R),'bg',sum(bool(r['bg']) for r in R))
