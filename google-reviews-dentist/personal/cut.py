"""Shortens Bnaya's part. Input: google-reviews-v2/assets/video/personal.mp4 (already cut and at 1.3x) and a clean
voice track (demucs htdemucs_ft on the same file, because music is baked into it). Output: assets/video/personal.mp4
with voice only, and the caption list written into cards/personal.html.
Usage: python3 personal/cut.py voice.wav workdir"""
import json, re, subprocess, sys, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
voice, W = sys.argv[1], sys.argv[2]
src = root + "/../google-reviews-v2/assets/video/personal.mp4"
SPEED = 1.05
# (start, end, extra zoom). The zoom hides a jump cut where the source framing is the same on both sides.
SEGS = [(0.0, 17.12, 1.0),      # hello ... "עשרות"
        (17.65, 20.48, 1.08),   # "מטופלים כל חודש" ... "ביקורות" (dropped: "ואפילו מאות")
        (22.08, 26.46, 1.0),    # "אז בניתי" ... "בוואטסאפ"
        (29.12, 34.63, 1.0),    # "מגיע בלחיצה אחת" ... "מתקשרים" (dropped: how was it / whoever is happy)
        (43.16, 52.98, 1.0)]    # "ואתם" ... end (dropped: the unhappy patient branch)
ZOOM_IN = [(43.16, 46.564, 1.08)]
TEXT = {"הודעה קצרה [בוואטסאפ]": "הודעה קצרה [בוואטסאפ],"}
SKIP = {"ואפילו מאות מטופלים כל חודש,": (17.65, "מטופלים כל חודש,")}
parts = []
for a, b, z in SEGS:
    cuts = [(a, b, z)]
    for x, y, zz in ZOOM_IN:
        if a <= x < b: cuts = [c for c in [(a, x, z), (x, y, zz), (y, b, z)] if c[1] - c[0] > 0.02]
    parts += cuts
fc, n = "", len(parts)
t = 0; marks = []
for i, (a, b, z) in enumerate(parts):
    a, b = round(a * 30) / 30, round(b * 30) / 30
    zoom = f",scale=iw*{z}:ih*{z}:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.42" if z > 1 else ""
    fc += f"[0:v]trim=start={a:.5f}:end={b:.5f},setpts=PTS-STARTPTS{zoom},setsar=1[v{i}];"
    fc += f"[1:a]atrim=start={a:.5f}:end={b:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.012:.4f}:d=0.012[a{i}];"
    marks.append((a, b, t)); t += b - a
fc += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca];"
fc += f"[cv]setpts=PTS/{SPEED},fps=30,format=yuv420p[v];[ca]rubberband=tempo={SPEED}:pitchq=quality:formant=preserved,aresample=48000[a]"
os.makedirs(root + "/assets/video", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", voice, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "30", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", root + "/assets/video/personal.mp4"], check=True)
def mp(x):
    for a, b, o in marks:
        if a - 0.06 <= x <= b + 0.06: return round((o + min(max(x, a), b) - a) / SPEED, 3)
caps = []
for c in json.load(open(root + "/../google-reviews-v2/personal/captions-timing.json", encoding="utf8")):
    s, e, txt = c["t0"], c["t1"], c["text"]
    if txt in SKIP: s, txt = SKIP[txt]
    if mp(s) is None or mp((s + e) / 2) is None: continue
    caps.append([mp(s), mp(min(e, max(b for a, b, _ in marks if a - 0.06 <= s))), TEXT.get(txt, txt)])
for i in range(len(caps) - 1): caps[i][1] = caps[i + 1][0]
dur = round(t / SPEED, 2)
h = open(root + "/cards/personal.html", encoding="utf8").read()
h = re.sub(r"const CAPS = \[.*?\]\];", lambda m: "const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";", h, flags=re.S)
h = re.sub(r'data-duration="[\d.]+"', f'data-duration="{dur}"', h)
open(root + "/cards/personal.html", "w", encoding="utf8").write(h)
print(dur); [print(c) for c in caps]
