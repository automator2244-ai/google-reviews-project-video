// cover.jpg: Bnaya's face with the title. usage: node cover.js FRAME.png OUT.jpg   (title kept inside the 3:4 area of the profile grid)
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("file://" + path.join(__dirname, "overlay.html")); await p.evaluate((q) => init(q), JSON.parse(fs.readFileSync(path.join(__dirname, "plan.json"))));
  const img = "data:image/png;base64," + fs.readFileSync(process.argv[2]).toString("base64");
  await p.evaluate(async (src) => { seek(0); document.getElementById("cap").style.display = "none"; document.getElementById("hook").style.top = "300px";
    const i = new Image(); i.src = src; i.style.cssText = "position:absolute;inset:0;width:1080px;height:1920px"; await i.decode(); const g = document.createElement("div"); g.style.cssText = "position:absolute;inset:1560px 0 0 0;background:linear-gradient(transparent,rgba(0,0,0,.65))"; document.getElementById("s").prepend(g); document.getElementById("s").prepend(i); }, img);
  await p.screenshot({ path: process.argv[3], type: "jpeg", quality: 93 }); await b.close();
})();
