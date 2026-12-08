# Builds the V3 film: compositions/*.html and index.html.
# Run from the project root: python3 tools/v3.py
import json, subprocess

P = 0.5193                    # one beat, seconds
MEDIA_START = round(79.86 - 26 * P, 3)   # song break under the problem, energy back at beat 36
DUR = 72.0

def b(n):
    return round(n * P, 3)

SCENES = [("open", 0, 8), ("problem", 8, 36), ("meet", 36, 44), ("integ", 44, 60), ("docs", 60, 80),
          ("record", 80, 94), ("agent", 94, 116), ("scale", 116, 126), ("cta", 126, None)]

def scene_times():
    return [(c, b(s), round((DUR if e is None else b(e)) - b(s), 3)) for c, s, e in SCENES]

CSS = """
#root { position:absolute; inset:0; font-family: Inter, sans-serif; color:#18181b; overflow:hidden; }
.abs { position:absolute; }
.h { position:absolute; left:0; right:0; text-align:center; font-weight:500; letter-spacing:-0.035em; line-height:1.05; }
.accent { color:#0f766e; }
.card { position:absolute; background:#fff; border:1.5px solid #e7e6e1; border-radius:26px; box-shadow:0 24px 70px rgba(24,24,27,.09); }
.shim { color:transparent; background:linear-gradient(90deg,#0f766e 0%,#5eead4 25%,#0f766e 50%,#5eead4 75%,#0f766e 100%); background-size:200% 100%; -webkit-background-clip:text; background-clip:text; }
.ico { display:inline-grid; place-items:center; flex:none; }
.mono { display:grid; place-items:center; flex:none; border-radius:16px; color:#fff; font-weight:800; }
.cursor { position:absolute; width:58px; height:78px; z-index:60; }
.tagc { position:absolute; left:46px; top:62px; background:#0f766e; color:#fff; font-size:28px; font-weight:650; border-radius:999px; padding:6px 16px; white-space:nowrap; box-shadow:0 8px 20px rgba(15,118,110,.35); }
"""

SHIELD = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></svg>'
def mark(size, idv="", extra=""):
    i = f' id="{idv}"' if idv else ""
    return f'<div{i} class="ico" style="width:{size}px;height:{size}px;border-radius:{int(size*.27)}px;background:linear-gradient(135deg,#0f766e,#14b8a6);{extra}">{SHIELD.format(s=int(size*.58))}</div>'
def check(c, s):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px;flex:none"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
def cross(c, s):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" style="width:{s}px;height:{s}px;flex:none"><path d="M7 7l10 10M17 7L7 17"/></svg>'
def doc_icon(c, s):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2.2" stroke-linejoin="round" style="width:{s}px;height:{s}px;flex:none"><path d="M6 2h8l5 5v15H6z"/><path d="M14 2v5h5M9 13h7M9 17h7"/></svg>'
CURSOR = '<svg viewBox="0 0 24 32" style="width:100%;height:100%;filter:drop-shadow(0 5px 8px rgba(0,0,0,.25))"><path d="M2 2 L2 26 L8.5 20 L13 30 L17 28.2 L12.6 18.6 L21 18.6 Z" fill="{f}" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg>'
def cursor(idv, label=None, fill="#111", left=0, top=0):
    tag = f'<span class="tagc" data-layout-allow-overlap>{label}</span>' if label else ""
    return f'<div id="{idv}" class="cursor" style="left:{left}px;top:{top}px">{CURSOR.format(f=fill)}{tag}</div>'

HELPERS = """
      const B = (n) => n * __P__;
      const typeIn = (sel, text, at, dur) => {
        const el = document.querySelector(sel); const p = { n: 0 };
        tl.fromTo(p, { n: 0 }, { n: text.length, duration: dur, ease: "none", onUpdate: () => { el.textContent = text.slice(0, Math.round(p.n)); } }, at);
      };
      const count = (sel, from, to, at, dur, fmt) => {
        const el = document.querySelector(sel); const p = { v: from };
        tl.fromTo(p, { v: from }, { v: to, duration: dur, ease: "none", onUpdate: () => { el.textContent = fmt(p.v); } }, at);
      };
      const shimmer = (sel, at, dur) => tl.fromTo(sel, { backgroundPosition: "100% 0" }, { backgroundPosition: "-100% 0", duration: dur, ease: "none" }, at);
      const rise = (sel, at, d) => tl.fromTo(sel, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: d || 0.5, ease: "expo.out" }, at);
      const pop = (sel, at) => tl.fromTo(sel, { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, at);
      const out = (sel, at, d) => tl.fromTo(sel, { opacity: 1 }, { opacity: 0, duration: d || 0.2, immediateRender: false }, at);
      const swap = (a, c, at) => { out(a, at, 0.15); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: 0.2 }, at); };
      const click = (sel, at) => tl.fromTo(sel, { scale: 1 }, { keyframes: [{ scale: 0.82, duration: 0.08 }, { scale: 1, duration: 0.18 }] }, at);
      const press = (sel, at) => tl.fromTo(sel, { scale: 1 }, { keyframes: [{ scale: 0.94, duration: 0.08 }, { scale: 1, duration: 0.25, ease: "back.out(3)" }] }, at);
      const blurOut = (sel, at) => tl.fromTo(sel, { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(18px)", duration: 0.4, ease: "power3.in", immediateRender: false }, at);
      const title = (sel, at) => tl.fromTo(sel, { opacity: 0, y: 30, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, at);
""".replace("__P__", str(P))

def scene(cid, css, body, js):
    return f"""<template>
  <style>
{CSS}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
{body}
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{HELPERS}
{js}
      window.__timelines["{cid}"] = tl;
    }})();
  </script>
</template>
"""
def write(cid, css, body, js):
    open(f"compositions/{cid}.html", "w").write(scene(cid, css, body, js))
J = json.dumps

# ================================================================ ground
VIVID = [(b(7), "out"), (b(35.5), "in"), (b(43.2), "out"), (b(125.5), "in")]
vjs = []
for t, kind in VIVID:
    if kind == "out":
        vjs.append(f'tl.fromTo("#g-vivid", {{ opacity: 1, scale: 1 }}, {{ opacity: 0, scale: 1.15, duration: 0.9, ease: "power2.inOut", immediateRender: false }}, {t});')
    else:
        vjs.append(f'tl.fromTo("#g-vivid", {{ opacity: 0, scale: 1.15 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "power2.out", immediateRender: false }}, {t});')
GROUND = """<template>
  <style>
    #root { position:absolute; inset:0; overflow:hidden; background:#f5f4f0; }
    .blob { position:absolute; border-radius:50%; filter:blur(110px); }
    #g-soft-a { width:900px; height:700px; left:-300px; top:-360px; background:rgba(45,212,191,.20); }
    #g-soft-b { width:800px; height:700px; right:-300px; bottom:-380px; background:rgba(153,246,228,.22); }
    #g-vivid { position:absolute; inset:0; }
    #g-v1 { width:1500px; height:760px; left:-480px; top:-380px; background:#14b8a6; opacity:.55; }
    #g-v2 { width:1100px; height:620px; left:380px; top:-460px; background:#5eead4; opacity:.45; }
    #g-v3 { width:1400px; height:720px; right:-480px; bottom:-420px; background:#99f6e4; opacity:.6; }
    #g-v4 { width:900px; height:520px; left:-200px; bottom:-440px; background:#ccfbf1; opacity:.7; }
  </style>
  <div id="root" data-composition-id="ground" data-width="1920" data-height="1080">
    <div id="g-soft-a" class="blob" data-layout-ignore></div>
    <div id="g-soft-b" class="blob" data-layout-ignore></div>
    <div id="g-vivid" data-layout-ignore>
      <div id="g-v1" class="blob" data-layout-ignore></div>
      <div id="g-v2" class="blob" data-layout-ignore></div>
      <div id="g-v3" class="blob" data-layout-ignore></div>
      <div id="g-v4" class="blob" data-layout-ignore></div>
    </div>
  </div>
  <script>
    (function () {
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      tl.fromTo("#g-v1", { x: 0, y: 0, rotation: -14 }, { x: 160, y: 60, rotation: -6, duration: 72, ease: "none" }, 0);
      tl.fromTo("#g-v2", { x: 0, y: 0 }, { x: -220, y: 40, duration: 72, ease: "none" }, 0);
      tl.fromTo("#g-v3", { x: 0, y: 0, rotation: -14 }, { x: -180, y: -50, rotation: -22, duration: 72, ease: "none" }, 0);
      tl.fromTo("#g-v4", { x: 0 }, { x: 260, duration: 72, ease: "none" }, 0);
      __V__
      window.__timelines["ground"] = tl;
    })();
  </script>
</template>
""".replace("__V__", "\n      ".join(vjs))
open("compositions/ground.html", "w").write(GROUND)

