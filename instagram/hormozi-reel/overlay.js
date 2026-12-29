// Draws the text layer (transparent PNG per frame) with Chromium, so Hebrew and numbers are laid out correctly.
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const dir = __dirname, out = path.join(dir, "work/ov"); fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
  const plan = JSON.parse(fs.readFileSync(path.join(dir, "plan.json"))); const N = plan.segments.reduce((a, s) => a + s.frames, 0) + plan.end_frames;
  const b = await chromium.launch(), W = 4; let next = 0;
  await Promise.all(Array.from({ length: W }, async () => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on("pageerror", (e) => { console.error(e); process.exit(1); });
    await p.goto("file://" + path.join(dir, "overlay.html")); await p.evaluate((q) => init(q), plan);
    for (let i; (i = next++) < N; ) { await p.evaluate((t) => seek(t), i / plan.fps); await p.screenshot({ path: path.join(out, String(i).padStart(4, "0") + ".png"), omitBackground: true }); }
  }));
  await b.close(); console.log("overlay frames", N);
})();
