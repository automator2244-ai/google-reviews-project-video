"""The picture without text: cuts, framing, straightened laptop screen, colour, zooms and the whip.
usage: picture.py ME.mp4 NEIL.mp4 [--task face_landmarker.task]  ->  work/base.mp4   (run track.py first)"""
import sys, json, subprocess, os
from multiprocessing import Pool
import cv2, numpy as np
from scipy.ndimage import gaussian_filter1d
import look
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
P = json.load(open(f"{HERE}/plan.json")); FPS = P["fps"]
def load(src, a, b):                 # every real frame between a and b (the phone's frame rate varies; 30 fps is chosen by time below)
    pts = np.array([float(x.strip(",")) for x in subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","frame=pts_time","-of","csv=p=0",src], text=True).split()])
    raw = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-fps_mode","passthrough","-f","rawvideo","-pix_fmt","bgr24","-"], stdout=subprocess.PIPE); T, F = [], []
    for t in pts:
        f = np.frombuffer(raw.stdout.read(720*1280*3), np.uint8)
        if t > b: break
        if t >= a: T.append(t); F.append(f.reshape(1280,720,3))
    raw.kill(); return np.array(T), F
MT, MF = load(sys.argv[1], 1.4, 5.0); NT, NF = load(sys.argv[2], 2.6, 14.7)
face = np.load(f"{HERE}/work/face_me.npy"); face = face[(face[:,0] >= 1.4) & (face[:,0] <= 5.0)]
EX, EY, EW = [gaussian_filter1d(face[:,k], 5) for k in (1,2,3)]; eye = lambda t: tuple(np.interp(t, face[:,0], v) for v in (EX,EY,EW))
q = np.load(f"{HERE}/work/quad.npz"); QT, QQ = q["t"], q["q"]
near = lambda T, t: int(np.argmin(abs(T - t)))
segs = []; n = 0
for s in P["segments"]: segs.append({**s, "f0": n}); n += s["frames"]
CUT, END = segs[3]["f0"], n
out3 = lambda x: 1 - (1 - min(1, max(0, x)))**3

def me_frame(n):
    s = [s for s in segs[:3] if n >= s["f0"]][-1]; k = n - s["f0"]; t = s["audio_in"] + k/FPS + P["me_offset"]
    f = MF[near(MT, t)].astype(np.float32); ex, ey, ew = eye(t)
    if s["id"] == "A":               # full frame, quick push in on the first hit and then a slow one
        z = 1 + .075*out3(k/6) + .02*k/s["frames"]; h = 1280/z; y0 = 405 - 405/z; w = 720/z; x0 = np.clip(.5*(ex + 360) - w/2, 0, 720 - w)
    else:                            # close-ups follow the eyes
        w = (540 if s["id"] == "B" else 462) * (1 - .035*k/s["frames"]); h = w*16/9; x0 = np.clip(ex - w/2, 0, 720 - w); y0 = np.clip(ey - .37*h, 0, 1280 - h)
    g = look.me(f, (ex, ey), ew); M = np.float32([[W/w,0,-x0*W/w],[0,H/h,-y0*H/h]])
    o = cv2.warpAffine(g, M, (W,H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    o = look.sharpen(o, 2.2, .4)
    if s["id"] == "A" and k < 4:     # zoom blur while the push is fast
        acc = o.copy(); m = 7
        for i in range(1, m): acc += cv2.warpAffine(o, cv2.getRotationMatrix2D((540, 1000), 0, 1 + i/m*(.05, .035, .02, .01)[k]), (W,H), borderMode=cv2.BORDER_REPLICATE)
        o = acc/m
    return o
def neil_time(n):
    a = segs[3]["audio_in"] + (n - CUT)/FPS; lag = P["neil_lag"]
    if a < 3.72: return max(2.88, a - .57)      # the player started 0.45 s early and then froze until 4.28; use its moving frames, after the play button is gone
    return a - lag
def neil_frame(n):
    t = neil_time(n); i = near(NT, t); f = cv2.GaussianBlur(NF[i], (0,0), .55); qd = np.stack([[np.interp(NT[i], QT, QQ[:,c,d]) for d in (0,1)] for c in range(4)])
    sh = [s for s in P["neil_shots"] if n >= s[0]] or P["neil_shots"][:1]; f0, z, b = sh[-1]; f1 = ([s[0] for s in P["neil_shots"] if s[0] > n and s[0] > f0] or [END])[0]
    zz = 1 + .03*max(0, n - f0)/(f1 - f0)       # slow push inside every shot, around the face
    M = cv2.getPerspectiveTransform(np.float32(qd + [[3,4],[-3,4],[-3,-5],[3,-5]]), np.float32([[0,0],[W,0],[W,H],[0,H]]))
    A = np.array([[zz,0,540*(1-zz)],[0,zz,(330 if b else 200)*(1-zz)],[0,0,1.]]) @ np.array([[z,0,540*(1-z)],[0,z,b],[0,0,1.]])
    o = look.neil(cv2.warpPerspective(f, A @ M, (W,H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)); o = look.sharpen(o, 2.5, .5)
    a, b = P["focus"]; k = out3((n - a + 1)/5) * (1 - out3((n - b + 6)/6))
    if k > 0:                        # behind the big card: the picture is blurred and dark (the recording is frozen here)
        s = cv2.GaussianBlur(cv2.resize(o, (270,480), interpolation=cv2.INTER_AREA), (0,0), .3 + 9*k); o = o*(1-min(1,k*2)) + cv2.resize(s, (W,H), interpolation=cv2.INTER_CUBIC)*min(1,k*2); o = o*(1 - .55*k) + np.float32([28,40,4])*.35*k
    return o
def whip(n):                         # both pictures side by side, sliding fast with sideways blur
    a, b = P["whip"]; ease = lambda p: p*p*(3-2*p); p = (n - a + .5)/(b - a); m = 24; acc = np.zeros((H,W,3), np.float32)
    A = np.clip(me_frame(min(n, CUT-1)), 0, 255); B = np.clip(neil_frame(max(n, CUT)), 0, 255); strip = np.concatenate([B, A], 1)   # moves to the right: Neil comes in from the left
    for i in range(m):
        x = W*(1 - ease(np.clip(p + (i/(m-1) - .5)*1.0/(b-a), 0, 1))); acc += cv2.warpAffine(strip, np.float32([[1,0,-x],[0,1,0]]), (W,H), borderMode=cv2.BORDER_REPLICATE)
    return acc/m
YY = np.linspace(0, 1, H, dtype=np.float32)[:,None,None]
def draw(n):
    cv2.setNumThreads(1); a, b = P["whip"]
    o = whip(n) if a <= n < b else me_frame(n) if n < CUT else neil_frame(n)
    o = o * (1 - .38*np.clip((YY-.80)/.20, 0, 1))
    return np.clip(o + .5, 0, 255).astype(np.uint8).tobytes()
if __name__ == "__main__":
    if os.environ.get("ONLY"):       # ONLY="0,30,90" writes single frames for a quick look
        for n in map(int, os.environ["ONLY"].split(",")): cv2.imwrite(f"{HERE}/work/f{n:04d}.png", np.frombuffer(draw(n), np.uint8).reshape(H,W,3))
        sys.exit()
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-crf","12","-preset","veryfast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"{HERE}/work/base.mp4"], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for f in p.imap(draw, range(END), chunksize=4): enc.stdin.write(f)
    enc.stdin.close(); assert enc.wait() == 0; print("picture frames", END)