# ================================================================ open (0-8)
css = """
#op-lock { position:absolute; left:0; right:0; top:400px; display:flex; justify-content:center; align-items:center; gap:40px; }
#op-name { font-size:170px; font-weight:600; letter-spacing:-0.05em; line-height:1; }
#op-sub { top:610px; font-size:32px; font-weight:600; letter-spacing:.24em; opacity:.75; }
"""
body = f'''    <div id="op-lock"><div id="op-mw">{mark(170, "", "box-shadow:0 20px 60px rgba(15,118,110,.35)")}</div><div id="op-name">Preclear <span class="accent">AI</span></div></div>
    <div id="op-sub" class="h">PRIOR AUTH ADMIN WORK, AUTOMATED</div>'''
js = """
      tl.fromTo("#op-mw", { scale: 0.8, rotation: -8 }, { scale: 1, rotation: 0, duration: 0.8, ease: "expo.out" }, 0);
      tl.fromTo("#op-name", { opacity: 0, x: -50, filter: "blur(16px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.8, ease: "expo.out" }, B(1));
      tl.fromTo("#op-sub", { opacity: 0, y: 20 }, { opacity: 0.75, y: 0, duration: 0.5, ease: "expo.out" }, B(3));
      blurOut(["#op-lock", "#op-sub"], B(7.2));
"""
write("open", css, body, js)

# ================================================================ problem (8-36)
css = """
#pb-bg { position:absolute; inset:0; background:#e9e8e3; }
#pb-stage { position:absolute; inset:0; }
#pb-order { left:640px; top:300px; width:640px; padding:44px 50px; }
#pb-order .lab { font-size:28px; font-weight:700; color:#8a8a92; letter-spacing:.08em; }
#pb-order h2 { font-size:66px; font-weight:700; letter-spacing:-0.04em; margin:12px 0 6px; }
#pb-order .who { font-size:30px; color:#52525b; }
#pb-sig { display:flex; justify-content:space-between; align-items:flex-end; margin-top:30px; padding-top:22px; border-top:2px dashed #e7e6e1; }
#pb-signed { background:#dcfce7; color:#15803d; font-size:30px; font-weight:700; border-radius:999px; padding:10px 24px; }
.pc { padding:24px 28px; }
.pc .t { font-size:30px; font-weight:700; }
.pc .s { font-size:28px; color:#71717a; margin-top:4px; }
#pb-phone { left:760px; top:90px; width:600px; display:flex; gap:22px; align-items:center; }
#pb-phone .ring { width:76px; height:76px; border-radius:50%; background:#fee2e2; display:grid; place-items:center; flex:none; }
#pb-hold { font-variant-numeric:tabular-nums; color:#dc2626; }
#pb-wave { display:flex; gap:6px; align-items:center; height:40px; margin-left:auto; }
#pb-wave i { display:block; width:7px; border-radius:4px; background:#d4d4d8; }
#pb-fax { left:1330px; top:130px; width:480px; height:330px; }
.paper { position:absolute; width:250px; height:310px; background:#fff; border:1.5px solid #e4e4e7; border-radius:6px; box-shadow:0 6px 16px rgba(0,0,0,.06); }
.paper i { display:block; height:10px; border-radius:5px; background:#ececec; margin:18px 22px 0; }
#pb-portals { left:1250px; top:470px; width:640px; height:380px; }
.win { position:absolute; width:500px; background:#fff; border:1.5px solid #e4e4e7; border-radius:16px; box-shadow:0 14px 40px rgba(0,0,0,.08); overflow:hidden; }
.win .bar { height:44px; background:#f4f4f5; display:flex; gap:8px; align-items:center; padding:0 16px; }
.win .bar i { width:12px; height:12px; border-radius:50%; background:#d4d4d8; display:block; }
.win .bd { padding:20px 24px; font-size:28px; font-weight:650; }
.win .err { color:#dc2626; font-size:28px; font-weight:600; margin-top:6px; }
#pb-note { left:140px; top:640px; width:330px; height:250px; background:#fde68a; border-radius:6px; box-shadow:0 14px 30px rgba(0,0,0,.12); padding:28px; font-size:36px; font-weight:700; color:#713f12; line-height:1.2; }
#pb-mail { left:520px; top:780px; width:600px; display:flex; gap:20px; align-items:center; }
#pb-mail .env { width:70px; height:70px; border-radius:16px; background:#e0e7ff; display:grid; place-items:center; flex:none; }
#pb-cal { left:110px; top:180px; width:300px; text-align:center; padding:0 0 22px; overflow:hidden; }
#pb-cal .m { background:#dc2626; color:#fff; font-size:28px; font-weight:800; padding:10px 0; letter-spacing:.1em; }
#pb-day { font-size:100px; font-weight:800; letter-spacing:-0.04em; margin-top:10px; font-variant-numeric:tabular-nums; }
#pb-cal .s { font-size:28px; color:#71717a; }
#pb-stamp { left:590px; top:380px; padding:14px 46px; border:10px solid #dc2626; color:#dc2626; border-radius:22px; font-size:150px; font-weight:900; letter-spacing:.04em; background:rgba(255,255,255,.6); z-index:20; }
#pb-t { top:360px; font-size:132px; font-weight:600; z-index:30; }
#pb-t .red { color:#dc2626; }
#pb-t2 { top:660px; font-size:44px; font-weight:450; color:#3f3f46; z-index:30; }
#pb-flash { position:absolute; inset:0; background:#fff; opacity:0; z-index:40; }
"""
waves = "".join(f'<i style="height:{h}px"></i>' for h in [14, 30, 22, 38, 18, 28, 12])
papers = "".join(f'<div class="paper pp{i}" id="pb-p{i}" style="left:{40 + i*70}px;top:{10 + i*6}px;transform:rotate({-6 + i*5}deg)"><i></i><i style="width:60%"></i><i></i><i style="width:75%"></i><i></i><i style="width:50%"></i></div>' for i in range(3))
wins = [("Northwind Health · Sign in", "Wrong password (2 of 3 tries)"), ("Harbor Health portal", "Session timed out"), ("Summit Mutual · Provider", "Form version 4 required")]
win_html = "".join(f'<div class="win" id="pb-w{i}" style="left:{(2-i)*40}px;top:{i*165}px"><div class="bar"><i></i><i></i><i></i></div><div class="bd">{t}<div class="err">{e}</div></div></div>' for i, (t, e) in enumerate(wins))
PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="2.2" style="width:38px;height:38px"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>'
MAIL = '<svg viewBox="0 0 24 24" fill="none" stroke="#4338ca" stroke-width="2.2" style="width:36px;height:36px"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'
body = f'''    <div id="pb-bg"></div>
    <div id="pb-stage">
      <div id="pb-cal" class="card"><div class="m">WAITING</div><div id="pb-day">Day 1</div><div class="s">since the order</div></div>
      <div id="pb-phone" class="card pc"><span class="ring">{PHONE}</span><div><div class="t">Calling the insurer</div><div class="s">On hold <b id="pb-hold">46:58</b></div></div><div id="pb-wave">{waves}</div></div>
      <div id="pb-fax" class="abs">{papers}<div class="card pc" style="left:150px;top:220px;width:330px"><div class="t">Faxing 11 pages</div><div class="s" id="pb-faxp">Page 1 of 11</div></div></div>
      <div id="pb-portals" class="abs">{win_html}</div>
      <div id="pb-note" class="abs">Find the physical therapy notes!</div>
      <div id="pb-mail" class="card pc"><span class="env">{MAIL}</span><div><div class="t">Insurer: more information needed</div><div class="s">Request returned. Send again.</div></div></div>
      <div id="pb-order" class="card"><div class="lab">NEW ORDER</div><h2>MRI, lower back</h2><div class="who">Maria Alvarez, 47 · Northwind Health</div>
        <div id="pb-sig"><svg viewBox="0 0 340 90" style="width:300px;height:80px"><path id="pb-sigp" d="M8 62 C 30 10, 52 10, 50 58 S 80 80, 96 40 S 128 18, 132 56 C 140 70, 160 30, 178 44 S 214 70, 236 36 C 248 22, 262 70, 290 48 L 330 40" fill="none" stroke="#18181b" stroke-width="5" stroke-linecap="round"/></svg><span id="pb-signed">Signed</span></div></div>
      <div id="pb-stamp" class="abs" data-layout-allow-overlap>DENIED</div>
    </div>
    <div id="pb-t" class="h"><span id="pb-ta">Prior auth is </span><span id="pb-tb" class="red">admin work.</span></div>
    <div id="pb-t2" class="h">Phone calls, faxes, portals and paperwork. For every order.</div>
    <div id="pb-flash"></div>'''
