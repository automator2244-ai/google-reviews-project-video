"""Build repo transcripts + Drive docs for a channel, ordered by exact upload date.

Usage: python3 build_from_apify.py <work_dir> <repo_channel_dir> "<Channel name>" "<@handle>" "<Doc label>"
work_dir holds: videos.txt shorts.txt streams.txt (yt-dlp listing),
dates_*.json (exact dates), datasets.txt (johnvc transcript dataset URLs, already
downloaded to dl/t*.json; supreme_coder results in dl/s*.json), guide.md (Hebrew guide).
"""
import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yt_transcripts import to_paragraphs, fmt_time, fmt_duration  # noqa: E402

work, folder = Path(sys.argv[1]), Path(sys.argv[2])
NAME, HANDLE, LABEL = sys.argv[3], sys.argv[4], sys.argv[5]
folder.mkdir(parents=True, exist_ok=True)

kinds, order = {}, []
for kind in ("videos", "shorts", "streams"):
    for line in (work / f"{kind}.txt").read_text().splitlines():
        vid = line.split("|")[0]
        if vid and vid not in kinds:
            kinds[vid] = kind
            order.append(vid)


def parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)


published = {}
for f in work.glob("dates_*.json"):
    for x in json.loads(f.read_text()):
        ts = x.get("date") or x.get("publishDate")
        if x.get("id") and ts:
            published[x["id"]] = parse(ts)

items, channel_id = {}, ""
for f in sorted((work / "dl").glob("t*.json")):
    for it in json.loads(f.read_text()):
        vid = it.get("video_id")
        if vid and str(it.get("success")).lower() == "true" and it.get("timestamped"):
            items[vid] = it
            channel_id = channel_id or it.get("channel_id") or ""
# supreme_coder/youtube-transcript-scraper format, used when johnvc's free allowance ran out
for f in sorted((work / "dl").glob("s*.json")):
    for it in json.loads(f.read_text()):
        det = it.get("videoDetails") or {}
        vid = det.get("videoId") or (it.get("inputUrl") or "").split("v=")[-1]
        if vid and vid not in items and it.get("transcript"):
            items[vid] = {"video_id": vid, "title": det.get("title"), "timestamped": [dict(seg, text=html.unescape(seg.get("text") or "")) for seg in it["transcript"]],
                          "is_generated": it.get("isGenerated"), "language_code": it.get("languageCode"),
                          "video_duration_seconds": det.get("lengthSeconds") or 0}
            channel_id = channel_id or det.get("channelId") or ""

channel = {"name": NAME, "handle": HANDLE, "channel_id": channel_id,
           "url": f"https://www.youtube.com/{HANDLE}",
           "updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
           "source": "Apify johnvc/YoutubeTranscripts and supreme_coder/youtube-transcript-scraper; exact upload dates from grow_media/youtube-channel-video-scraper",
           "dates": "exact"}
