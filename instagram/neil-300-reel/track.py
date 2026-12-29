"""Finds the four corners of Neil's video on the laptop screen in every frame, and saves them smoothed.
usage: track.py NEIL.mp4 -> work/quad.npz"""
import sys, os, subprocess, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, median_filter
SRC, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
pts = [float(x.strip(",")) for x in subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","frame=pts_time","-of","csv=p=0",SRC], text=True).split()]
raw = subprocess.Popen(["ffmpeg","-v","error","-i",SRC,"-fps_mode","passthrough","-f","rawvideo","-pix_fmt","bgr24","-"], stdout=subprocess.PIPE)
def fit(u, v):                       # robust line v = a*u + b
    k = np.ones(len(u), bool)
    for _ in range(8):
        c = np.polyfit(u[k], v[k], 1); e = abs(v - np.polyval(c, u)); k = e < max(1.5, 2*np.median(e[k]))
    return c
def meet(vert, hor):                 # x = a*y+b  and  y = c*x+d
    a, b = vert; c, d = hor; y = (c*b + d)/(1 - a*c); return [a*y + b, y]
T, Q = [], []
for t in pts:
    f = np.frombuffer(raw.stdout.read(720*1280*3), np.uint8).reshape(1280,720,3)
    if t < 2.6: continue
    if t > 14.7: break
    g = cv2.GaussianBlur(f.max(2).astype(np.float32), (0,0), 1.2); gx = np.gradient(g, axis=1); gy = np.gradient(g, axis=0)
    ys = np.arange(330, 1100, 8); xs = np.arange(90, 590, 8)
    L = fit(ys, 6 + gx[ys, 6:75].argmax(1)); R = fit(ys, 590 - (0 - (-gx[ys, 590:665]).argmax(1)))
    U = fit(xs, 105 + gy[105:190][:, xs].argmax(0)); D = fit(xs, 1170 + (-gy[1170:1225][:, xs]).argmax(0))
    T.append(t); Q.append([meet(L,U), meet(R,U), meet(R,D), meet(L,D)])
raw.kill(); T, Q = np.array(T), np.array(Q); r = Q.reshape(len(Q), 8); m = median_filter(r, (9,1)); s = gaussian_filter1d(m, 2.5, axis=0)
print("frames", len(T), "raw jitter px", np.abs(r - s).mean(0).round(2), "\nfirst", s[0].round(), "\nlast", s[-1].round())
np.savez(f"{HERE}/work/quad.npz", t=T, q=s.reshape(-1,4,2))