js = """
      tl.fromTo("#pb-bg", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 0);
      rise("#pb-order", 0.1);
      tl.fromTo("#pb-sigp", { strokeDasharray: 700, strokeDashoffset: 700 }, { strokeDashoffset: 0, duration: 0.5, ease: "power2.out" }, 0.3);
      pop("#pb-signed", B(2));
      tl.fromTo("#pb-order", { x: 0, scale: 1 }, { x: -110, y: 20, scale: 1, duration: 0.6, ease: "power2.inOut", immediateRender: false }, B(3));
      pop("#pb-phone", B(4));
      count("#pb-hold", 46 * 60 + 58, 47 * 60 + 12, B(4), B(14), (v) => { v = Math.floor(v); return Math.floor(v / 60) + ":" + String(v % 60).padStart(2, "0"); });
      document.querySelectorAll("#pb-wave i").forEach((w, i) => tl.fromTo(w, { scaleY: 1 }, { keyframes: Array.from({ length: 14 }, (_, k) => ({ scaleY: [0.4, 1.3, 0.7, 1.1][(k + i) % 4], duration: B(0.5) })) }, B(4)));
      rise("#pb-fax", B(5));
      [0, 1, 2].forEach((i) => tl.fromTo("#pb-p" + i, { y: -120, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, B(5) + i * B(1)));
      count("#pb-faxp", 1, 7, B(5), B(9), (v) => "Page " + Math.floor(v) + " of 11");
      [0, 1, 2].forEach((i) => pop("#pb-w" + i, B(7) + i * B(0.5)));
      tl.fromTo("#pb-note", { opacity: 0, rotation: -14, scale: 1.3 }, { opacity: 1, rotation: -5, scale: 1, duration: 0.45, ease: "back.out(2)" }, B(9));
      pop("#pb-mail", B(10));
      pop("#pb-cal", B(11));
      count("#pb-day", 1, 14, B(11), B(4), (v) => "Day " + Math.floor(v));
      tl.fromTo("#pb-stamp", { opacity: 0, scale: 1.9, rotation: -16 }, { opacity: 1, scale: 1, rotation: -9, duration: 0.28, ease: "power4.in" }, B(15) - 0.28);
      tl.fromTo("#pb-stage", { x: 0 }, { keyframes: [{ x: -14, duration: 0.04 }, { x: 10, duration: 0.05 }, { x: -5, duration: 0.05 }, { x: 0, duration: 0.06 }] }, B(15));
      out("#pb-stamp", B(16.6), 0.3);
      tl.fromTo("#pb-stage", { filter: "blur(0px)", opacity: 1, scale: 1 }, { filter: "blur(28px)", opacity: 0.06, scale: 0.94, duration: 0.7, ease: "power2.out", immediateRender: false }, B(17));
      typeIn("#pb-ta", "Prior auth is ", B(17), 0.6);
      typeIn("#pb-tb", "admin work.", B(17) + 0.65, 0.5);
      rise("#pb-t2", B(20));
      tl.fromTo(["#pb-t", "#pb-t2"], { scale: 1 }, { scale: 1.05, duration: B(10), ease: "none", immediateRender: false }, B(18));
      tl.fromTo("#pb-flash", { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power2.in" }, B(28) - 0.25);
"""
write("problem", css, body, js)

# ================================================================ meet (36-44)
css = """
#mt-flash { position:absolute; inset:0; background:#fff; }
#mt-mw { position:absolute; left:50%; top:220px; margin-left:-100px; }
#mt-ring { position:absolute; left:50%; top:220px; width:200px; height:200px; margin-left:-100px; border-radius:54px; border:4px solid #14b8a6; }
#mt-t { top:490px; font-size:150px; font-weight:600; }
#mt-s { top:690px; font-size:52px; font-weight:450; color:#3f3f46; }
"""
body = f'''    <div id="mt-ring"></div>
    <div id="mt-mw">{mark(200, "", "box-shadow:0 24px 70px rgba(15,118,110,.4)")}</div>
    <div id="mt-t" class="h">Meet Preclear <span class="accent">AI</span>.</div>
    <div id="mt-s" class="h">Your prior auth admin work, <span class="accent">automated.</span></div>
    <div id="mt-flash"></div>'''
js = """
      tl.fromTo("#mt-flash", { opacity: 1 }, { opacity: 0, duration: 0.6, ease: "power2.out" }, 0);
      tl.fromTo("#mt-mw", { scale: 0.4, opacity: 0, rotation: -15 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.8, ease: "expo.out" }, 0.05);
      tl.fromTo("#mt-ring", { scale: 1, opacity: 0.9 }, { scale: 2, opacity: 0, duration: 1.1, ease: "power2.out" }, 0.3);
      title("#mt-t", B(1));
      title("#mt-s", B(3));
      blurOut(["#mt-mw", "#mt-t", "#mt-s"], B(7.2));
"""
write("meet", css, body, js)

# ================================================================ integrations (44-60)
NODES = [  # id, mono, color, title, sub, cx, cy
    ("epic", "E", "#c8102e", "Epic", "Orders and charts, read live", 480, 420),
    ("stedi", "S", "#18181b", "Stedi", "Insurance checks in seconds", 1440, 420),
    ("web", "N", "#1e3a8a", "Insurer websites", "Filled in by the agent", 420, 660),
    ("pas", "278", "#0f766e", "e-Prior auth", "X12 278 and FHIR PAS", 1500, 660),
    ("docs", "", "#64748b", "Faxes and PDFs", "Read, quoted and filed", 480, 900),
    ("cal", "", "#dc2626", "Clinic calendar", "Visit booked when approved", 1440, 900),
]
CX, CY = 960, 660
CAL = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" style="width:34px;height:34px"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/></svg>'
def node(n):
    k, m, c, t, s, x, y = n
    inner = doc_icon("#fff", 34) if k == "docs" else CAL if k == "cal" else m
    fs = 28 if len(m) > 1 else 34
    return f'''    <div id="ig-{k}" class="card ig" style="left:{x-290}px;top:{y-58}px"><span class="mono" style="width:76px;height:76px;background:{c};font-size:{fs}px">{inner}</span><div><div class="t">{t}</div><div class="s">{s}</div></div></div>'''
