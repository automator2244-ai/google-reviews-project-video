/* End screen for reels, 1080x1920. Usage:
     const end = BrandEndcard.mount(element, { ...texts });   // texts are optional
     end.seek(seconds);                                        // draws the state at that time, 4.5 s in total */
(function () {
  const STAR = "M50 4 L63.5 35.6 L97.6 38.5 L71.8 61 L79.6 94.5 L50 76.8 L20.4 94.5 L28.2 61 L2.4 38.5 L36.5 35.6 Z";
  const DEFAULTS = {
    title: ["רוצים יותר ביקורות", "בגוגל?"],
    body: "אני עוזר לעסקים לקבל אותן באופן קבוע, מהלקוחות שכבר יש להם.",
    button: 'כתבו לי "ביקורות" בהודעה',
    footer: ["בניה", "@ez.path.ai", "ezpath-ai.com"],
  };
  const css = `
  .bec{position:absolute;inset:0;background:var(--bg);color:var(--text);font-family:Heebo;direction:rtl;text-align:center;overflow:hidden}
  .bec>div{position:absolute;left:120px;right:120px}
  .bec .stars{top:400px;display:flex;justify-content:center;gap:18px;direction:rtl}
  .bec .stars svg{width:112px;height:112px;overflow:visible}
  .bec .title{top:570px;font-weight:800;font-size:98px;line-height:1.14;white-space:nowrap}
  .bec .body{top:842px;font-weight:500;font-size:52px;line-height:1.36;color:#E4EFEA;text-wrap:balance}
  .bec .btn{top:1116px}
  .bec .btn span{display:inline-block;background:var(--accent);color:var(--bg);font-weight:800;font-size:58px;line-height:1;padding:44px 52px 46px;border-radius:32px;white-space:nowrap}
  .bec .foot{top:1388px;font-weight:500;font-size:40px;color:var(--muted);display:flex;justify-content:center;gap:22px;white-space:nowrap}
  .bec .foot i{font-style:normal;opacity:.45}
  .bec .foot b{color:var(--text);font-weight:700}`;
  const clamp = (x) => Math.max(0, Math.min(1, x));
  const out = (x) => 1 - Math.pow(1 - clamp(x), 3);
  const back = (x) => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  function mount(root, opts) {
    const o = Object.assign({}, DEFAULTS, opts || {});
    if (!document.getElementById("bec-css")) { const s = document.createElement("style"); s.id = "bec-css"; s.textContent = css; document.head.append(s); }
    const el = document.createElement("div"); el.className = "bec";
    el.innerHTML = `<div class="stars">${[0, 1, 2, 3, 4].map((i) => `<svg viewBox="0 0 100 100"><defs><clipPath id="bec${i}"><rect x="0" y="0" width="100" height="100"/></clipPath></defs><path d="${STAR}" fill="var(--star-off)" opacity=".55"/><path d="${STAR}" fill="var(--star)" clip-path="url(#bec${i})"/></svg>`).join("")}</div>
      <div class="title">${o.title.join("<br>")}</div><div class="body">${o.body}</div><div class="btn"><span>${o.button}</span></div>
      <div class="foot">${o.footer.map((f, i) => i ? `<bdi dir="ltr">${f}</bdi>` : `<b>${f}</b>`).join("<i>|</i>")}</div>`;
    root.append(el);
    const q = (s) => el.querySelector(s), svgs = [...el.querySelectorAll("svg")], clips = [...el.querySelectorAll("clipPath rect")];
    const rise = (n, p) => { n.style.opacity = out(p); n.style.transform = `translateY(${(1 - out(p)) * 34}px)`; };
    return { el, seek(t) {
      svgs.forEach((s, i) => { const p = clamp((t - 0.3 - i * 0.2) / 0.26); clips[i].setAttribute("x", 100 - 100 * p); s.style.transform = `scale(${1 + 0.16 * Math.sin(Math.PI * clamp((t - 0.38 - i * 0.2) / 0.34))})`; });
      rise(q(".title"), 1); rise(q(".body"), (t - 0.35) / 0.4); rise(q(".foot"), (t - 0.95) / 0.4);
      const b = q(".btn"), p = (t - 0.65) / 0.42; b.style.opacity = clamp(p * 2.5);
      const pulse = 0.035 * Math.sin(Math.PI * clamp((t - 2.3) / 0.45)) + 0.035 * Math.sin(Math.PI * clamp((t - 3.3) / 0.45));
      b.style.transform = `scale(${0.8 + 0.2 * back(p) + pulse})`;
    } };
  }
  window.BrandEndcard = { mount, STAR };
})();
