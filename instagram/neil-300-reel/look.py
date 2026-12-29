"""Colour of the two parts. Input and output: float32 BGR 0..255."""
import numpy as np, cv2
def sat(o, k): l = (o @ np.float32([.11,.59,.30]))[...,None]; return l + (o-l)*k
def curve(o, pts):
    x, y = zip(*pts); lut = np.interp(np.arange(256), x, y).astype(np.float32); return lut[np.clip(o,0,255).astype(np.uint8)]
def sharpen(f, s, k): return f + k*(f - cv2.GaussianBlur(f, (0,0), s))
def neil(f):                                   # laptop screen: remove the blue cast, bring back black and contrast
    b, g, r = [f[...,k] for k in range(3)]
    o = np.stack([.72*b + .04*g, .90*g + .06*r, .88*r + .34*g], -1)
    o = curve(o, [(0,0),(22,4),(60,46),(128,134),(200,214),(255,250)])
    d = o[...,0:1] - o[...,2:3]; k = np.clip(d/90, 0, 1)      # strong blues only: calmer
    return sat(o, .96)*(1-k) + sat(o, .70)*k
def me(f, eye, wid):                           # opening: hold back the burnt sky, lift the face, a little contrast and warmth
    h, w = f.shape[:2]; Y, X = np.ogrid[:h, :w]; cx, cy = eye[0], eye[1] + .55*wid
    face = np.exp(-(((X-cx)/(1.0*wid))**2 + ((Y-cy)/(1.35*wid))**2)**1.6)[...,None].astype(np.float32)
    o = curve(f, [(0,0),(30,22),(80,82),(130,142),(190,202),(235,234),(255,244)])
    o = o * (1 + .20*face)
    l = (f @ np.float32([.11,.59,.30]))[...,None]; sky = np.clip((l-205)/40, 0, 1) * np.clip(1.25 - Y[...,None]/(.42*h), 0, 1)
    o = o * (1 - sky*np.float32([.0,.045,.11]))      # burnt white becomes a soft blue
    o = o * np.float32([.955, 1.0, 1.035]); return sat(o, 1.08)