lines = "".join(f'<line id="ig-l-{n[0]}" x1="{CX}" y1="{CY}" x2="{n[5]}" y2="{n[6]}" stroke="#14b8a6" stroke-width="3" stroke-dasharray="1200" stroke-dashoffset="1200" />' for n in NODES)
dots = "".join(f'<circle id="ig-d-{n[0]}" cx="{CX}" cy="{CY}" r="9" fill="#0f766e" opacity="0" />' for n in NODES)
css = """
#ig-t { top:80px; font-size:84px; }
.ig { width:580px; height:116px; display:flex; align-items:center; gap:22px; padding:0 22px; z-index:5; }
.ig .t { font-size:32px; font-weight:700; letter-spacing:-0.02em; }
.ig .s { font-size:28px; color:#71717a; margin-top:2px; white-space:nowrap; }
#ig-svg { position:absolute; left:0; top:0; width:1920px; height:1080px; }
#ig-hub { position:absolute; left:860px; top:560px; z-index:6; }
#ig-hring { position:absolute; left:860px; top:560px; width:200px; height:200px; border-radius:54px; border:4px solid #14b8a6; opacity:0; }
"""
body = f'''    <div id="ig-t" class="h">Works with the systems <span class="accent">you already use.</span></div>
    <svg id="ig-svg" viewBox="0 0 1920 1080" data-layout-ignore>{lines}{dots}</svg>
    <div id="ig-hring"></div>
    <div id="ig-hub">{mark(200, "", "box-shadow:0 24px 70px rgba(15,118,110,.4)")}</div>
{chr(10).join(node(n) for n in NODES)}'''
js = f"""
      title("#ig-t", 0.1);
      tl.fromTo("#ig-hub", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.7, ease: "expo.out" }}, 0.1);
      const NODES = {J([[n[0], n[5], n[6]] for n in NODES])};
      NODES.forEach(([k, x, y], i) => {{
        const hit = B(1.5 + i);
        tl.fromTo("#ig-l-" + k, {{ strokeDashoffset: 1200 }}, {{ strokeDashoffset: 0, duration: 0.3, ease: "power2.out" }}, hit + 0.05);
        pop("#ig-" + k, hit);
        [8, 10, 12].forEach((bt, r) => {{
          const out = r % 2 === 0;
          tl.fromTo("#ig-d-" + k, {{ attr: {{ cx: out ? {CX} : x, cy: out ? {CY} : y }}, opacity: 1 }}, {{ attr: {{ cx: out ? x : {CX}, cy: out ? y : {CY} }}, opacity: 1, duration: B(1.2), ease: "power1.inOut", immediateRender: false }}, B(bt));
          tl.fromTo("#ig-d-" + k, {{ opacity: 1 }}, {{ opacity: 0, duration: 0.05, immediateRender: false }}, B(bt) + B(1.2));
        }});
      }});
      [B(8), B(10), B(12)].forEach((t) => tl.fromTo("#ig-hring", {{ scale: 1, opacity: 0.8 }}, {{ scale: 1.7, opacity: 0, duration: 0.8, ease: "power2.out", immediateRender: false }}, t));
      blurOut(["#ig-t", "#ig-svg", ".ig", "#ig-hub"], B(15));
"""
write("integ", css, body, js)

# ================================================================ docs (60-80)
DOC_LINES = [
    ("hl0", "Pain goes down the left leg."),
    ("hl1", "Low back pain since early September."),
    ("hl2", "Straight leg raise positive on the left."),
]
QUOTES = ["“Pain goes down the left leg”", "“Since early September”", "“Straight leg raise positive”"]
RULES = ["Leg pain", "Pain over 6 weeks", "Exam findings", "6 weeks of physical therapy"]
css = """
#dc-t { top:70px; font-size:80px; }
#dc-stack { position:absolute; left:150px; top:220px; width:640px; height:800px; }
.pg { position:absolute; width:600px; height:760px; background:#fff; border:1.5px solid #e4e4e7; border-radius:14px; box-shadow:0 18px 50px rgba(0,0,0,.09); padding:44px 46px; overflow:hidden; }
.pg .k { font-size:28px; font-weight:700; color:#0f766e; letter-spacing:.06em; }
.pg h4 { font-size:40px; font-weight:700; letter-spacing:-0.03em; margin:8px 0 20px; }
.pg i { display:block; height:12px; border-radius:6px; background:#efefee; margin:16px 0; }
.pg .ln { font-size:28px; color:#3f3f46; padding:8px 12px; margin:10px -12px 62px; border-radius:10px; position:relative; }
.pg .hlb { position:absolute; inset:0; border-radius:10px; background:#fef08a; opacity:0; }
.pg .ln .tx { position:relative; }
#dc-scan { position:absolute; left:0; right:0; height:90px; top:0; background:linear-gradient(180deg, rgba(20,184,166,0) 0%, rgba(20,184,166,.28) 85%, rgba(20,184,166,.9) 100%); }
#dc-badge { position:absolute; left:170px; top:960px; display:flex; gap:14px; align-items:center; background:#18181b; color:#fff; border-radius:999px; padding:14px 26px; font-size:28px; font-weight:600; z-index:10; white-space:nowrap; }
#dc-rules { left:900px; top:250px; width:880px; padding:36px 40px; }
#dc-rules h3 { font-size:40px; font-weight:700; letter-spacing:-0.03em; display:flex; align-items:center; justify-content:space-between; }
#dc-count { font-size:28px; background:#fef3c7; color:#b45309; border-radius:999px; padding:8px 20px; }
.rr { display:flex; align-items:center; gap:20px; height:118px; border-top:1.5px solid #f1f0ec; position:relative; }
.rr .ic { width:50px; height:50px; border-radius:50%; border:3px solid #d4d4d8; position:relative; flex:none; }
.rr .ic > span { position:absolute; inset:-3px; border-radius:50%; display:grid; place-items:center; opacity:0; }
.rr .rt { font-size:32px; font-weight:650; }
.rr .rq { font-size:28px; color:#0f766e; font-weight:600; margin-top:4px; opacity:0; }
.miss .rq { color:#b91c1c; }
.qchip { position:absolute; left:0; top:0; background:#fff; border:2px solid #14b8a6; color:#0f766e; border-radius:12px; padding:8px 16px; font-size:28px; font-weight:650; white-space:nowrap; z-index:20; box-shadow:0 10px 24px rgba(15,118,110,.2); opacity:0; }
"""
pages = f'''      <div class="pg" style="left:44px;top:30px;transform:rotate(3deg)" data-layout-ignore><div class="k">PT NOTE</div><h4>Cedar Grove PT · Sep 25</h4><i></i><i style="width:70%"></i><i></i></div>
      <div class="pg" style="left:22px;top:14px;transform:rotate(1.5deg)" data-layout-ignore><div class="k">MRI ORDER</div><h4>Imaging order · Oct 2</h4><i></i><i style="width:70%"></i><i></i></div>
      <div class="pg" id="dc-front" style="left:0;top:0">
        <div class="k">DOCTOR'S NOTE</div><h4>Visit note · Oct 2</h4>
        <i data-layout-ignore></i><i style="width:80%" data-layout-ignore></i>
{chr(10).join(f'        <div class="ln" id="dc-{k}"><span class="hlb" id="dc-{k}-b"></span><span class="tx">{t}</span></div><i style="width:{90 - 12*n}%" data-layout-ignore></i>' for n, (k, t) in enumerate(DOC_LINES))}
        <i data-layout-ignore></i><i style="width:60%" data-layout-ignore></i>
        <div id="dc-scan" data-layout-ignore></div>
      </div>'''
rrows = "\n".join(f'''        <div class="rr{' miss' if i == 3 else ''}" id="dc-r{i}"><span class="ic"><span id="dc-r{i}-ok" style="background:{'#dc2626' if i == 3 else '#16a34a'}">{cross('#fff', 26) if i == 3 else check('#fff', 28)}</span></span><div><div class="rt">{r}</div><div class="rq" id="dc-r{i}-q">{'Missing. Chart shows 4 of 6 weeks.' if i == 3 else 'Quoted from the visit note, Oct 2'}</div></div></div>''' for i, r in enumerate(RULES))
chips = "\n".join(f'    <div class="qchip" id="dc-q{i}" data-layout-allow-overlap>{q}</div>' for i, q in enumerate(QUOTES))
body = f'''    <div id="dc-t" class="h">Reads the chart. <span class="accent">Quotes the proof.</span></div>
    <div id="dc-stack">
{pages}
    </div>
    <div id="dc-badge" class="shimwrap">{doc_icon('#5eead4', 30)}<span id="dc-read">Reading note 1 of 14</span></div>
    <div id="dc-rules" class="card">
      <h3>Northwind MRI rules <span id="dc-count">0 of 4 met</span></h3>
{rrows}
    </div>
{chips}'''
# chip start (on page line) and end (rule row) positions in scene pixels
starts = [(198, 488), (198, 628), (198, 768)]
ends = [(1000, 376), (1000, 494), (1000, 612)]
js = f"""
      title("#dc-t", 0.1);
      tl.fromTo("#dc-stack", {{ opacity: 0, x: -120, rotation: -3 }}, {{ opacity: 1, x: 0, rotation: 0, duration: 0.7, ease: "expo.out" }}, 0.1);
      rise("#dc-rules", B(1));
      rise("#dc-badge", B(1.5));
      count("#dc-read", 1, 14, B(1.5), B(15), (v) => "Reading note " + Math.floor(v) + " of 14");
      tl.fromTo("#dc-scan", {{ y: -90 }}, {{ y: 760, duration: B(6), ease: "none" }}, B(1.5));
      tl.fromTo("#dc-scan", {{ y: -90 }}, {{ y: 760, duration: B(6), ease: "none", immediateRender: false }}, B(8));
      const ST = {J(starts)}, EN = {J(ends)};
      [0, 1, 2].forEach((i) => {{
        const at = B(3 + i * 2.5), land = at + 2.3;
        tl.fromTo("#dc-hl" + i + "-b", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, at);
        tl.fromTo("#dc-q" + i, {{ opacity: 0, x: ST[i][0], y: ST[i][1], scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.2 }}, at + 0.2);
        tl.fromTo("#dc-q" + i, {{ x: ST[i][0], y: ST[i][1] }}, {{ x: EN[i][0] + 330, y: EN[i][1] + 34, duration: 0.7, ease: "power2.inOut", immediateRender: false }}, at + 1.4);
        tl.fromTo("#dc-q" + i, {{ opacity: 1, scale: 1 }}, {{ opacity: 0, scale: 0.6, duration: 0.15, immediateRender: false }}, land);
        tl.fromTo("#dc-r" + i + "-ok", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }}, land);
        tl.fromTo("#dc-r" + i + "-q", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, land);
      }});
      const cp = {{ v: 0 }}, ce = document.querySelector("#dc-count");
      tl.fromTo(cp, {{ v: 0 }}, {{ v: 3, duration: B(7.5), ease: "steps(3)", onUpdate: () => {{ ce.textContent = Math.round(cp.v) + " of 4 met"; }} }}, B(3) + 2.3 - B(2.5));
      tl.fromTo("#dc-r3-ok", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }}, B(14));
      tl.fromTo("#dc-r3-q", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, B(14));
      tl.fromTo("#dc-r3", {{ backgroundColor: "rgba(254,242,242,0)" }}, {{ backgroundColor: "rgba(254,242,242,1)", duration: 0.3 }}, B(14));
      blurOut(["#dc-t", "#dc-stack", "#dc-badge", "#dc-rules"], B(19.2));
"""
write("docs", css, body, js)

