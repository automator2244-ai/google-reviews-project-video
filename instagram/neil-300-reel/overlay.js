// Text layer: one transparent PNG per frame, drawn by Chromium so Hebrew and numbers are laid out correctly. usage: node overlay.js [frame,frame]
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const dir = __dirname, out = path.join(dir, "work/ov"), only = process.argv[2] && process.argv[2].split(",").map(Number); fs.mkdirSync(out, { recursive: true });
  const plan = JSON.parse(fs.readFileSync(path.join(dir, "plan.json"))), N = plan.segments.reduce((a, s) => a + s.frames, 0) + plan.end_frames, list = only || Array.from({ length: N }, (_, i) => i);
  const b = await chromium.launch(); let next = 0;
  await Promise.all(Array.from({ length: 4 }, async () => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on("pageerror", (e) => { console.error(e); process.exit(1); });
    await p.goto("file://" + path.join(dir, "overlay.html")); await p.evaluate((q) => init(q), plan);
    for (let i; (i = next++) < list.length; ) { await p.evaluate((n) => seek(n), list[i]); await p.screenshot({ path: path.join(out, String(list[i]).padStart(4, "0") + ".png"), omitBackground: true }); }
  }));
  await b.close(); console.log("overlay frames", list.length);
})();
