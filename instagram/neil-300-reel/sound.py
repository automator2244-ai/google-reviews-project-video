"""Sound: cleans and levels both voices, adds five small effects and an original 111 BPM track whose hits land on the cuts.
usage: sound.py ME.mp4 NEIL.mp4 -> work/mix.wav, work/nomusic.wav.   If music.mp3 is in this folder it replaces the original track."""
import sys, json, subprocess, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); WK = f"{HERE}/work"; SR = 48000; P = json.load(open(f"{HERE}/plan.json")); FPS = P["fps"]; SRC = {"me": sys.argv[1], "neil": sys.argv[2]}
rng = np.random.default_rng(5); db = lambda x: 10**(x/20); bp = lambda y, a, b: sosfilt(butter(2, [a,b], "band", fs=SR, output="sos"), y); hp = lambda y, a: sosfilt(butter(2, a, "high", fs=SR, output="sos"), y)
def ff(*a): return subprocess.run(["ffmpeg","-hide_banner","-y",*a], capture_output=True, text=True, check=True).stderr
def lufs(x, nm="_m"):
    sf.write(f"{WK}/{nm}.wav", x, SR); t = ff("-i",f"{WK}/{nm}.wav","-af","ebur128=peak=true","-f","null","-").split("Summary:")[1]
    return float(t.split("I:")[1].split("LUFS")[0]), float(t.split("Peak:")[1].split("dBFS")[0])
EQ = {"me":   "highpass=f=95,afftdn=nr=10:nf=-46:tn=1,equalizer=f=230:t=q:w=1:g=-2,equalizer=f=3300:t=q:w=1:g=2.5,equalizer=f=7500:t=q:w=1:g=1",
      "neil": "highpass=f=85,afftdn=nr=8:nf=-62:tn=1,equalizer=f=170:t=q:w=.9:g=3.5,equalizer=f=850:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1:g=1.5"}
x = {}
for k in SRC: ff("-i",SRC[k],"-vn","-ac","1","-ar",str(SR),"-af",EQ[k],f"{WK}/_{k}.wav"); x[k], _ = sf.read(f"{WK}/_{k}.wav")
T = sum(s["frames"] for s in P["segments"]); N = round((T + P["end_frames"])/FPS*SR); voice = {k: np.zeros(N) for k in SRC}; f = 0; start = {}
for s in P["segments"]:
    i = round(f/FPS*SR); start[s["id"]] = i; n = round(s["frames"]/FPS*SR); a = round(s["audio_in"]*SR); y = x[s["src"]][a:a+n].copy(); r = np.linspace(0, 1, int(.010*SR)); y[:len(r)] *= r; y[-len(r):] *= r[::-1]
    voice[s["src"]][i:i+n] = y; f += s["frames"]
CUT, END = start["N"], round(T/FPS*SR)
for k, (a, b) in {"me": (0, CUT), "neil": (CUT, END)}.items():      # same loudness for both people
    sf.write(f"{WK}/_p.wav", voice[k][a:b], SR); ff("-i",f"{WK}/_p.wav","-af","acompressor=threshold=-34dB:ratio=2.6:attack=8:release=130",f"{WK}/_q.wav"); z = sf.read(f"{WK}/_q.wav")[0][:b-a]
    z = z*db(-16 - lufs(np.concatenate([z]*max(1, int(4*SR/len(z)) + 1)))[0]); voice[k][a:a+len(z)] = z
speech = voice["me"] + voice["neil"]
def sec(d): return np.arange(int(d*SR))/SR
def at(dst, t, y, g=1.):
    i = int(t*SR); j = max(0, -i); i = max(0, i); e = min(len(dst), i + len(y) - j); dst[i:e] += g*y[j:j+e-i]
# effects: whoosh on the whip and three soft pops for the cards
fx = np.zeros(N); L = int(.36*SR); t = np.arange(L)/L; nz = rng.standard_normal(L); w = (bp(nz,250,1300)*(1-t) + bp(nz,1300,6500)*t*.9)*np.sin(np.pi*t**1.2)**2; at(fx, CUT/SR - .19, w/abs(w).max(), .22)
def pop(f0): t = sec(.09); return np.sin(2*np.pi*(f0*t + f0*.9*(1-np.exp(-t*60))/60))*np.exp(-t*48)*np.minimum(1, t/.002)
for fr, h in ((P["cards"]["a_in"], 430), (P["cards"]["b_in"], 520), (P["date"]["in"], 470)): at(fx, fr/FPS, pop(h), .13)
ff("-i",f"{HERE}/../../google-reviews-general/assets/audio/click-soft.mp3","-ac","1","-ar",str(SR),f"{WK}/_c.wav"); ck = sf.read(f"{WK}/_c.wav")[0]
at(fx, T/FPS + P["end_card"]["tap"] - P["end_card"]["skip"], ck/abs(ck).max(), .13)      # the finger taps the button
# music
mu = np.zeros((N + 3*SR, 2)); hits = np.zeros((N + 3*SR, 2)); b = P["beat"]; c, e = CUT/SR, END/SR
if os.path.exists(f"{HERE}/music.mp3"):
    ff("-stream_loop","-1","-i",f"{HERE}/music.mp3","-t",str(N/SR),"-ac","2","-ar",str(SR),f"{WK}/_mu.wav"); m = sf.read(f"{WK}/_mu.wav")[0]; mu[:len(m)] = m[:len(mu)]