# ================================================================ record + approve (80-94)
css = """
#rc-t { top:70px; font-size:80px; }
#rc-up { left:310px; top:230px; width:1300px; padding:36px 44px; }
#rc-drop { height:230px; border:3px dashed #a7f3d0; border-radius:20px; background:#f0fdfa; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; font-size:32px; font-weight:650; color:#0f766e; }
#rc-drop .s { font-size:28px; color:#71717a; font-weight:500; }
#rc-file { display:flex; align-items:center; gap:22px; margin-top:26px; padding:20px 24px; border:1.5px solid #e7e6e1; border-radius:18px; opacity:0; }
#rc-file .pdf { width:60px; height:72px; border-radius:10px; background:#fee2e2; display:grid; place-items:center; color:#dc2626; font-weight:800; font-size:20px; flex:none; }
#rc-file .nm { font-size:30px; font-weight:650; }
#rc-bar { height:12px; border-radius:6px; background:#eceae4; margin-top:10px; width:820px; overflow:hidden; }
#rc-fill { height:100%; width:100%; background:#14b8a6; transform-origin:0 50%; }
#rc-pct { margin-left:auto; font-size:28px; font-weight:650; color:#0f766e; font-variant-numeric:tabular-nums; }
#rc-ok { display:flex; gap:14px; align-items:center; margin-top:22px; font-size:32px; font-weight:650; color:#15803d; opacity:0; }
#rc-fly { position:absolute; left:120px; top:820px; display:flex; gap:16px; align-items:center; background:#fff; border:1.5px solid #e7e6e1; border-radius:16px; padding:14px 20px; font-size:28px; font-weight:650; box-shadow:0 18px 40px rgba(0,0,0,.12); z-index:30; }
#rc-fly .pdf { width:44px; height:52px; border-radius:8px; background:#fee2e2; display:grid; place-items:center; color:#dc2626; font-weight:800; font-size:16px; }
#rc-ap { left:510px; top:770px; width:900px; padding:26px 30px; display:flex; align-items:center; gap:22px; }
#rc-ap .av { width:66px; height:66px; border-radius:50%; background:#7c3aed; color:#fff; font-size:26px; font-weight:800; display:grid; place-items:center; flex:none; }
#rc-ap .t1 { font-size:32px; font-weight:700; }
#rc-ap .t2 { font-size:28px; color:#71717a; margin-top:2px; }
#rc-btn { margin-left:auto; position:relative; height:76px; width:240px; border-radius:18px; background:#0f766e; color:#fff; font-size:32px; font-weight:700; display:grid; place-items:center; }
#rc-btn2 { position:absolute; inset:0; border-radius:18px; background:#16a34a; display:flex; gap:10px; align-items:center; justify-content:center; opacity:0; }
"""
body = f'''    <div id="rc-t" class="h">Missing record? <span class="accent">Add it once.</span></div>
    <div id="rc-up" class="card">
      <div id="rc-drop">{doc_icon('#0f766e', 52)}<span>Drop the outside record here</span><span class="s">Preclear AI reads it and checks the rules again</span></div>
      <div id="rc-file"><span class="pdf" data-layout-ignore>PDF</span><div><div class="nm">Lakeview PT progress note.pdf</div><div id="rc-bar"><div id="rc-fill"></div></div></div><span id="rc-pct">0%</span></div>
      <div id="rc-ok">{check('#16a34a', 34)}6 of 6 weeks confirmed · all 4 rules met</div>
    </div>
    <div id="rc-fly" data-layout-allow-overlap><span class="pdf" data-layout-ignore>PDF</span>Lakeview PT progress note.pdf</div>
    {cursor("rc-cur", None, "#111", 470, 870)}
    <div id="rc-ap" class="card"><span class="av" data-layout-ignore>SK</span><div><div class="t1">Ready to send to Northwind</div><div class="t2">Sara Khan reviews · one click</div></div><div id="rc-btn">Approve<div id="rc-btn2">{check('#fff', 32)}Approved</div></div></div>
    {cursor("rc-cur2", None, "#111", 1500, 1000)}'''
js = """
      title("#rc-t", 0.1);
      rise("#rc-up", 0.15);
      tl.fromTo(["#rc-fly", "#rc-cur"], { opacity: 0, x: -200 }, { opacity: 1, x: 0, duration: 0.5, ease: "expo.out" }, B(0.3));
      tl.fromTo(["#rc-fly", "#rc-cur"], { x: 0, y: 0 }, { x: 640, y: -470, duration: B(1.6), ease: "power2.inOut", immediateRender: false }, B(2.2));
      tl.fromTo("#rc-drop", { backgroundColor: "#f0fdfa" }, { backgroundColor: "#ccfbf1", duration: 0.2 }, B(3.6));
      out(["#rc-fly", "#rc-cur"], B(4.2));
      tl.fromTo("#rc-file", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, B(4.2));
      tl.fromTo("#rc-fill", { scaleX: 0 }, { scaleX: 1, duration: B(1.7), ease: "power1.inOut" }, B(4.3));
      count("#rc-pct", 0, 100, B(4.3), B(1.7), (v) => Math.round(v) + "%");
      tl.fromTo("#rc-ok", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, B(6.2));
      rise("#rc-ap", B(7.5));
      tl.fromTo("#rc-cur2", { opacity: 0, x: 0, y: 0 }, { opacity: 1, x: -200, y: -150, duration: B(1.4), ease: "power2.out" }, B(8));
      tl.fromTo("#rc-cur2", { x: -200, y: -150 }, { x: -230, y: -190, duration: B(0.6), ease: "power2.inOut", immediateRender: false }, B(9.4));
      click("#rc-cur2", B(10)); press("#rc-btn", B(10));
      tl.fromTo("#rc-btn2", { opacity: 0 }, { opacity: 1, duration: 0.15 }, B(10) + 0.06);
      out("#rc-cur2", B(11));
      tl.fromTo(["#rc-t", "#rc-up", "#rc-ap"], { opacity: 1, scale: 1, filter: "blur(0px)" }, { opacity: 0, scale: 1.4, filter: "blur(18px)", duration: 0.5, ease: "power3.in", immediateRender: false }, B(13) - 0.1);
"""
write("record", css, body, js)

# ================================================================ browser agent (94-116)
FIELDS = [("Member ID", "NWH-448120"), ("Date of birth", "03/14/1978"), ("Patient", "Maria Alvarez"),
          ("Service", "MRI lumbar spine (72148)"), ("Diagnosis", "Lumbar radiculopathy (M54.16)"), ("Ordering clinic", "Cedar Grove Clinic")]
