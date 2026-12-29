/* End screen for reels, 1080x1920, 4.5 s. Same look as the end card of the explainer videos. Usage:
     const end = BrandEndcard.mount(element, { ...texts });   // texts are optional
     await end.ready;                                          // photo and fonts loaded
     end.seek(seconds);                                        // draws the state at that time */
(function () {
  const BASE = document.currentScript.src.replace(/[^/]*$/, "");
  const STAR = "M50 4 L63.5 35.6 L97.6 38.5 L71.8 61 L79.6 94.5 L50 76.8 L20.4 94.5 L28.2 61 L2.4 38.5 L36.5 35.6 Z";
  const DEFAULTS = {
    name: "בניה",
    title: ["רוצים יותר ביקורות", "*בגוגל?*"],                 // the word between * is green
    body: ["אני עוזר לעסקים לקבל אותן באופן קבוע,", "מהלקוחות שכבר יש להם."],
    button: 'כתבו לי "ביקורות" בהודעה',
    handle: "@ez.path.ai",
    site: "ezpath-ai.com",
  };
  const css = `
  .bec{position:absolute;inset:0;background:var(--paper);color:var(--ink);font-family:Assistant;overflow:hidden;-webkit-font-smoothing:antialiased}
  .bec .dots{position:absolute;left:-120px;top:-120px;width:1320px;height:2160px;background-image:radial-gradient(circle,rgba(20,26,21,.13) 2.2px,rgba(20,26,21,0) 2.8px);background-size:40px 40px}
  .bec .glow{position:absolute;width:1400px;height:1400px;left:-160px;top:460px;border-radius:50%;background:radial-gradient(circle,rgba(0,115,41,.2) 0%,rgba(0,115,41,0) 60%)}
  .bec .bec-main{position:absolute;left:120px;right:120px;top:292px;display:flex;flex-direction:column;align-items:center;text-align:center;direction:rtl}
  .bec .who{display:flex;align-items:center;gap:26px}
  .bec .portrait{position:relative;width:212px;height:212px;flex:none}
  .bec .portrait img{position:absolute;left:14px;top:14px;width:184px;height:184px;border-radius:50%;object-fit:cover}
  .bec .portrait svg{position:absolute;inset:0;width:212px;height:212px}
  .bec .name{font-family:"Frank Ruhl Libre";font-size:68px;font-weight:800;line-height:1.05;text-align:right}
  .bec .mark{margin-top:6px;font-family:"JetBrains Mono";font-size:37px;font-weight:700;direction:ltr;text-align:right}.bec .mark b{color:var(--green)}
  .bec .stars{margin-top:52px;display:flex;gap:14px}.bec .stars svg{width:68px;height:68px;overflow:visible}
  .bec .q{margin-top:26px;font-family:"Frank Ruhl Libre";font-size:102px;font-weight:800;line-height:1.1;white-space:nowrap}
  .bec .q .w{display:inline-block}.bec .q .hl{color:var(--green)}
  .bec .say{margin-top:24px;font-size:44px;font-weight:700;line-height:1.32;color:var(--soft);white-space:nowrap}
  .bec .wrap{position:relative;margin-top:58px;width:840px;height:172px}
  .bec .ring{position:absolute;inset:0;border-radius:86px;border:9px solid var(--button);opacity:0}
  .bec .btn{position:absolute;inset:0;border-radius:86px;background:var(--button);color:#fdfefd;display:flex;align-items:center;justify-content:center;gap:24px;box-shadow:0 24px 50px rgba(0,90,35,.3);font-size:58px;font-weight:800;white-space:nowrap}
  .bec .btn svg{width:60px;height:60px;flex:none}
  .bec .pill{margin-top:32px;height:104px;padding:0 44px;border-radius:52px;border:4px solid var(--green);background:#fdfefd;color:var(--green-deep);display:flex;align-items:center;gap:18px;direction:ltr;font-family:"JetBrains Mono";font-size:42px;font-weight:700}
  .bec .pill svg{width:46px;height:46px}
  .bec .site{margin-top:30px;font-family:"JetBrains Mono";font-size:34px;font-weight:700;color:var(--soft);direction:ltr}
  .bec .finger{position:absolute;left:0;top:0;width:150px;height:150px;transform-origin:33% 8%;filter:drop-shadow(0 10px 14px rgba(5,25,10,.35))}`;
  const line = 'fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"';
  const SEND = `<svg viewBox="0 0 24 24" ${line}><path d="M9.46 13.09a2 2 0 0 0-1.11-1.11L2.32 9.56a.5.5 0 0 1 .03-.94l19-6.5a.5.5 0 0 1 .63.63l-6.5 19a.5.5 0 0 1-.94.03z"/><path d="M9.15 13.15 21.85 2.15" transform="translate(0 -.3)"/></svg>`;
  const INSTA = `<svg viewBox="0 0 24 24" ${line}><rect x="2" y="2" width="20" height="20" rx="5.5"/><circle cx="12" cy="12" r="4.3"/><path d="M17.5 6.5h.01"/></svg>`;
  const FINGER = '<svg width="150" height="150" viewBox="0 0 24 24"><path d="M6 14 V4 a2 2 0 0 1 4 0 V9 a2 2 0 0 1 4 0 v1 a2 2 0 0 1 4 0 v1 a2 2 0 0 1 4 0 v3 a8 8 0 0 1 -8 8 h-2 c-2.8 0 -4.5 -0.86 -5.99 -2.34 l-3.6 -3.6 a2 2 0 0 1 2.83 -2.82 L6 14 Z" fill="#fdfefd" stroke="#141a15" stroke-width="1.15" stroke-linejoin="round"/><path d="M10 9.4 V12.2 M14 10.4 V12.6 M18 11.4 V13" stroke="#141a15" stroke-width="0.9" stroke-linecap="round" opacity="0.55"/></svg>';
  const cl = (x) => Math.max(0, Math.min(1, x)), out = (x) => 1 - Math.pow(1 - cl(x), 4), io = (x) => { x = cl(x); return x * x * (3 - 2 * x); };
  const back = (x) => { x = cl(x); const c = 2; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const RL = 2 * Math.PI * 101;
  function mount(root, opts) {
    const o = Object.assign({}, DEFAULTS, opts || {});
    if (!document.getElementById("bec-css")) { const s = document.createElement("style"); s.id = "bec-css"; s.textContent = css; document.head.append(s); }
    const el = document.createElement("div"); el.className = "bec";
    const words = (l) => l.split(" ").map((w) => `<span class="w${w[0] == "*" ? " hl" : ""}">${w.replace(/\*/g, "")}</span>`).join(" ");
    el.innerHTML = `<div class="dots"></div><div class="glow"></div><div class="bec-main">
      <div class="who"><div class="portrait"><img src="${BASE}bnaya.jpg" alt=""><svg viewBox="0 0 212 212"><circle cx="106" cy="106" r="101" fill="none" stroke="#007329" stroke-width="6" stroke-linecap="round" stroke-dasharray="${RL}" transform="rotate(-90 106 106)"/></svg></div>
        <div><div class="name">${o.name}</div><div class="mark">EZ<b>.</b>Path<b>.</b>AI</div></div></div>
      <div class="stars">${[0, 1, 2, 3, 4].map((i) => `<svg viewBox="0 0 100 100"><defs><clipPath id="bec${i}"><rect width="100" height="100"/></clipPath></defs><path d="${STAR}" fill="var(--star-paper)"/><path d="${STAR}" fill="var(--star-gold)" clip-path="url(#bec${i})"/></svg>`).join("")}</div>
      <div class="q">${o.title.map(words).join("<br>")}</div><div class="say">${o.body.join("<br>")}</div>
      <div class="wrap"><div class="ring"></div><div class="ring"></div><div class="btn">${SEND}<span>${o.button}</span></div></div>
      <div class="pill">${INSTA}<span>${o.handle}</span></div><div class="site">${o.site}</div></div><div class="finger">${FINGER}</div>`;
    root.append(el);
    const q = (s) => el.querySelector(s), all = (s) => [...el.querySelectorAll(s)], svgs = all(".stars svg"), clips = all("clipPath rect"), rings = all(".ring"), ws = all(".w");
    const rise = (n, p, d) => { n.style.opacity = out(p); n.style.transform = `translateY(${(1 - out(p)) * d}px)`; };
    const fonts = [['800 98px "Frank Ruhl Libre"', "אב"], ['700 48px Assistant', "אב"], ['800 48px Assistant', 'אב"'], ['700 40px "JetBrains Mono"', "EZ.@"]];
    const ready = Promise.all([q("img").decode(), ...fonts.map((f) => document.fonts.load(...f))]).then(() => document.fonts.ready);
    const PULSE = [1.75, 3.0, 3.85], TAP = 3.0;
    return { el, ready, seek(t) {
      q(".dots").style.transform = `translate(${t * 2}px,${t * 4.3}px)`; q(".glow").style.transform = `scale(${0.92 + 0.14 * io(t / 3.5)})`;
      rise(q(".who"), (t + 0.12) / 0.45, -36); q("circle").setAttribute("stroke-dashoffset", RL * (1 - io((t - 0.05) / 0.7)));
      ws.forEach((w, i) => rise(w, (t - 0.12 - i * 0.055) / 0.42, 60));
      svgs.forEach((s, i) => { s.style.opacity = out((t - 0.1) / 0.3); const p = io((t - 0.5 - i * 0.13) / 0.2); clips[i].setAttribute("x", 100 - 100 * p); s.style.transform = `scale(${1 + 0.2 * Math.sin(Math.PI * cl((t - 0.56 - i * 0.13) / 0.32))})`; });
      rise(q(".say"), (t - 0.45) / 0.4, 24); rise(q(".pill"), (t - 0.95) / 0.42, 28); q(".site").style.opacity = cl((t - 1.15) / 0.35);
      const b = q(".btn"), p = (t - 0.7) / 0.5; let k = 0.7 + 0.3 * back(p); rings.forEach((r) => (r.style.opacity = 0));
      PULSE.forEach((a, i) => { const d = t - a; if (d < 0) return; k += 0.045 * (d < 0.16 ? out(d / 0.16) : 1 - io((d - 0.16) / 0.45));
        const e = out(d / 1.0), r = rings[i % 2]; if (d < 1) { r.style.opacity = 1 - e; r.style.transform = `scale(${1 + 0.13 * e},${1 + 0.55 * e})`; } });
      b.style.opacity = cl(p * 3); b.style.transform = `scale(${k})`; b.style.backgroundColor = t > TAP && t < TAP + 0.3 ? "#168a42" : "";
      const f = q(".finger"), a = out((t - 2.25) / 0.65), z = io((t - 3.45) / 0.45), w = q(".wrap"), c = q(".bec-main"), x = c.offsetLeft + w.offsetLeft + 210, y = c.offsetTop + w.offsetTop + 112;
      f.style.opacity = cl((t - 2.25) / 0.3) * (1 - z); f.style.transform = `translate(${x + 240 * (1 - a) + 220 * z}px,${y + 240 * (1 - a) + 190 * z}px) scale(${1 - 0.12 * Math.sin(Math.PI * cl((t - TAP + 0.08) / 0.3))})`;
    } };
  }
  window.BrandEndcard = { mount, STAR };
})();
