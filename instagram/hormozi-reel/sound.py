"""Sound: cleans and levels the speech, adds a short whoosh and a quiet original beat.
usage: sound.py SOURCE.mp4   ->  work/mix.wav, work/nomusic.wav.  If music.mp3 is in this folder it is used instead of the beat."""
import sys, json, subprocess, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.ndimage import gaussian_filter1d
SRC, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); SR = 48000; P = json.load(open(f"{HERE}/plan.json")); FPS = P["fps"]; WK = f"{HERE}/work"
def ff(*a): return subprocess.run(["ffmpeg","-hide_banner","-y",*a], capture_output=True, text=True, check=True).stderr
def lufs(x):
    sf.write(f"{WK}/_m.wav", x, SR); t = ff("-i",f"{WK}/_m.wav","-af","ebur128=peak=true","-f","null","-").split("Summary:")[1]
    return float(t.split("I:")[1].split("LUFS")[0]), float(t.split("Peak:")[1].split("dBFS")[0])
# gentle clean-up on the whole recording, so the noise reduction knows the room
ff("-i",SRC,"-vn","-ac","1","-ar",str(SR),"-af","highpass=f=75,afftdn=nr=9:nf=-58:tn=1",f"{WK}/_clean.wav"); x, _ = sf.read(f"{WK}/_clean.wav")
segs = P["segments"]; n0 = 0; T = sum(s["frames"] for s in segs); N = int((T + P["end_frames"])/FPS*SR); voice = np.zeros(N); parts = {}
for s in segs:
    n = int(s["frames"]/FPS*SR); a = int(round(s["audio_in"]*SR)); y = x[a:a+n].copy(); f = int(.012*SR); r = np.linspace(0,1,f); y[:f] *= r; y[-f:] *= r[::-1]
    parts[s["id"]] = (n0, n); voice[n0:n0+n] = y; n0 += n
me = parts["me"][1] + parts["him"][1]
def level(y, eq):
    sf.write(f"{WK}/_p.wav", y, SR); ff("-i",f"{WK}/_p.wav","-af",eq+",acompressor=threshold=-38dB:ratio=2.5:attack=8:release=140:makeup=1",f"{WK}/_q.wav"); z, _ = sf.read(f"{WK}/_q.wav"); z = z[:len(y)]
    pad = np.concatenate([z]*max(1, int(4*SR/len(z))+1)); return z * 10**((-16-lufs(pad)[0])/20)
voice[:me] = level(voice[:me], "equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2")
voice[me:n0] = level(voice[me:n0], "equalizer=f=180:t=q:w=.9:g=3,equalizer=f=900:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1:g=2")
# whoosh, centred on the cut to Alex
rng = np.random.default_rng(3); L = int(.34*SR); t = np.arange(L)/L; nz = rng.standard_normal(L); lo = sosfilt(butter(2,[300,1400],"band",fs=SR,output="sos"),nz); hi = sosfilt(butter(2,[1400,6000],"band",fs=SR,output="sos"),nz)
w = (lo*(1-t)+hi*t*.9)*np.sin(np.pi*t**1.25)**2.2; w *= .10/np.abs(w).max(); fx = np.zeros(N); c = parts["me"][1]; s0 = c-int(.17*SR); fx[s0:s0+L] += w
# music
if os.path.exists(f"{HERE}/music.mp3"):
    ff("-stream_loop","-1","-i",f"{HERE}/music.mp3","-t",str(N/SR),"-ac","2","-ar",str(SR),f"{WK}/_mu.wav"); mu, _ = sf.read(f"{WK}/_mu.wav"); mu = np.pad(mu,((0,max(0,N-len(mu))),(0,0)))[:N]
else:
    bpm = 96; b = 60/bpm; mu = np.zeros((N+SR*3,2)); hz = lambda m: 440*2**((m-69)/12)
    def put(at, y, pan=0., g=1.):
        i = int(at*SR); e = min(len(mu), i+len(y)); mu[i:e,0] += g*y[:e-i]*(1-pan)*.7; mu[i:e,1] += g*y[:e-i]*(1+pan)*.7
    def pluck(m, d=.9): t = np.arange(int(d*SR))/SR; f = hz(m); return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.12*np.sin(6*np.pi*f*t)*np.exp(-t*16))*np.exp(-t*4.6)*np.minimum(1,t/.004)
    def pad(m, d): t = np.arange(int(d*SR))/SR; f = hz(m); return sum(np.sin(2*np.pi*f*q*t+q*9) for q in (.997,1,1.003))/3*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.5)
    def kick(): t = np.arange(int(.22*SR))/SR; return np.sin(2*np.pi*(48*t+5.2*(1-np.exp(-t*28))))*np.exp(-t*17)
    def hat(): t = np.arange(int(.05*SR))/SR; h = rng.standard_normal(len(t)); return sosfilt(butter(2,7000,"high",fs=SR,output="sos"),h)*np.exp(-t*90)
    chords = [(45,[57,60,64,71]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,69])]; pat = [0,2,1,3,2,1,3,2]; bar = 0
    while bar*4*b < N/SR+.5:
        root, ch = chords[bar%4]; t0 = bar*4*b
        for m in ch[:3]: put(t0, pad(m, 4*b+.4), 0, .16)
        for k in (0,1.5,2.5): put(t0+k*b, pluck(root, .7), 0, .5)
        for k, p in enumerate(pat): put(t0+k*b/2+(.012 if k%2 else 0), pluck(ch[p]+12), (-.35,.35)[k%2], .26 if k%4 else .34)
        for k in (0,2): put(t0+k*b, kick(), 0, .75)
        for k in range(8): put(t0+k*b/2, hat(), .2, .10 if k%2 else .05)
        bar += 1
    mu = mu[:N]
speech = voice + fx; g = 10**((-14-lufs(np.stack([speech[:n0]]*2,1))[0])/20)
def finish(st):   # true-peak limiter, then exact -14 LUFS
    for _ in range(4):
        up = np.abs(st).max(1); th = 10**(-2.0/20); need = np.minimum(1, th/np.maximum(up,1e-9)); k = int(.004*SR)
        from scipy.ndimage import minimum_filter1d
        gn = gaussian_filter1d(minimum_filter1d(need, 2*k+1), k/2.5); st = st*gn[:,None]; l, p = lufs(st); st = st*10**((-14-l)/20)
        if abs(l+14) < .05: break
    return st
sp = np.stack([speech*g]*2, 1); l = lufs(sp[:n0])[0]
mu = mu*10**((l-20-lufs(mu)[0])/20)                                       # 20 dB under the speech
tt = np.arange(N)/SR; e = n0/SR; env = 10**((9*np.clip((tt-e)/.5,0,1))/20)*np.clip(tt/.25,0,1)*np.clip((N/SR-tt)/.7,0,1)   # comes up on the end screen, then fades
mu *= env[:,None]
for name, y in (("nomusic", sp), ("mix", sp+mu)):
    y = finish(y); sf.write(f"{WK}/{name}.wav", y, SR, subtype="PCM_24"); a = lufs(y); print(name, "LUFS/peak", a, "me", lufs(y[:me].repeat(1,0) if me>SR else y)[0], "alex", lufs(y[me:n0])[0])
print("music under speech", round(lufs(mu[me:n0])[0]-lufs(sp[me:n0])[0],1), "dB; length", N/SR)