STEPS = ["Opened the insurance portal", "Signed in", "Filled 6 fields", "Uploaded 3 documents", "Submitted the request", "Approved · NWH-7A152161"]
STEP_AT = [1, 3.5, 12, 15, 16.5, 17.5]
# field geometry inside the page (scene pixels) for the cursor
GX = [150 + 40, 150 + 40 + 560]  # window left 90 + page pad
css = """
#ag-win { left:90px; top:80px; width:1200px; height:920px; overflow:hidden; border-radius:24px; }
#ag-bar { height:76px; background:#f3f2ef; border-bottom:1.5px solid #e7e6e1; display:flex; align-items:center; gap:12px; padding:0 24px; }
#ag-bar .d { width:16px; height:16px; border-radius:50%; background:#d9d8d2; }
#ag-url { margin-left:18px; flex:1; height:50px; border-radius:12px; background:#fff; border:1.5px solid #e7e6e1; font-size:28px; color:#52525b; display:flex; align-items:center; padding:0 20px; white-space:nowrap; overflow:hidden; }
#ag-live { display:flex; gap:10px; align-items:center; border-radius:999px; background:#fee2e2; color:#dc2626; font-size:28px; font-weight:700; padding:8px 18px; }
#ag-live .dt { width:12px; height:12px; border-radius:50%; background:#dc2626; }
#ag-page { position:relative; height:844px; padding:30px 50px; }
#ag-brand { display:flex; align-items:center; gap:16px; font-size:30px; font-weight:800; color:#1e3a8a; }
#ag-brand .nm { width:46px; height:46px; border-radius:11px; background:#1e3a8a; color:#fff; display:grid; place-items:center; font-size:28px; }
#ag-login { position:absolute; left:50px; right:50px; top:120px; }
#ag-login h2, #ag-form h2 { font-size:42px; font-weight:700; letter-spacing:-0.03em; margin-bottom:22px; }
.fld .lb { font-size:28px; font-weight:600; color:#8a8a92; margin-bottom:8px; }
.in { height:70px; border:2px solid #e2e0da; border-radius:14px; font-size:30px; font-weight:550; display:flex; align-items:center; padding:0 20px; white-space:nowrap; overflow:hidden; }
#ag-signin { margin-top:26px; width:240px; height:74px; border-radius:16px; background:#1e3a8a; color:#fff; font-size:30px; font-weight:700; display:grid; place-items:center; }
#ag-form { position:absolute; left:50px; right:50px; top:120px; opacity:0; }
.grid { display:grid; grid-template-columns:1fr 1fr; gap:18px 30px; }
#ag-dz { margin-top:22px; border:3px dashed #cbd5e1; border-radius:16px; padding:16px 20px; }
#ag-dz .lb { font-size:28px; font-weight:650; color:#3f3f46; }
.fr { display:flex; align-items:center; gap:14px; font-size:26px; font-weight:600; margin-top:10px; opacity:0; }
.fr .pdf { width:34px; height:40px; border-radius:6px; background:#fee2e2; color:#dc2626; font-size:13px; font-weight:800; display:grid; place-items:center; }
.fr .bar { flex:1; height:10px; border-radius:5px; background:#eceae4; overflow:hidden; }
.fr .bar i { display:block; height:100%; background:#14b8a6; transform-origin:0 50%; }
#ag-submit { position:absolute; right:50px; top:112px; width:250px; height:80px; border-radius:16px; background:#1e3a8a; color:#fff; font-size:32px; font-weight:700; display:grid; place-items:center; }
#ag-res { position:absolute; left:50px; right:50px; top:330px; height:200px; border-radius:20px; background:#f0fdf4; border:3px solid #16a34a; display:flex; align-items:center; gap:28px; padding:0 36px; opacity:0; }
#ag-res .ok { width:96px; height:96px; border-radius:50%; background:#16a34a; display:grid; place-items:center; flex:none; }
#ag-res .big { font-size:54px; font-weight:700; letter-spacing:-0.035em; color:#15803d; }
#ag-res .ref { font-size:28px; color:#52525b; font-weight:600; }
#ag-log { left:1320px; top:80px; width:520px; padding:30px 30px; }
#ag-log h3 { display:flex; align-items:center; gap:14px; font-size:32px; font-weight:700; margin-bottom:12px; }
.st { display:flex; align-items:center; gap:16px; min-height:96px; border-top:1.5px solid #f1f0ec; font-size:28px; font-weight:600; opacity:0.3; }
.st .ic { width:42px; height:42px; border-radius:50%; border:3px solid #d4d4d8; position:relative; flex:none; }
.st .ic span { position:absolute; inset:-3px; border-radius:50%; background:#16a34a; display:grid; place-items:center; opacity:0; }
"""
fhtml = "\n".join(f'          <div class="fld"><div class="lb">{l}</div><div class="in" id="ag-f{i}"><span id="ag-f{i}-v"></span></div></div>' for i, (l, v) in enumerate(FIELDS))
files = ["Visit note, Oct 2", "Lakeview PT note", "MRI order"]
fr = "\n".join(f'          <div class="fr" id="ag-fr{i}"><span class="pdf" data-layout-ignore>PDF</span>{n}<span class="bar"><i id="ag-fb{i}"></i></span></div>' for i, n in enumerate(files))
steps = "\n".join(f'        <div class="st" id="ag-s{i}"><span class="ic"><span id="ag-s{i}-k">{check("#fff", 24)}</span></span>{s}</div>' for i, s in enumerate(STEPS))
body = f'''    <div id="ag-win" class="card">
      <div id="ag-bar"><span class="d"></span><span class="d"></span><span class="d"></span><div id="ag-url"><span id="ag-urlt"></span></div><span id="ag-live"><span id="ag-ldot" class="dt"></span>Live</span></div>
      <div id="ag-page">
        <div id="ag-brand"><span class="nm">N</span>Northwind Health · Insurance portal</div>
        <div id="ag-login"><h2>Provider sign in</h2>
          <div class="fld"><div class="lb">Username</div><div class="in" id="ag-u"><span id="ag-u-v"></span></div></div>
          <div class="fld" style="margin-top:16px"><div class="lb">Password</div><div class="in" id="ag-pw"><span id="ag-pw-v"></span></div></div>
          <div id="ag-signin">Sign in</div></div>
        <div id="ag-form"><h2>New prior authorization request</h2>
          <div class="grid">
{fhtml}
          </div>
          <div id="ag-dz"><div class="lb">Clinical documents</div>
{fr}
          </div>
        </div>
        <div id="ag-submit">Submit</div>
        <div id="ag-res"><span class="ok">{check('#fff', 56)}</span><div><div class="big">Certified in total</div><div class="ref">Reference NWH-7A152161 · Approved</div></div></div>
      </div>
    </div>
    <div id="ag-log" class="card"><h3>{mark(44)}<span>Agent at work</span></h3>
{steps}
    </div>
    {cursor("ag-cur", "Preclear AI", "#0f766e", 700, 600)}'''