else:
    hz = lambda m: 440*2**((m-69)/12)
    def put(dst, t, y, pan=0., g=1.):
        for ch, q in ((0, 1-pan), (1, 1+pan)): at(dst[:,ch], t, y, g*q*.7)
    def saw(f, t, n): return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1, n+1) if f*k < 16000)
    def stab(ch, d=.34):                                   # short bright chord
        t = sec(d); y = sum(saw(hz(m)*q, t, 9) for m in ch for q in (.996, 1.004)); lo = sosfilt(butter(2, 900, "low", fs=SR, output="sos"), y); return (y*np.exp(-t*26)*.6 + lo*np.exp(-t*9))*np.minimum(1, t/.003)/len(ch)
    def bass(m, d): t = sec(d); return np.tanh(1.6*(np.sin(2*np.pi*hz(m)*t) + .28*saw(hz(m), t, 5)))*np.minimum(1, t/.006)*np.minimum(1, (d-t)/.04)
    def kick(): t = sec(.26); return np.sin(2*np.pi*(47*t + 5.6*(1-np.exp(-t*30))))*np.exp(-t*13) + .12*hp(rng.standard_normal(len(t)), 3000)*np.exp(-t*220)
    def clap(): t = sec(.2); y = bp(rng.standard_normal(len(t)), 900, 5200); return y*(np.exp(-t*26) + .7*np.exp(-abs(t-.012)*400) + .6*np.exp(-abs(t-.024)*400))*.7
    def hat(k): t = sec(.09); return hp(rng.standard_normal(len(t)), 7500)*np.exp(-t*k)
    def bell(m): t = sec(.8); f = hz(m); return (np.sin(2*np.pi*f*t + 1.6*np.sin(2*np.pi*f*2*t)*np.exp(-t*9)))*np.exp(-t*5.5)*np.minimum(1, t/.003)
    def boom(): t = sec(1.3); return np.tanh(1.5*np.sin(2*np.pi*(41*t + 7*(1-np.exp(-t*16)))))*np.exp(-t*3.6) + .30*bp(rng.standard_normal(len(t)), 1800, 9000)*np.exp(-t*7)
    prog = [(45, [57,60,64,67]), (41, [57,60,65,69]), (48, [55,60,64,67]), (43, [55,59,62,67])]   # Am7 F C G
    beats = int(N/SR/b) + 1; duck = np.ones(len(mu))
    for k in range(beats):
        t0 = k*b; intro, fin = t0 < c - .01, t0 >= e - .01; bar = ((k-5) % 104)//4 % 4 if not intro else 0; root, ch = prog[bar]; q = (k-5) % 4
        if t0 > N/SR - .75: break
        if not (intro and k in (4,)): put(mu, t0, kick(), 0, .95)
        i = int(t0*SR); r = sec(.30); duck[i:i+len(r)] = np.minimum(duck[i:i+len(r)], .30 + .70*np.minimum(1, r/.26))
        if q in (1, 3) and not intro: put(mu, t0, clap(), 0, .55 if fin else .40)
        put(mu, t0 + b/2, hat(38), .25, .20)
        for z in (0, .25, .5, .75): put(mu, t0 + z*b, hat(110), -.25, .06 if z else .09)
        for z, g in {0: ((0,1.),(.75,.8)), 1: ((.5,1.),), 2: ((0,.8),(.5,.9)), 3: ((.25,.8),(.75,.7))}[q]:
            put(mu, t0 + z*b, stab([m + 12*(j == 0) for j, m in enumerate(ch)]), -.12, .20*g)
        for z in (0, .5, .75): put(mu, t0 + z*b, bass(root - 12 + (12 if z == .75 and q == 3 else 0), b*.24 if z else b*.42), 0, .34)
        if fin:
            for z, m in ((0, ch[(k+1)%4]+12), (.5, ch[(k+3)%4]+12)): put(mu, t0 + z*b, bell(m), .3 if z else -.3, .16)
    mu *= duck[:,None]
    put(hits, 0, boom(), 0, .9); put(hits, c, boom(), 0, .9); put(hits, e, boom(), 0, .55)
    t = sec(.8); put(hits, c - .8, bp(rng.standard_normal(len(t)), 700, 8000)*(t/.8)**3, 0, .30)                      # short riser into the whip
mu, hits = mu[:N], hits[:N]; tt = np.arange(N)/SR; tail = np.clip((N/SR - .02 - tt)/.55, 0, 1)[:,None]
def finish(y):                                                          # true-peak limiter, then exactly -14 LUFS
    for _ in range(6):
        g = minimum_filter1d(np.minimum(1, db(-2.2)/np.maximum(abs(y).max(1), 1e-9)), int(.008*SR)+1); y = y*gaussian_filter1d(g, .0016*SR)[:,None]; l, p = lufs(y); y = y*db(-14 - l)
        if abs(l + 14) < .05 and p < -1.05: break
    return y
s2 = np.stack([speech + fx]*2, 1); l0 = lufs(np.stack([speech[:END]]*2, 1))[0]
mu = mu*db(l0 - 20 - lufs(mu[:END])[0]); up = db(15*np.clip((tt - e)/.12, 0, 1))[:,None]; mu = mu*up*tail
if abs(hits).max() > 0: hits = hits/abs(hits).max()*db(-9.5)*tail
for nm, y in (("nomusic", s2), ("mix", s2 + mu + hits)):
    y = finish(y); sf.write(f"{WK}/{nm}.wav", y, SR, subtype="PCM_24")
    print(nm, "LUFS, true peak:", lufs(y), "| me", lufs(np.concatenate([y[:CUT]]*2))[0], "| neil", lufs(y[CUT:END])[0], "| end", round(20*np.log10(abs(y[END:]).max()+1e-9),1))
print("music under speech:", round(lufs(mu[:END])[0] - l0, 1), "dB   length", N/SR)