(folder / "channel.json").write_text(json.dumps(channel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

TYPE = {"videos": "video", "shorts": "short", "streams": "live stream"}
index_lines, videos = [], []
for vid in order:
    when = published.get(vid)
    date = when.strftime("%Y-%m-%d") if when else ""
    it = items.get(vid)
    video = {"id": vid, "title": "", "date": date, "published": when.isoformat() if when else "",
             "duration": 0, "kind": kinds[vid]}
    if not it:
        index_lines.append(json.dumps({**video, "status": "no_transcript"}, ensure_ascii=False))
        continue
    video["title"] = it.get("title") or ""
    video["duration"] = int(float(it.get("video_duration_seconds") or it.get("total_seconds") or 0))
    snippets = [(float(s.get("start") or 0), s.get("text") or "") for s in it["timestamped"]]
    generated = str(it.get("is_generated")).lower() == "true"
    lang = it.get("language_code") or "en"
    paras = to_paragraphs(snippets)
    name = f"{date or 'nodate'}_{vid}.md"
    lines = [f"# {video['title']}", "",
             f"- video: https://www.youtube.com/watch?v={vid}",
             f"- channel: {NAME} ({HANDLE})",
             f"- date: {date or 'unknown'}",
             f"- duration: {fmt_duration(video['duration'])}",
             f"- type: {TYPE[video['kind']]}",
             f"- transcript: {lang}, {'auto-generated' if generated else 'manual'}", ""]
    lines += [f"[{fmt_time(s)}] {t}" for s, t in paras]
    (folder / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    index_lines.append(json.dumps({**video, "status": "done", "file": name, "lang": lang,
                                   "generated": generated}, ensure_ascii=False))
    videos.append({**video, "when": when, "paras": paras})

(folder / "videos.jsonl").write_text("\n".join(index_lines) + "\n", encoding="utf-8")

# ---------- Drive docs: one timeline, newest first ----------
drive = work / "drive"
drive.mkdir(exist_ok=True)
for old in drive.glob("*.md"):
    old.unlink()

LIMIT = 340_000  # Google Docs limit is 350k characters; keep a margin
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
videos.sort(key=lambda v: v["when"] or EPOCH, reverse=True)
newest = videos[0]["date"] if videos else ""

RULE = ("HOW TO READ THIS (for AI tools): every transcript below carries its exact YouTube upload date. "
        f"The documents are a timeline: part 01 is the newest (latest upload {newest}) and the highest part "
        "number is the oldest. Inside each document the newest video comes first. Advice, prices, tools and "
        "numbers change over time. When two videos disagree, the NEWER video is the creator's current view "
        "and wins; mention the older view only as history, with its date. When you answer, always say the "
        "date of the video you rely on.")


def section(v, paras, piece=""):
    out = [f"## {v['date']} | {TYPE[v['kind']].upper()} | {v['title']}{piece}", "",
           f"Uploaded: {v['date']} (exact) | Length: {fmt_duration(v['duration'])} | "
           f"Link: https://www.youtube.com/watch?v={v['id']}", ""]
    for start, text in paras:
        out += [f"[{fmt_time(start)}] {text}", ""]
    return "\n".join(out) + "\n"


def sections(v):
    """One section per video; a video too long for one document is cut into pieces."""
    whole = section(v, v["paras"])
    if len(whole) <= LIMIT:
        return [whole]
    chunks, cur, size = [], [], 0
    for p in v["paras"]:
        n = len(p[1]) + 12
        if cur and size + n > LIMIT - 2000:
            chunks.append(cur)
            cur, size = [], 0
        cur.append(p)
        size += n
    chunks.append(cur)
    return [section(v, c, f" (piece {i} of {len(chunks)})") for i, c in enumerate(chunks, 1)]


bundles, cur, size = [], [], 0
for v in videos:
    for s in sections(v):
        if cur and size + len(s) > LIMIT:
            bundles.append(cur)
            cur, size = [], 0
        cur.append((v, s))
        size += len(s)
if cur:
    bundles.append(cur)

docs_of = {}
for n, entries in enumerate(bundles, 1):
    hi, lo = entries[0][0]["date"], entries[-1][0]["date"]
    tag = " (newest)" if n == 1 else (" (oldest)" if n == len(bundles) else "")
    title = f"{LABEL} {n:02d}{tag} - {hi} to {lo}"
    count = len({v["id"] for v, _ in entries})
    body = [f"# {title}", "", RULE, "",
            f"This is part {n} of {len(bundles)}. It holds {count} transcripts from {NAME} ({HANDLE}), "
            f"uploaded between {lo} and {hi}, newest first. [mm:ss] marks the minute in the video.", ""]
    body += [s for _, s in entries]
    (drive / f"{title}.md").write_text("\n".join(body), encoding="utf-8")
    for v, _ in entries:
        docs_of.setdefault(v["id"], [])
        if title not in docs_of[v["id"]]:
            docs_of[v["id"]].append(title)
toc = [(v, " + ".join(docs_of[v["id"]])) for v in videos]

idx = [f"# 00 Index - {LABEL}", "", RULE, "",
       f"{len(videos)} transcripts from {NAME} ({HANDLE}), newest first, with exact upload dates.", "",
       "| Uploaded | Type | Length | Title | Link | Document |", "|---|---|---|---|---|---|"]
for v, title in toc:
    idx.append(f"| {v['date']} | {TYPE[v['kind']]} | {fmt_duration(v['duration'])} | "
               f"{v['title'].replace('|', '/')} | https://youtu.be/{v['id']} | {title} |")
(drive / f"00 Index - {LABEL}.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
guide = work / "guide.md"
if guide.exists():
    (drive / "000 קודם תקרא אותי.md").write_text(guide.read_text(encoding="utf-8"), encoding="utf-8")

missing = [v for v in order if v not in items]
nodate = [v["id"] for v in videos if not v["when"]]
print(f"transcripts: {len(videos)} of {len(order)}; missing {len(missing)}: {missing}; no date: {nodate}")
for f in sorted(drive.glob("*.md")):
    print(f"{f.stat().st_size:>9}  {f.name}")

# House rule: no long dashes anywhere in our output, not even inside titles or transcripts.
for f in list(folder.glob("*.md")) + list(folder.glob("*.jsonl")) + list(drive.glob("*.md")):
    t = f.read_text(encoding="utf-8")
    if "\u2014" in t or "\u2013" in t:
        f.write_text(t.replace("\u2014", "-").replace("\u2013", "-"), encoding="utf-8")