# cursor targets (scene px): window left 90, page top 80+76=156, page pad 50 -> content x 140, form top 156+120=276
fx = lambda i: 140 + (i % 2) * 565 + 300
fy = lambda i: 276 + 66 + (i // 2) * 122 + 70
js = f"""
      tl.fromTo("#ag-win", {{ opacity: 0, scale: 0.7, filter: "blur(18px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }}, 0);
      rise("#ag-log", B(0.5));
      tl.fromTo("#ag-ldot", {{ opacity: 1 }}, {{ keyframes: Array.from({{ length: 22 }}, (_, i) => ({{ opacity: i % 2 ? 1 : 0.2, duration: B(1) }})) }}, B(0.5));
      typeIn("#ag-urlt", "provider.northwind-health.example", 0.2, 0.7);
      const STEP_AT = {J(STEP_AT)};
      STEP_AT.forEach((a, i) => {{
        tl.fromTo("#ag-s" + i, {{ opacity: 0.3 }}, {{ opacity: 1, duration: 0.2 }}, B(a) - 0.3);
        tl.fromTo("#ag-s" + i + "-k", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }}, B(a));
      }});
      // sign in
      const C = "#ag-cur";
      tl.fromTo(C, {{ opacity: 0, x: 0, y: 0 }}, {{ opacity: 1, x: -260, y: -190, duration: B(1), ease: "power2.out" }}, B(0.8));
      typeIn("#ag-u-v", "cedargrove.auth", B(1.4), 0.55);
      tl.fromTo(C, {{ x: -260, y: -190 }}, {{ x: -260, y: -60, duration: 0.3, ease: "power2.inOut", immediateRender: false }}, B(2.3));
      typeIn("#ag-pw-v", "••••••••••", B(2.5), 0.4);
      tl.fromTo(C, {{ x: -260, y: -60 }}, {{ x: -420, y: 50, duration: 0.3, ease: "power2.inOut", immediateRender: false }}, B(3.1));
      click(C, B(3.5)); press("#ag-signin", B(3.5));
      out("#ag-login", B(3.9));
      tl.fromTo(["#ag-form", "#ag-submit"], {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }}, B(4));
      const F = {J([v for _, v in FIELDS])};
      const FX = {J([fx(i) - 700 for i in range(6)])}, FY = {J([fy(i) - 600 for i in range(6)])};
      let px = -420, py = 50;
      F.forEach((v, i) => {{
        const at = B(4.5 + i * 1.25);
        tl.fromTo(C, {{ x: px, y: py }}, {{ x: FX[i], y: FY[i], duration: 0.3, ease: "power2.inOut", immediateRender: false }}, at - 0.32);
        click(C, at - 0.02);
        tl.fromTo("#ag-f" + i, {{ borderColor: "#e2e0da", boxShadow: "0 0 0 0px rgba(20,184,166,0)" }}, {{ borderColor: "#14b8a6", boxShadow: "0 0 0 6px rgba(20,184,166,.18)", duration: 0.1 }}, at);
        typeIn("#ag-f" + i + "-v", v, at + 0.05, 0.5);
        tl.fromTo("#ag-f" + i, {{ borderColor: "#14b8a6", boxShadow: "0 0 0 6px rgba(20,184,166,.18)" }}, {{ borderColor: "#e2e0da", boxShadow: "0 0 0 0px rgba(20,184,166,0)", duration: 0.12, immediateRender: false }}, at + 0.6);
        px = FX[i]; py = FY[i];
      }});
      // upload 3 docs
      tl.fromTo(C, {{ x: px, y: py }}, {{ x: 40, y: 150, duration: 0.35, ease: "power2.inOut", immediateRender: false }}, B(12.2));
      [0, 1, 2].forEach((i) => {{
        const at = B(12.7 + i * 0.7);
        tl.fromTo("#ag-fr" + i, {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }}, at);
        tl.fromTo("#ag-fb" + i, {{ scaleX: 0 }}, {{ scaleX: 1, duration: B(1.2), ease: "power1.inOut" }}, at + 0.05);
      }});
      tl.fromTo("#ag-dz", {{ borderColor: "#cbd5e1" }}, {{ borderColor: "#14b8a6", duration: 0.2 }}, B(12.6));
      // submit
      tl.fromTo(C, {{ x: 40, y: 150 }}, {{ x: 390, y: -345, duration: 0.4, ease: "power2.inOut", immediateRender: false }}, B(16));
      click(C, B(16.5)); press("#ag-submit", B(16.5));
      out(["#ag-submit", C, "#ag-form"], B(17));
      tl.fromTo("#ag-res", {{ opacity: 0, y: 60, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }}, B(17.5));
      blurOut(["#ag-win", "#ag-log"], B(21.2));
"""
write("agent", css, body, js)

# ================================================================ scale (116-126)
PEOPLE = ["Maria Alvarez", "James Okafor", "Priya Raman", "Tom Becker", "Lena Novak", "Omar Haddad", "Grace Kim", "Luis Ortega",
          "Hannah Weiss", "Samir Patel", "Ruth Mensah", "Diego Ramos", "Ana Costa", "Ben Carter", "Mei Lin", "Noah Fischer",
          "Ivy Brooks", "Karim Saleh", "Sofia Rossi", "Daniel Park", "Ella Grant", "Yusuf Ali", "Nora Quinn", "Leo Dubois"]
TESTS = ["MRI, lower back", "CT, chest", "Physical therapy", "MRI, knee", "Sleep study", "CT, head", "MRI, shoulder", "PET scan",
         "Ultrasound, heart", "MRI, brain", "Allergy testing", "CT, abdomen"]
INS = ["Northwind Health", "Harbor Health", "Summit Mutual", "Bluewater Care", "Cedar Plan"]
NEED = {9, 17}
N = len(PEOPLE)
def row(i):
    t = TESTS[(i * 5) % len(TESTS)] if i else TESTS[0]
    ins = INS[(i * 3) % len(INS)] if i else INS[0]
    last = '<span class="st s-need">Needs a record</span>' if i in NEED else '<span class="st s-ok">Approved</span>'
    return f'        <div class="tr" id="sc-r{i}"><span class="tg" id="sc-tg{i}"><span class="kn"></span></span><span class="nm">{PEOPLE[i]}</span><span>{t}</span><span>{ins}</span><span class="stw"><span class="st s-run" data-layout-ignore>Checking</span>{last}</span></div>'
css = """
#sc-t { top:60px; font-size:76px; }
#sc-win { left:160px; top:170px; width:1600px; height:770px; overflow:hidden; border-radius:24px; }
#sc-top { padding:30px 46px 0; }
#sc-hd { display:flex; align-items:center; gap:16px; font-size:34px; font-weight:700; }
#sc-count { margin-left:auto; font-size:32px; font-weight:700; font-variant-numeric:tabular-nums; }
#sc-crumbs { margin-top:8px; font-size:28px; color:#8a8a92; }
.th, .tr { display:grid; grid-template-columns:90px 1.1fr 1fr 1fr 0.9fr; align-items:center; padding:0 46px; }
.th { font-size:28px; color:#8a8a92; font-weight:600; position:absolute; top:150px; left:0; right:0; }
#sc-list { position:absolute; left:0; right:0; top:200px; bottom:0; overflow:hidden; }
#sc-rows { position:absolute; left:0; right:0; top:0; }
.tr { height:74px; font-size:30px; color:#3f3f46; border-top:1px solid #f1f0ec; }
.tr .nm { color:#18181b; font-weight:600; }
.tg { width:56px; height:32px; border-radius:999px; background:#d9d8d2; position:relative; }
.tg .kn { position:absolute; left:4px; top:4px; width:24px; height:24px; border-radius:50%; background:#fff; }
.stw { position:relative; height:44px; }
.st { position:absolute; left:0; top:0; height:44px; padding:0 18px; border-radius:999px; font-size:28px; font-weight:650; display:flex; align-items:center; white-space:nowrap; }
.s-run { background:#f1f0ec; color:#8a8a92; }
.s-ok { background:#dcfce7; color:#15803d; opacity:0; }
.s-need { background:#ffedd5; color:#c2410c; opacity:0; }
#sc-tw { position:absolute; left:0; right:0; top:968px; display:flex; justify-content:center; }
#sc-toast { background:#18181b; color:#fff; border-radius:999px; padding:18px 34px; font-size:30px; font-weight:600; display:flex; gap:14px; align-items:center; white-space:nowrap; z-index:5; }
"""
body = f'''    <div id="sc-t" class="h">Every order. <span class="accent">Every insurer.</span></div>
    <div id="sc-win" class="card">
      <div id="sc-top"><div id="sc-hd">{mark(46)}Today's prior auth requests<span id="sc-count">0/{N} approved</span></div><div id="sc-crumbs">Cedar Grove Clinic · {N} new orders · run by Preclear AI</div></div>
      <div class="th"><span></span><span>Patient</span><span>Test</span><span>Insurer</span><span>Status</span></div>
      <div id="sc-list"><div id="sc-rows">
{chr(10).join(row(i) for i in range(N))}
      </div></div>
    </div>
    <div id="sc-tw"><div id="sc-toast">{check('#4ade80', 30)}22 approved today · zero phone calls</div></div>'''
js = f"""
      title("#sc-t", 0.05);
      tl.fromTo("#sc-win", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }}, 0.05);
      const N = {N}, NEED = {J(sorted(NEED))};
      for (let i = 0; i < N; i++) {{
        const r = "#sc-r" + i, base = B(1) + i * 0.13;
        const last = NEED.includes(i) ? r + " .s-need" : r + " .s-ok";
        swap(r + " .s-run", last, base);
        if (!NEED.includes(i)) {{
          tl.fromTo("#sc-tg" + i, {{ backgroundColor: "#d9d8d2" }}, {{ backgroundColor: "#16a34a", duration: 0.12 }}, base);
          tl.fromTo("#sc-tg" + i + " .kn", {{ x: 0 }}, {{ x: 24, duration: 0.12 }}, base);
        }}
      }}
      tl.fromTo("#sc-rows", {{ y: 0 }}, {{ y: -(N * 74 - 560), duration: N * 0.13, ease: "power1.inOut" }}, B(2));
      count("#sc-count", 0, 22, B(1), (N - 1) * 0.13, (v) => Math.round(v) + "/" + N + " approved");
      tl.fromTo("#sc-count", {{ color: "#18181b" }}, {{ color: "#15803d", duration: 0.3 }}, B(1) + (N - 1) * 0.13);
      tl.fromTo("#sc-toast", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.8)" }}, B(5.5));
      blurOut(["#sc-t", "#sc-win", "#sc-tw"], B(9.3));
"""
write("scale", css, body, js)

# ================================================================ cta (126-end)
css = """
#ct-lock { position:absolute; left:0; right:0; top:200px; display:flex; justify-content:center; align-items:center; gap:34px; }
#ct-name { font-size:140px; font-weight:600; letter-spacing:-0.05em; line-height:1; }
#ct-q { top:430px; font-size:64px; font-weight:500; }
#ct-btn { position:absolute; left:50%; top:580px; width:460px; height:120px; margin-left:-230px; border-radius:999px; background:#0f766e; color:#fff; font-size:46px; font-weight:700; display:flex; align-items:center; justify-content:center; gap:18px; box-shadow:0 24px 60px rgba(15,118,110,.4); }
#ct-ring { position:absolute; left:50%; top:580px; width:460px; height:120px; margin-left:-230px; border-radius:999px; border:4px solid #14b8a6; opacity:0; }
#ct-chips { position:absolute; left:0; right:0; top:790px; display:flex; justify-content:center; gap:18px; }
#ct-chips span { background:rgba(255,255,255,.8); border-radius:999px; padding:14px 28px; font-size:28px; font-weight:600; color:#3f3f46; }
"""
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" style="width:40px;height:40px"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
body = f'''    <div id="ct-lock"><div id="ct-mw">{mark(140, "", "box-shadow:0 20px 60px rgba(15,118,110,.35)")}</div><div id="ct-name">Preclear <span class="accent">AI</span></div></div>
    <div id="ct-q" class="h">Want to automate your healthcare workflows?</div>
    <div id="ct-ring"></div>
    <div id="ct-btn">Book a call{ARROW}</div>
    <div id="ct-chips"><span id="ct-c1">Works with Epic</span><span id="ct-c2">Stedi insurance checks</span><span id="ct-c3">Insurer websites</span></div>
    {cursor("ct-cur", None, "#111", 1300, 900)}'''
js = """
      tl.fromTo("#ct-mw", { scale: 0.4, opacity: 0, rotation: -15 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.8, ease: "expo.out" }, B(0.3));
      tl.fromTo("#ct-name", { opacity: 0, x: -50, filter: "blur(16px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.8, ease: "expo.out" }, B(1));
      title("#ct-q", B(2.5));
      pop("#ct-btn", B(4.5));
      ["#ct-c1", "#ct-c2", "#ct-c3"].forEach((c, i) => rise(c, B(5) + i * 0.12, 0.45));
      tl.fromTo("#ct-cur", { opacity: 0, x: 0, y: 0 }, { opacity: 1, x: -150, y: -225, duration: B(1.7), ease: "power2.inOut" }, B(5.6));
      click("#ct-cur", B(7.4)); press("#ct-btn", B(7.4));
      tl.fromTo("#ct-ring", { scale: 1, opacity: 0.9 }, { scale: 1.35, opacity: 0, duration: 0.5, ease: "power2.out", immediateRender: false }, B(7.4));
      tl.fromTo("#ct-btn", { backgroundColor: "#0f766e" }, { backgroundColor: "#115e59", duration: 0.15 }, B(7.4));
"""
write("cta", css, body, js)

# ================================================================ root
T = {c: (s, d) for c, s, d in scene_times()}
def at(c, beats):
    return round(T[c][0] + b(beats) + 1 / 30, 3)

SFX = [
    ("op-mark", "sparkle", 0.1, 0.3),
    ("pb-sign", "click-soft", at("problem", 0) + 0.3, 0.5), ("pb-signed", "pop", at("problem", 2), 0.5),
    ("pb-phone", "notification", at("problem", 4), 0.25), ("pb-fax", "pop", at("problem", 5), 0.35),
    ("pb-w0", "error", at("problem", 7), 0.15), ("pb-note", "pop", at("problem", 9), 0.35), ("pb-mail", "ping", at("problem", 10), 0.3),
    ("pb-cal", "pop", at("problem", 11), 0.35), ("pb-denied", "impact-bass-2", at("problem", 15), 0.3),
    ("pb-type", "typing", at("problem", 17), 0.25),
    ("mt-hit", "impact-bass-1", at("meet", 0), 0.6), ("mt-mark", "sparkle", at("meet", 0.2), 0.35), ("mt-out", "whoosh", at("meet", 7.2), 0.3),
]
for i in range(6):
    SFX.append((f"ig-n{i}", "pop", at("integ", 1.5 + i), 0.3))
SFX += [("ig-out", "whoosh", at("integ", 15), 0.3)] + [(f"ig-p{k}", "ping", at("integ", bt), 0.18) for k, bt in enumerate([8, 10, 12])]
for i in range(3):
    SFX.append((f"dc-q{i}", "whoosh-short", at("docs", 3 + i * 2.5) + 1.4, 0.25))
    SFX.append((f"dc-k{i}", "click-soft", at("docs", 3 + i * 2.5) + 2.3, 0.5))
SFX += [("dc-miss", "error", at("docs", 14), 0.18), ("dc-out", "whoosh", at("docs", 19.2), 0.3),
        ("rc-drop", "pop", at("record", 4.2), 0.45), ("rc-ok", "chime", at("record", 6.2), 0.35),
        ("rc-approve", "click", at("record", 10), 0.8), ("rc-zoom", "whoosh", at("record", 13) - 0.1, 0.35),
        ("ag-type-u", "key-press", at("agent", 1.4), 0.3), ("ag-type-p", "key-press", at("agent", 2.5), 0.3),
        ("ag-signin", "click", at("agent", 3.5), 0.6)]
for i in range(6):
    SFX.append((f"ag-k{i}", "key-press", at("agent", 4.5 + i * 1.25), 0.3))
for i in range(3):
    SFX.append((f"ag-up{i}", "pop", at("agent", 12.7 + i * 0.7), 0.3))
SFX += [("ag-submit", "click", at("agent", 16.5), 0.8), ("ag-cert", "notification", at("agent", 17.5), 0.4),
        ("ag-out", "whoosh", at("agent", 21.2), 0.3),
        ("sc-toast", "pop", at("scale", 5.5), 0.5), ("sc-out", "whoosh-short", at("scale", 9.3), 0.3),
        ("ct-mark", "sparkle", at("cta", 0.3), 0.3), ("ct-btn", "pop", at("cta", 4.5), 0.4), ("ct-click", "click", at("cta", 7.4), 0.9)]
for k in range(5):
    SFX.append((f"sc-t{k}", "click-soft", round(at("scale", 1) + k * 0.6, 3), 0.25))

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/sfx/{f}.mp3"]).strip())
hosts = "\n".join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{s}" data-duration="{d}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for c, s, d in scene_times())
aud = []
for n, (i, f, s, v) in enumerate(SFX):
    d = round(min(dur(f), DUR - s), 3)
    aud.append(f'      <audio id="s-{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{s}" data-duration="{d}" data-media-start="0" data-volume="{v}" data-track-index="{4 + n % 8}"></audio>')
INDEX = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #f5f4f0; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
      <div id="ground" data-composition-id="ground" data-composition-src="compositions/ground.html" data-start="0" data-duration="{DUR}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
{hosts}
      <audio id="bgm" class="clip" src="assets/bgm/funky.mp3" data-start="0" data-duration="{DUR}" data-media-start="{MEDIA_START}" data-volume="0.34" data-fade-in="0.3" data-fade-out="1.0" data-track-index="3"></audio>
{chr(10).join(aud)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
open("index.html", "w").write(INDEX)
print("media start", MEDIA_START, "scenes:", scene_times())
