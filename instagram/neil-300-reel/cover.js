// cover.jpg: close-up of Bnaya with the title on his shirt (inside the 3:4 area the profile grid shows). usage: node cover.js FRAME.png OUT.jpg
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("file://" + path.join(__dirname, "overlay.html"));
  await p.evaluate(async (src) => {
    const st = star("var(--star)"); document.body.innerHTML = `<style>#c{position:relative;width:1080px;height:1920px;font-family:Heebo;direction:rtl;overflow:hidden}#c img{position:absolute;inset:0;width:1080px}
      #c .g{position:absolute;inset:1240px 0 0 0;background:linear-gradient(transparent,rgba(4,40,28,.9) 45%)}#c .t{position:absolute;left:60px;right:60px;top:1404px;text-align:center;font-weight:900;font-size:124px;line-height:1.08;color:#fff;text-shadow:0 5px 18px rgba(0,0,0,.6)}#c .t em{color:var(--accent)}
      </style><div id="c"><img src="${src}"><div class="g"></div><div class="t"><bdi>5</bdi> כוכבים?<br><em>זה לא מספיק</em></div></div>`;
    await document.querySelector("img").decode(); await document.fonts.load("900 60px Heebo", "א"); await document.fonts.load("900 60px Heebo", "5"); await document.fonts.ready;
  }, "data:image/png;base64," + fs.readFileSync(process.argv[2]).toString("base64"));
  await p.screenshot({ path: process.argv[3], type: "jpeg", quality: 94 }); await b.close();
})();
