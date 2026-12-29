import sys,subprocess,numpy as np,cv2,mediapipe as mp
f,a,b,out,task=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5]
from mediapipe.tasks.python import vision,BaseOptions
det=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=task),running_mode=vision.RunningMode.VIDEO))
pts=[float(x.strip(',')) for x in subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","frame=pts_time","-of","csv=p=0",f],text=True).split()]
raw=subprocess.Popen(["ffmpeg","-v","error","-i",f,"-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
R=[]
for t in pts:
    g=np.frombuffer(raw.stdout.read(720*1280*3),np.uint8).reshape(1280,720,3)
    if t>b: break
    if t<a: continue
    r=det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=g.copy()),int(t*1000))
    if not r.face_landmarks: R.append([t]+[np.nan]*9);continue
    l=r.face_landmarks[0]; P=lambda i:np.array([l[i].x*720,l[i].y*1280])
    eye=(P(33)+P(133)+P(362)+P(263))/4; wid=np.linalg.norm(P(33)-P(263))
    ap=np.linalg.norm(P(13)-P(14))/wid
    R.append([t,*eye,wid,ap,*P(10),*P(152),0])
raw.kill(); np.save(out,np.array(R)); print(out,len(R),np.isnan(np.array(R)).any(1).sum())
