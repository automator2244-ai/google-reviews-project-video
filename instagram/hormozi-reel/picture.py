"""Picture only: reads the source, stabilises the laptop, crops, grades, punches in, lays the text on top.
usage: picture.py SOURCE.mp4   ->  work/picture.mp4"""
import sys, json, subprocess, os, pickle, hashlib
from multiprocessing import Pool
import cv2, numpy as np
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(1)
SRC, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
P = json.load(open(f"{HERE}/plan.json")); FPS, LAG = P["fps"], P["av_lag"]
pts = np.array([float(x.strip(",")) for x in subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","frame=pts_time","-of","csv=p=0",SRC], text=True).split()])
# ffmpeg applies the phone's rotation; every real frame is kept (variable frame rate), 30 fps is chosen by time below
raw = subprocess.Popen(["ffmpeg","-v","error","-i",SRC,"-fps_mode","passthrough","-f","rawvideo","-pix_fmt","bgr24","-"], stdout=subprocess.PIPE)
def grab():
    b = raw.stdout.read(720*1280*3); return np.frombuffer(b, np.uint8).reshape(1280,720,3) if len(b) == 720*1280*3 else None
frames = []
while (f := grab()) is not None: frames.append(f)
assert len(frames) == len(pts), (len(frames), len(pts))

# output frame -> source frame
seq = []
for s in P["segments"]:
    a0 = s["audio_in"] if "picture_end_at" not in s else s["picture_end_at"] - s["frames"]/FPS
    for k in range(s["frames"]):
        a = a0 + k/FPS; seq.append((s["shot"], a, int(np.argmin(abs(pts - (a - LAG))))))

# stabilise: lock every frame to one reference, using only what does not move (wall, laptop frame, keyboard)
ref = int(np.argmin(abs(pts - 14.5))); sift = cv2.SIFT_create(4000)
need = sorted({i for sh, a, i in seq if sh != "me"}); idx = list(range(min(need)-6, min(max(need)+3, len(pts))))
def feat(i, m): return sift.detectAndCompute(cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY), m)
m0 = np.zeros((1280,720), np.uint8); m0[:330] = 255; m0[1000:] = 255; m1 = np.zeros_like(m0); m1[:345] = 255; m1[960:] = 255
k0, d0 = feat(ref, m0); p0 = np.float32([k.pt for k in k0])
def lock(i):
    cv2.setNumThreads(1); k, d = feat(i, m1); g = [a for a, b in cv2.BFMatcher().knnMatch(d0, d, k=2) if a.distance < .75*b.distance]
    A = p0[[a.queryIdx for a in g]]; B = np.float32([k[a.trainIdx].pt for a in g])
    M, inl = cv2.estimateAffinePartial2D(B, A, ransacReprojThreshold=2.0, refineIters=30)
    c = M @ [308, 660, 1]; return [c[0], c[1], M[0,0], M[1,0]]          # position of the picture centre, scale, angle
cache = f"{HERE}/work/stab.pkl"; key = [os.path.getsize(SRC), idx[0], idx[-1]]
if os.path.exists(cache) and pickle.load(open(cache,"rb"))[0] == key: par = pickle.load(open(cache,"rb"))[1]
else:
    with Pool(4) as p: par = p.map(lock, idx, chunksize=8)
    pickle.dump((key, par), open(cache,"wb"))
par = gaussian_filter1d(np.array(par), 1.3, axis=0); STAB = {}
for i, (cx, cy, a, b) in zip(idx, par):
    R = np.array([[a,-b],[b,a]]); t = np.array([cx,cy]) - R @ [308,660]; STAB[i] = np.vstack([np.column_stack([R, t]), [0,0,1]])

QUAD = np.float32([[128,337],[495,336],[480,992],[118,975]])           # corners of the video on the laptop, in the reference frame
TIGHT = cv2.getPerspectiveTransform(QUAD, np.float32([[0,0],[W,0],[W,H],[0,H]]))
def crop(x, y, w, h): return np.array([[W/w,0,-x*W/w],[0,H/h,-y*H/h],[0,0,1.]])
def zoom(z, cx=540, cy=760): return np.array([[z,0,cx-z*cx],[0,z,cy-z*cy],[0,0,1.]])
def grade(f):                                                            # less blue: borrow red from green, lower blue
    b, g, r = [f[...,k] for k in range(3)]
    o = np.stack([.85*b + .03*g, .97*g + .05*r, .62*r + .56*g], -1); o = 255*np.clip(o/255, 0, 1)**.96
    l = o.mean(-1, keepdims=True); return np.clip(l + (o-l)*.92, 0, 255)
def sharpen(f, s, k): return np.clip(f + k*(f - cv2.GaussianBlur(f, (0,0), s)), 0, 255)
YY, XX = np.mgrid[0:1280, 0:720]
def clean(f, i):                                                         # YouTube's red progress line and small button, visible in the first moments
    if pts[i] > 8.40: return f
    q = cv2.warpPerspective(f, STAB[i], (720,1280)).astype(int); red = (q[...,2] - q[...,1]).astype(float); red[abs(YY - (939+.038*XX)) > 11] = -99
    xs = np.arange(60, 620); ys = red[:,xs].argmax(0); ok = red[ys,xs] > -30; xs, ys = xs[ok], ys[ok]; c = np.array([.038, 939.])
    for _ in range(6):
        e = ys - np.polyval(c, xs); k = abs(e) < 5
        if k.sum() > 80: c = np.polyfit(xs[k], ys[k], 1)
    back = lambda m: cv2.warpPerspective(m.astype(np.uint8), np.linalg.inv(STAB[i]), (720,1280), flags=cv2.INTER_NEAREST)
    f = f.copy(); btn = back((abs(XX-292) < 24) & (abs(YY-974) < 19))       # the button sits on the plain table: fill each row from its two sides
    for y in np.where(btn.any(1))[0]:
        x = np.where(btn[y])[0]; a, b = x[0], x[-1]; w = np.linspace(0, 1, b-a+1)[:,None]
        f[y,a:b+1] = f[y,a-6:a].mean(0)*(1-w) + f[y,b+1:b+7].mean(0)*w
    m = back(abs(YY - np.polyval(c, XX)) < 4.2); return cv2.inpaint(f, m, 4, cv2.INPAINT_TELEA)
scr = np.zeros((1280,720), np.float32); cv2.fillConvexPoly(scr, np.int32([[0,326],[719,336],[719,1008],[0,982]]), 1.); scr = cv2.GaussianBlur(scr, (0,0), 3)
shade = np.linspace(0, 1, H)[:,None,None]; low = 1 - .6*np.clip((shade-.84)/.13, 0, 1); shade = 1 - .35*np.clip((shade-.60)/.40, 0, 1)

N = len(seq) + P["end_frames"]
def draw(n):
    cv2.setNumThreads(1)
    ov = cv2.imread(f"{HERE}/work/ov/{n:04d}.png", cv2.IMREAD_UNCHANGED).astype(np.float32)
    if n < len(seq):
        sh, a, i = seq[n]; f = frames[i]
        if sh == "me":
            o = cv2.warpPerspective(f, crop(112,200,608,1080), (W,H), flags=cv2.INTER_LANCZOS4).astype(np.float32); o = sharpen(o, 2.0, .45) * low
        elif sh == "wide":
            T = crop(38,125,540,960) @ STAB[i]; o = cv2.warpPerspective(clean(f, i), T, (W,H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            m = cv2.warpPerspective(scr, crop(38,125,540,960), (W,H))[...,None]; o = sharpen(o*(1-m) + grade(o)*m, 2.0, .45)
        else:
            z = [q for t, q in P["punch"] if a >= t-1e-3][-1]; T = zoom(z) @ TIGHT @ STAB[i]
            o = cv2.warpPerspective(clean(f, i), T, (W,H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            o = sharpen(grade(o), 3.0, .55) * shade
    else: o = np.zeros((H,W,3), np.float32)
    if ov.shape[2] == 3: return ov.astype(np.uint8).tobytes()           # end screen, fully opaque
    al = ov[...,3:]/255; return np.clip(o*(1-al) + ov[...,:3]*al + .5, 0, 255).astype(np.uint8).tobytes()
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-crf","15","-preset","fast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"{HERE}/work/picture.mp4"], stdin=subprocess.PIPE)
with Pool(4) as p:
    for b in p.imap(draw, range(N), chunksize=4): enc.stdin.write(b)
enc.stdin.close(); assert enc.wait() == 0; print("picture frames", N)
