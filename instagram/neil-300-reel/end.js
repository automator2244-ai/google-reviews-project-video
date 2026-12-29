// The end card used in all the other videos, one image per frame. -> work/end/%04d.png
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const P = JSON.parse(fs.readFileSync(path.join(__dirname, "plan.json"))), out = path.join(__dirname, "work/end"); fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); let next = 0;
  await Promise.all(Array.from({ length: 3 }, async () => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on("pageerror", (e) => { console.error(e); process.exit(1); });
    await p.goto("file://" + path.join(__dirname, "end/outro.html")); await p.waitForFunction(() => !!(window.__timelines && window.__timelines.outro));
    for (let i; (i = next++) < P.end_frames; ) { await p.evaluate((t) => { window.__timelines.outro.seek(t, false); }, P.end_card.skip + i / P.fps); await p.screenshot({ path: path.join(out, String(i).padStart(4, "0") + ".png") }); }
  }));
  await b.close(); console.log("end card frames", P.end_frames);
})();
