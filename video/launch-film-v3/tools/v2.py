# Builds the v2 film: compositions/*.html and index.html.
# Run from the project root: python3 tools/v2.py
import json, subprocess

P = 0.5193          # one beat of the music, in seconds
MEDIA_START = 79.86  # where the film starts in the song
DUR = 58.0

def b(n):
    return round(n * P, 3)

SCENES = [("open", 0, 8), ("chat", 8, 38), ("headline", 38, 46), ("chat2", 46, 58),
          ("portal", 58, 78), ("scale", 78, 94), ("claim", 94, 102), ("endcard", 102, None)]

def scene_times():
    out = []
    for cid, s, e in SCENES:
        start = b(s)
        end = DUR if e is None else b(e)
        out.append((cid, start, round(end - start, 3)))
    return out

CSS = """
#root { position:absolute; inset:0; font-family: Inter, sans-serif; color:#18181b; overflow:hidden; }
.abs { position:absolute; }
.h { position:absolute; left:0; right:0; text-align:center; font-weight:500; letter-spacing:-0.035em; line-height:1.05; }
.accent { color:#0f766e; }
.card { position:absolute; background:#fff; border:1.5px solid #e7e6e1; border-radius:28px; box-shadow:0 24px 70px rgba(24,24,27,.08); }
.shim { color:transparent; background:linear-gradient(90deg,#0f766e 0%,#5eead4 25%,#0f766e 50%,#5eead4 75%,#0f766e 100%); background-size:200% 100%; -webkit-background-clip:text; background-clip:text; }
.ico { display:inline-grid; place-items:center; flex:none; }
.cursor { position:absolute; width:62px; height:84px; z-index:50; }
"""

SHIELD = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></svg>'

def mark(size, idv="", extra=""):
    r = int(size * 0.27)
    i = f' id="{idv}"' if idv else ""
    return f'<div{i} class="ico" style="width:{size}px;height:{size}px;border-radius:{r}px;background:linear-gradient(135deg,#0f766e,#14b8a6);{extra}">{SHIELD.format(s=int(size*0.58))}</div>'

def check(c, s):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px;flex:none"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

CURSOR = '<svg viewBox="0 0 24 32" style="width:100%;height:100%;filter:drop-shadow(0 5px 8px rgba(0,0,0,.25))"><path d="M2 2 L2 26 L8.5 20 L13 30 L17 28.2 L12.6 18.6 L21 18.6 Z" fill="#111" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg>'

HELPERS = """
      const B = (n) => n * %s;
      const typeIn = (sel, text, at, dur) => {
        const el = document.querySelector(sel); const p = { n: 0 };
        tl.fromTo(p, { n: 0 }, { n: text.length, duration: dur, ease: "none", onUpdate: () => { el.textContent = text.slice(0, Math.round(p.n)); } }, at);
      };
      const count = (sel, from, to, at, dur, fmt) => {
        const el = document.querySelector(sel); const p = { v: from };
        tl.fromTo(p, { v: from }, { v: to, duration: dur, ease: "none", onUpdate: () => { el.textContent = fmt(p.v); } }, at);
      };
      const shimmer = (sel, at, dur) => tl.fromTo(sel, { backgroundPosition: "100%% 0" }, { backgroundPosition: "-100%% 0", duration: dur, ease: "none" }, at);
      const rise = (sel, at, d) => tl.fromTo(sel, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: d || 0.45, ease: "expo.out" }, at);
      const swap = (a, c, at) => { tl.fromTo(a, { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, at); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: 0.2 }, at); };
""" % P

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

def jsstr(s):
    return json.dumps(s)

# ---------------------------------------------------------------- ground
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
      tl.fromTo("#g-v1", { x: 0, y: 0, rotation: -14 }, { x: 160, y: 60, rotation: -6, duration: 58, ease: "none" }, 0);
      tl.fromTo("#g-v2", { x: 0, y: 0 }, { x: -220, y: 40, duration: 58, ease: "none" }, 0);
      tl.fromTo("#g-v3", { x: 0, y: 0, rotation: -14 }, { x: -180, y: -50, rotation: -22, duration: 58, ease: "none" }, 0);
      tl.fromTo("#g-v4", { x: 0 }, { x: 260, duration: 58, ease: "none" }, 0);
      tl.fromTo("#g-vivid", { opacity: 1, scale: 1 }, { opacity: 0, scale: 1.15, duration: 0.9, ease: "power2.inOut" }, __OUT__);
      tl.fromTo("#g-vivid", { opacity: 0, scale: 1.15 }, { opacity: 1, scale: 1, duration: 1.0, ease: "power2.out", immediateRender: false }, __IN__);
      window.__timelines["ground"] = tl;
    })();
  </script>
</template>
""".replace("__OUT__", str(b(7))).replace("__IN__", str(b(101.5)))
open("compositions/ground.html", "w").write(GROUND)

# ---------------------------------------------------------------- open (beats 0-8)
ORDER_TEXT = "New order from Epic: MRI of the lower back for Maria Alvarez. Get it approved by Northwind Health."
BOX_CSS = """
.box { left:310px; width:1300px; padding:30px 38px 26px; }
.box .tag { display:flex; gap:14px; align-items:center; font-size:28px; font-weight:600; color:#8a8a92; }
.box .tag .dot { width:30px; height:30px; border-radius:8px; background:#e8f6f4; display:grid; place-items:center; }
.box .txt { font-size:36px; line-height:1.4; color:#18181b; min-height:100px; margin-top:16px; font-weight:450; }
.box .foot { display:flex; justify-content:space-between; align-items:center; margin-top:10px; }
.box .plus { width:46px; height:46px; border-radius:50%; border:2px solid #e7e6e1; display:grid; place-items:center; color:#8a8a92; font-size:30px; }
.box .send { width:58px; height:58px; border-radius:50%; background:#d4d4d8; display:grid; place-items:center; }
"""
def box(prefix, text=""):
    return f'''    <div id="{prefix}-box" class="card box">
      <div class="tag"><span class="dot">{check("#0f766e",18)}</span>Epic · new signed order</div>
      <div class="txt"><span id="{prefix}-txt">{text}</span></div>
      <div class="foot"><span class="plus">+</span><span id="{prefix}-send" class="send"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="width:28px;height:28px"><path d="M12 19V5M5 12l7-7 7 7"/></svg></span></div>
    </div>'''

css = BOX_CSS + """
#op-lock { position:absolute; left:0; right:0; top:330px; display:flex; justify-content:center; align-items:center; gap:40px; }
#op-name { font-size:170px; font-weight:600; letter-spacing:-0.05em; line-height:1; }
#op-sub { top:540px; font-size:32px; font-weight:600; letter-spacing:.24em; color:#18181b; opacity:.75; }
#op-box { top:700px; }
"""
body = f'''    <div id="op-lock"><div id="op-mw">{mark(170, "op-mark", "box-shadow:0 20px 60px rgba(15,118,110,.35)")}</div><div id="op-name">Preclear <span class="accent">AI</span></div></div>
    <div id="op-sub" class="h">THE PRIOR AUTH AGENT</div>
{box("op")}'''
js = """
      tl.fromTo("#op-mw", { scale: 0.8, rotation: -8 }, { scale: 1, rotation: 0, duration: 0.8, ease: "expo.out" }, 0);
      tl.fromTo("#op-name", { opacity: 0, x: -50, filter: "blur(16px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.8, ease: "expo.out" }, B(1));
      tl.fromTo("#op-sub", { opacity: 0, y: 20 }, { opacity: 0.75, y: 0, duration: 0.5, ease: "expo.out" }, B(3));
      tl.fromTo("#op-box", { opacity: 0, y: 260 }, { opacity: 1, y: 0, duration: 0.9, ease: "expo.out" }, B(5));
      tl.fromTo(["#op-lock", "#op-sub"], { y: 0, opacity: 1, filter: "blur(0px)" }, { y: -140, opacity: 0, filter: "blur(14px)", duration: 0.6, ease: "power3.in", immediateRender: false }, B(6.6));
      tl.fromTo("#op-box", { y: 0 }, { y: -140, duration: 0.6, ease: "power2.inOut", immediateRender: false }, B(6.8));
"""
write("open", css, body, js)
# box ends at top 700-140 = 560: chat scene starts there.

# ---------------------------------------------------------------- chat (beats 8-38)
def line(id_, text_html, cls=""):
    return f'<div id="{id_}" class="ln {cls}">{text_html}</div>'

css = BOX_CSS + """
#ch-box { top:560px; transform-origin: 960px 0; }
#ch-col { position:absolute; left:310px; width:1300px; top:380px; }
.ln { display:flex; align-items:center; gap:22px; font-size:38px; font-weight:500; letter-spacing:-0.015em; min-height:58px; }
.sub { position:relative; margin-left:70px; font-size:32px; font-weight:450; min-height:50px; color:#3f3f46; }
.sub .run, .sub .done { position:absolute; left:0; top:0; display:flex; gap:16px; align-items:center; height:50px; white-space:nowrap; }
.sub .si { width:34px; height:34px; border-radius:9px; display:grid; place-items:center; font-size:20px; } .sub .si[data-layout-ignore] { font-weight:800; color:#fff; flex:none; }
.rule { margin-left:70px; font-size:32px; font-weight:450; color:#3f3f46; min-height:50px; display:flex; align-items:center; gap:12px; white-space:nowrap; }
.rule b { font-weight:650; color:#18181b; }
.miss b { color:#dc2626; }
.miss { color:#b91c1c; }
.gap { height:18px; }
#ch-wait { color:#18181b; }
#ch-wait .wd { width:16px; height:16px; border-radius:50%; background:#f59e0b; margin:0 13px; }
"""
NI = '<span class="si" data-layout-ignore style="background:#1e3a8a">N</span>'
DI = '<span class="si" style="background:#64748b"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" style="width:20px;height:20px"><path d="M7 3h7l4 4v14H7z"/><path d="M10 12h6M10 16h6"/></svg></span>'
def sub(k, run, done, icon):
    return f'''      <div class="sub" id="ch-{k}"><span id="ch-{k}-r" class="run">{icon}<span id="ch-{k}-rt" class="shim"></span></span><span id="ch-{k}-d" class="done" style="opacity:0">{icon}<span>{done}</span>{check("#16a34a",30)}</span></div>'''
RULES = [("Leg pain:", " met. Doctor's note, Oct 2."), ("Pain over 6 weeks:", " met. Note, Sep 4."),
         ("Exam findings:", " met. Note, Oct 2."), ("Physical therapy:", " missing. Chart shows 4 of 6 weeks.")]
rules_html = "\n".join(f'      <div class="rule{" miss" if i==3 else ""}" id="ch-u{i}"><b>{a}</b><span id="ch-u{i}-t"></span></div>' for i, (a, _) in enumerate(RULES))
body = f'''{box("ch", "")}
    <div id="ch-col">
      <div class="ln" id="ch-l1">{mark(50)}<span id="ch-l1-t"></span></div>
{sub("s1", "Checking Northwind coverage…", "Coverage active · Northwind Health", NI)}
{sub("s2", "Reading Maria's chart…", "14 notes read · every fact quoted", DI)}
      <div class="gap"></div>
      <div class="ln" id="ch-l2">{mark(50)}<span id="ch-l2-t" style="font-weight:650"></span></div>
{rules_html}
      <div class="gap"></div>
      <div class="ln" id="ch-wait"><span class="wd"></span><span id="ch-wait-t"></span></div>
    </div>'''
js = f"""
      typeIn("#ch-txt", {jsstr(ORDER_TEXT)}, 0.15, 2.6);
      tl.fromTo("#ch-send", {{ backgroundColor: "#d4d4d8" }}, {{ backgroundColor: "#0f766e", duration: 0.2 }}, 2.7);
      tl.fromTo("#ch-send", {{ scale: 1 }}, {{ keyframes: [{{ scale: 0.82, duration: 0.08 }}, {{ scale: 1, duration: 0.2 }}] }}, B(6));
      tl.fromTo("#ch-box", {{ y: 0, scale: 1 }}, {{ y: -485, scale: 0.86, duration: 0.8, ease: "power2.inOut" }}, B(6) + 0.1);
      tl.fromTo("#ch-col", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01 }}, B(7));
      rise("#ch-l1", B(7)); typeIn("#ch-l1-t", {jsstr("On it. Let's get Maria's MRI approved.")}, B(7), 0.9);
      rise("#ch-s1", B(9)); typeIn("#ch-s1-rt", {jsstr("Checking Northwind coverage…")}, B(9), 0.45); shimmer("#ch-s1-rt", B(9), 1.2);
      rise("#ch-s2", B(10)); typeIn("#ch-s2-rt", {jsstr("Reading Maria's chart…")}, B(10), 0.4); shimmer("#ch-s2-rt", B(10), 1.8);
      swap("#ch-s1-r", "#ch-s1-d", B(11));
      swap("#ch-s2-r", "#ch-s2-d", B(13));
      rise("#ch-l2", B(14)); typeIn("#ch-l2-t", {jsstr("Checked against Northwind's MRI rules:")}, B(14), 0.8);
"""
for i, (a, t) in enumerate(RULES):
    js += f'      rise("#ch-u{i}", B({16+i})); typeIn("#ch-u{i}-t", {jsstr(t)}, B({16+i}) + 0.05, 0.42);\n'
js += f"""
      rise("#ch-wait", B(21)); typeIn("#ch-wait-t", {jsstr("One record is missing. I'll hold the request until it's added.")}, B(21), 1.2);
      tl.fromTo("#ch-wait", {{ scale: 1 }}, {{ keyframes: [{{ scale: 1.03, duration: 0.15 }}, {{ scale: 1, duration: 0.3 }}] }}, B(24));
      tl.fromTo(["#ch-col", "#ch-box"], {{ scale: 1, opacity: 1 }}, {{ scale: 1.03, duration: B(6), ease: "none", immediateRender: false }}, B(23));
      tl.fromTo(["#ch-col", "#ch-box"], {{ opacity: 1, filter: "blur(0px)" }}, {{ opacity: 0, filter: "blur(18px)", duration: 0.4, ease: "power3.in", immediateRender: false }}, B(29) + 0.1);
"""
write("chat", css, body, js)

# ---------------------------------------------------------------- headline (beats 38-46)
css = """
#hd-t { top:450px; font-size:150px; }
"""
body = '    <div id="hd-t" class="h"><span id="hd-a"></span><span id="hd-b" class="accent"></span></div>'
js = f"""
      typeIn("#hd-a", {jsstr("Missing record, ")}, 0.15, 0.75);
      typeIn("#hd-b", {jsstr("caught.")}, 0.95, 0.4);
      tl.fromTo("#hd-t", {{ scale: 0.97 }}, {{ scale: 1.02, duration: B(7), ease: "none" }}, 0);
      tl.fromTo("#hd-t", {{ opacity: 1, filter: "blur(0px)" }}, {{ opacity: 0, filter: "blur(18px)", duration: 0.35, ease: "power3.in", immediateRender: false }}, B(7.3));
"""
write("headline", css, body, js)

# ---------------------------------------------------------------- chat2 (beats 46-58)
css = """
#c2-col { position:absolute; left:310px; width:1300px; top:230px; transform-origin: 650px 640px; }
.ln { display:flex; align-items:center; gap:22px; font-size:38px; font-weight:500; letter-spacing:-0.015em; min-height:58px; }
.prev { color:#a1a1aa; font-size:34px; }
.prev .wd { width:16px; height:16px; border-radius:50%; background:#f59e0b; margin:0 13px; opacity:.5; }
.me { display:flex; flex-direction:column; align-items:flex-end; gap:12px; margin:26px 0; }
.file { display:flex; gap:16px; align-items:center; background:#fff; border:1.5px solid #e7e6e1; border-radius:18px; padding:14px 22px; font-size:30px; font-weight:600; }
.file .fi { width:44px; height:52px; border-radius:8px; background:#fee2e2; color:#dc2626; font-size:16px; font-weight:800; display:grid; place-items:center; }
.bub { background:#ebeae6; border-radius:30px; padding:18px 30px; font-size:34px; font-weight:450; }
.sub { margin-left:70px; font-size:32px; font-weight:450; color:#3f3f46; min-height:50px; display:flex; gap:16px; align-items:center; }
#c2-ap { margin:22px 0 22px 70px; width:860px; padding:24px 28px; display:flex; align-items:center; gap:22px; position:relative; }
#c2-ap .av { width:62px; height:62px; border-radius:50%; background:#7c3aed; color:#fff; font-size:26px; font-weight:800; display:grid; place-items:center; flex:none; }
#c2-ap .t1 { font-size:32px; font-weight:650; }
#c2-ap .t2 { font-size:28px; color:#8a8a92; margin-top:2px; }
#c2-btn { margin-left:auto; position:relative; height:66px; width:220px; border-radius:16px; background:#0f766e; color:#fff; font-size:30px; font-weight:650; display:grid; place-items:center; }
#c2-btn2 { position:absolute; inset:0; border-radius:16px; background:#16a34a; display:flex; gap:10px; align-items:center; justify-content:center; opacity:0; }
#c2-cur { left:1300px; top:820px; }
"""
body = f'''    <div id="c2-col">
      <div class="ln prev"><span class="wd"></span>One record is missing. I'll hold the request until it's added.</div>
      <div class="me" id="c2-me"><div class="file"><span class="fi" data-layout-ignore>PDF</span>Lakeview PT progress note</div><div class="bub">Added the outside physical therapy note.</div></div>
      <div class="ln" id="c2-l1">{mark(50)}<span id="c2-l1-t"></span></div>
      <div class="sub" id="c2-s1" style="color:#15803d;font-weight:600">{check("#16a34a",30)}6 of 6 weeks confirmed · all 4 rules met</div>
      <div id="c2-ap" class="card"><span class="av" data-layout-ignore>SK</span><div><div class="t1">Ready to send</div><div class="t2">Sara Khan reviews</div></div><div id="c2-btn">Approve<div id="c2-btn2">{check("#fff",30)}Approved</div></div></div>
      <div class="ln" id="c2-l2">{mark(50)}<span id="c2-l2-t" class="shim"></span></div>
    </div>
    <div id="c2-cur" class="cursor">{CURSOR}</div>'''
js = f"""
      tl.fromTo("#c2-col", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0);
      tl.fromTo("#c2-me", {{ opacity: 0, y: 40, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.6)" }}, B(0.5));
      rise("#c2-l1", B(2)); typeIn("#c2-l1-t", {jsstr("Got it. The note covers weeks 5 and 6.")}, B(2), 0.8);
      rise("#c2-s1", B(3.5));
      tl.fromTo("#c2-ap", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }}, B(5));
      tl.fromTo("#c2-cur", {{ opacity: 0, x: 0, y: 0 }}, {{ opacity: 1, x: -60, y: -90, duration: 0.6, ease: "power2.out" }}, B(5.5));
      tl.fromTo("#c2-cur", {{ x: -60, y: -90 }}, {{ x: -228, y: -246, duration: 0.5, ease: "power2.inOut", immediateRender: false }}, B(6.4));
      tl.fromTo("#c2-cur", {{ scale: 1 }}, {{ keyframes: [{{ scale: 0.8, duration: 0.08 }}, {{ scale: 1, duration: 0.18 }}] }}, B(7));
      tl.fromTo("#c2-btn", {{ scale: 1 }}, {{ keyframes: [{{ scale: 0.94, duration: 0.08 }}, {{ scale: 1, duration: 0.25, ease: "back.out(3)" }}] }}, B(7));
      tl.fromTo("#c2-btn2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, B(7) + 0.06);
      tl.fromTo("#c2-cur", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, immediateRender: false }}, B(8));
      rise("#c2-l2", B(8)); typeIn("#c2-l2-t", {jsstr("On it. Opening Northwind's website…")}, B(8), 0.8); shimmer("#c2-l2-t", B(8), 2.2);
      tl.fromTo("#c2-col", {{ y: 0 }}, {{ y: -120, duration: 1.0, ease: "power2.inOut" }}, B(4.6));
      tl.fromTo("#c2-col", {{ scale: 1, opacity: 1, filter: "blur(0px)" }}, {{ scale: 2.6, opacity: 0, filter: "blur(20px)", duration: 0.6, ease: "power3.in", immediateRender: false }}, B(10.8));
"""
write("chat2", css, body, js)

# ---------------------------------------------------------------- portal (beats 58-78)
FIELDS = [("Member ID", "NWH-448120"), ("Date of birth", "03/14/1978"), ("Patient", "Maria Alvarez"),
          ("Service", "MRI lumbar spine (72148)"), ("Diagnosis", "Lumbar radiculopathy (M54.16)"), ("Ordering clinic", "Cedar Grove Clinic")]
fhtml = "\n".join(f'''          <div class="fld"><div class="lb">{l}</div><div id="pt-f{i}" class="in"><span id="pt-f{i}-v"></span></div></div>''' for i, (l, v) in enumerate(FIELDS))
css = """
#pt-win { left:140px; top:90px; width:1640px; height:900px; overflow:hidden; border-radius:26px; }
#pt-bar { height:82px; background:#f3f2ef; border-bottom:1.5px solid #e7e6e1; display:flex; align-items:center; gap:14px; padding:0 30px; }
#pt-bar .d { width:18px; height:18px; border-radius:50%; background:#d9d8d2; }
#pt-url { margin-left:24px; flex:1; height:54px; border-radius:12px; background:#fff; border:1.5px solid #e7e6e1; font-size:28px; color:#52525b; display:flex; align-items:center; padding:0 22px; }
#pt-live { display:flex; gap:12px; align-items:center; border-radius:999px; background:#fee2e2; color:#dc2626; font-size:28px; font-weight:700; padding:10px 22px; }
#pt-live .dt { width:14px; height:14px; border-radius:50%; background:#dc2626; }
#pt-page { padding:38px 70px; position:relative; height:818px; }
#pt-brand { display:flex; align-items:center; gap:18px; font-size:32px; font-weight:800; color:#1e3a8a; }
#pt-brand .nm { width:50px; height:50px; border-radius:12px; background:#1e3a8a; color:#fff; display:grid; place-items:center; font-size:30px; }
#pt-page h2 { font-size:46px; font-weight:650; letter-spacing:-0.03em; margin:20px 0 24px; }
.grid { display:grid; grid-template-columns:1fr 1fr; gap:22px 40px; }
.fld .lb { font-size:28px; font-weight:600; color:#8a8a92; margin-bottom:8px; }
.in { height:76px; border:2px solid #e2e0da; border-radius:14px; font-size:34px; font-weight:550; display:flex; align-items:center; padding:0 22px; }
#pt-foot { position:absolute; left:70px; right:70px; bottom:50px; display:flex; align-items:center; gap:20px; }
#pt-att { display:flex; gap:14px; align-items:center; background:#e8f6f4; color:#0f766e; font-size:30px; font-weight:650; border-radius:999px; padding:14px 26px; }
#pt-prog { font-size:30px; font-weight:600; }
#pt-submit { margin-left:auto; width:290px; height:88px; border-radius:18px; background:#1e3a8a; color:#fff; font-size:36px; font-weight:700; display:grid; place-items:center; }
#pt-res { position:absolute; left:70px; right:70px; bottom:40px; height:190px; border-radius:22px; background:#f0fdf4; border:3px solid #16a34a; display:flex; align-items:center; gap:34px; padding:0 44px; }
#pt-res .ok { width:110px; height:110px; border-radius:50%; background:#16a34a; display:grid; place-items:center; flex:none; }
#pt-res .big { font-size:60px; font-weight:700; letter-spacing:-0.035em; color:#15803d; }
#pt-res .ref { font-size:30px; color:#52525b; font-weight:600; margin-top:4px; }
#pt-cur { left:1350px; top:640px; }
"""
body = f'''    <div id="pt-win" class="card">
      <div id="pt-bar"><span class="d"></span><span class="d"></span><span class="d"></span><div id="pt-url">provider.northwind-health.example/prior-auth/new</div><span id="pt-live"><span id="pt-ldot" class="dt"></span>Live</span></div>
      <div id="pt-page">
        <div id="pt-brand"><span class="nm">N</span>Northwind Health · Provider website</div>
        <h2>New prior authorization request</h2>
        <div class="grid">
{fhtml}
        </div>
        <div id="pt-foot"><div id="pt-att">{check("#0f766e",28)}Doctor's notes attached</div><span id="pt-prog" class="shim">Preclear is filling this in</span><div id="pt-submit">Submit</div></div>
        <div id="pt-res"><span class="ok">{check("#fff",64)}</span><div><div class="big">Certified in total</div><div class="ref">Reference NWH-7A152161 · Approved by Northwind</div></div></div>
        <div id="pt-cur" class="cursor">{CURSOR}</div>
      </div>
    </div>'''
js = """
      tl.fromTo("#pt-win", { opacity: 0, scale: 0.6, filter: "blur(20px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }, 0);
      tl.fromTo("#pt-ldot", { opacity: 1 }, { keyframes: Array.from({ length: 18 }, (_, i) => ({ opacity: i % 2 ? 1 : 0.2, duration: B(1) })) }, B(1));
      shimmer("#pt-prog", B(1), B(14));
      const F = __F__;
      F.forEach((v, i) => {
        const at = B(1 + 2 * i), k = "#pt-f" + i;
        tl.fromTo(k, { borderColor: "#e2e0da", boxShadow: "0 0 0 0px rgba(20,184,166,0)" }, { borderColor: "#14b8a6", boxShadow: "0 0 0 6px rgba(20,184,166,.18)", duration: 0.12 }, at - 0.08);
        typeIn(k + "-v", v, at, 0.75);
        tl.fromTo(k, { borderColor: "#14b8a6", boxShadow: "0 0 0 6px rgba(20,184,166,.18)" }, { borderColor: "#e2e0da", boxShadow: "0 0 0 0px rgba(20,184,166,0)", duration: 0.15, immediateRender: false }, at + 0.85);
      });
      tl.fromTo("#pt-att", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.2)" }, B(12.5));
      tl.fromTo("#pt-cur", { opacity: 0, x: -520, y: -300 }, { opacity: 1, x: 0, y: 0, duration: 0.7, ease: "power2.inOut" }, B(13.5));
      tl.fromTo("#pt-cur", { scale: 1 }, { keyframes: [{ scale: 0.8, duration: 0.08 }, { scale: 1, duration: 0.18 }] }, B(15));
      tl.fromTo("#pt-submit", { scale: 1 }, { keyframes: [{ scale: 0.94, duration: 0.08 }, { scale: 1, duration: 0.2 }] }, B(15));
      tl.fromTo(["#pt-cur", "#pt-foot"], { opacity: 1 }, { opacity: 0, duration: 0.2, immediateRender: false }, B(15.6));
      tl.fromTo("#pt-res", { opacity: 0, y: 70, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }, B(16));
      tl.fromTo("#pt-win", { scale: 1 }, { scale: 1.03, duration: B(4), ease: "none", immediateRender: false }, B(16));
      tl.fromTo("#pt-win", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(20px)", duration: 0.4, ease: "power3.in", immediateRender: false }, B(19.2));
""".replace("__F__", json.dumps([v for _, v in FIELDS]))
write("portal", css, body, js)

# ---------------------------------------------------------------- scale (beats 78-94)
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
    return f'''        <div class="tr" id="sc-r{i}"><span class="tg" id="sc-tg{i}"><span class="kn"></span></span><span class="nm">{PEOPLE[i]}</span><span>{t}</span><span>{ins}</span><span class="stw"><span class="st s-run">Checking</span><span class="st s-sent">Sent</span>{last}</span></div>'''
rows = "\n".join(row(i) for i in range(N))
css = """
#sc-win { left:120px; top:90px; width:1680px; height:900px; overflow:hidden; border-radius:26px; }
#sc-top { padding:34px 50px 0; }
#sc-hd { display:flex; align-items:center; gap:18px; font-size:36px; font-weight:650; letter-spacing:-0.02em; }
#sc-pill { margin-left:auto; font-size:28px; font-weight:600; color:#0f766e; background:#e8f6f4; border-radius:999px; padding:10px 20px; }
#sc-btn { position:relative; height:64px; width:220px; border-radius:14px; background:#0f766e; color:#fff; font-size:28px; font-weight:650; display:grid; place-items:center; }
#sc-btn2 { position:absolute; inset:0; border-radius:14px; background:#16a34a; display:flex; gap:8px; align-items:center; justify-content:center; opacity:0; }
#sc-crumbs { margin-top:12px; font-size:28px; color:#8a8a92; }
#sc-tabs { display:flex; gap:34px; margin-top:22px; font-size:28px; color:#8a8a92; font-weight:550; border-bottom:1.5px solid #ecebe7; }
#sc-tabs span { padding-bottom:14px; }
#sc-tabs .on { color:#0f766e; border-bottom:3px solid #0f766e; }
#sc-count { margin-left:auto; color:#18181b; font-weight:650; font-variant-numeric:tabular-nums; }
.th, .tr { display:grid; grid-template-columns:90px 1.1fr 1fr 1fr 0.9fr; align-items:center; padding:0 50px; }
.th { font-size:28px; color:#8a8a92; font-weight:600; padding-top:16px; padding-bottom:12px; }
#sc-list { position:absolute; left:0; right:0; top:300px; bottom:0; overflow:hidden; }
#sc-rows { position:absolute; left:0; right:0; top:0; }
.tr { height:76px; font-size:30px; color:#3f3f46; border-top:1px solid #f1f0ec; }
.tr .nm { color:#18181b; font-weight:600; }
.tg { width:56px; height:32px; border-radius:999px; background:#d9d8d2; position:relative; }
.tg .kn { position:absolute; left:4px; top:4px; width:24px; height:24px; border-radius:50%; background:#fff; }
.stw { position:relative; height:44px; }
.st { position:absolute; left:0; top:0; height:44px; padding:0 18px; border-radius:999px; font-size:28px; font-weight:650; display:flex; align-items:center; white-space:nowrap; }
.s-run { background:#f1f0ec; color:#8a8a92; }
.s-sent { background:#fef3c7; color:#b45309; opacity:0; }
.s-ok { background:#dcfce7; color:#15803d; opacity:0; }
.s-need { background:#ffedd5; color:#c2410c; opacity:0; }
#sc-toast { position:absolute; left:50%; bottom:50px; transform:translateX(-50%); background:#18181b; color:#fff; border-radius:999px; padding:18px 34px; font-size:30px; font-weight:600; display:flex; gap:14px; align-items:center; white-space:nowrap; z-index:5; }
"""
body = f'''    <div id="sc-win" class="card">
      <div id="sc-top">
        <div id="sc-hd">{mark(50)}Prior auth requests<span id="sc-pill">Run by Preclear</span><div id="sc-btn">Send all<div id="sc-btn2">{check("#fff",26)}Sent</div></div></div>
        <div id="sc-crumbs">Cedar Grove Clinic · Today · {N} new orders</div>
        <div id="sc-tabs"><span>Orders</span><span>Insurers</span><span class="on">Requests</span><span id="sc-count">0/{N} approved</span></div>
      </div>
      <div class="th" style="position:absolute;top:240px;left:0;right:0"><span></span><span>Patient</span><span>Test</span><span>Insurer</span><span>Status</span></div>
      <div id="sc-list"><div id="sc-rows">
{rows}
      </div></div>
      <div id="sc-toast" data-layout-allow-overlap>{check("#4ade80",30)}22 approvals today · zero phone calls</div>
    </div>'''
js = f"""
      tl.fromTo("#sc-win", {{ opacity: 0, y: 60, filter: "blur(16px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }}, 0);
      tl.fromTo("#sc-btn", {{ scale: 1 }}, {{ keyframes: [{{ scale: 0.94, duration: 0.08 }}, {{ scale: 1, duration: 0.2 }}] }}, B(1));
      tl.fromTo("#sc-btn2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, B(1) + 0.05);
      const N = {N}, NEED = {json.dumps(sorted(NEED))};
      for (let i = 0; i < N; i++) {{
        const r = "#sc-r" + i, base = B(1.5) + i * 0.2;
        tl.fromTo(r, {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }}, Math.max(0.2, base - 1.6));
        swap(r + " .s-run", r + " .s-sent", base);
        const last = NEED.includes(i) ? r + " .s-need" : r + " .s-ok";
        swap(r + " .s-sent", last, base + 0.7);
        if (!NEED.includes(i)) {{
          tl.fromTo("#sc-tg" + i, {{ backgroundColor: "#d9d8d2" }}, {{ backgroundColor: "#16a34a", duration: 0.15 }}, base + 0.7);
          tl.fromTo("#sc-tg" + i + " .kn", {{ x: 0 }}, {{ x: 24, duration: 0.15 }}, base + 0.7);
        }}
      }}
      tl.fromTo("#sc-rows", {{ y: 0 }}, {{ y: -(N * 76 - 560), duration: N * 0.2 + 0.4, ease: "power1.inOut" }}, B(2.5));
      count("#sc-count", 0, 22, B(1.5) + 0.7, (N - 1) * 0.2, (v) => Math.round(v) + "/" + N + " approved");
      tl.fromTo("#sc-count", {{ color: "#18181b" }}, {{ color: "#15803d", duration: 0.3 }}, B(1.5) + 0.7 + (N - 1) * 0.2);
      tl.fromTo("#sc-toast", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.8)" }}, B(12));
      tl.fromTo("#sc-win", {{ opacity: 1, filter: "blur(0px)", scale: 1 }}, {{ opacity: 0, filter: "blur(20px)", scale: 0.96, duration: 0.4, ease: "power3.in", immediateRender: false }}, B(15.2));
"""
write("scale", css, body, js)

# ---------------------------------------------------------------- claim (beats 94-102)
css = """
#cl-t { top:400px; font-size:160px; }
#cl-s { top:620px; font-size:44px; font-weight:450; color:#52525b; letter-spacing:-0.01em; }
"""
body = '''    <div id="cl-t" class="h"><span id="cl-a"></span><span id="cl-b" class="accent"></span></div>
    <div id="cl-s" class="h">From the doctor's order to the insurer's yes.</div>'''
js = f"""
      typeIn("#cl-a", {jsstr("Prior auth, ")}, 0.2, 0.6);
      typeIn("#cl-b", {jsstr("cleared.")}, 0.85, 0.45);
      tl.fromTo("#cl-s", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }}, B(3));
      tl.fromTo(["#cl-t", "#cl-s"], {{ opacity: 1, filter: "blur(0px)" }}, {{ opacity: 0, filter: "blur(18px)", duration: 0.35, ease: "power3.in", immediateRender: false }}, B(7.3));
"""
write("claim", css, body, js)

# ---------------------------------------------------------------- endcard (beats 102-end)
css = """
#en-lock { position:absolute; left:0; right:0; top:390px; display:flex; justify-content:center; align-items:center; gap:40px; }
#en-name { font-size:170px; font-weight:600; letter-spacing:-0.05em; line-height:1; }
#en-sub { top:600px; font-size:32px; font-weight:600; letter-spacing:.24em; opacity:.8; }
#en-chips { position:absolute; left:0; right:0; top:690px; display:flex; justify-content:center; gap:18px; }
#en-chips span { background:rgba(255,255,255,.75); border-radius:999px; padding:14px 28px; font-size:28px; font-weight:600; color:#3f3f46; }
"""
body = f'''    <div id="en-lock"><div id="en-mw">{mark(170, "", "box-shadow:0 20px 60px rgba(15,118,110,.35)")}</div><div id="en-name">Preclear <span class="accent">AI</span></div></div>
    <div id="en-sub" class="h">PRIOR AUTH ON AUTOPILOT</div>
    <div id="en-chips"><span id="en-c1">Works with Epic</span><span id="en-c2">Insurance checks</span><span id="en-c3">Insurer websites</span></div>'''
js = """
      tl.fromTo("#en-mw", { scale: 0.4, opacity: 0, rotation: -15 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.8, ease: "expo.out" }, B(0.5));
      tl.fromTo("#en-name", { opacity: 0, x: -50, filter: "blur(16px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.8, ease: "expo.out" }, B(1.5));
      tl.fromTo("#en-sub", { opacity: 0, y: 20 }, { opacity: 0.8, y: 0, duration: 0.5, ease: "expo.out" }, B(3));
      ["#en-c1", "#en-c2", "#en-c3"].forEach((c, i) => tl.fromTo(c, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45, ease: "expo.out" }, B(5) + i * 0.12));
"""
write("endcard", css, body, js)

# ---------------------------------------------------------------- root
T = {cid: (s, d) for cid, s, d in scene_times()}
def at(cid, beats):
    return round(T[cid][0] + b(beats) + 1 / 30, 3)

SFX = [
    ("open-mark", "sparkle", 0.1, 0.35),
    ("open-box", "whoosh-short", at("open", 5), 0.3),
    ("chat-type", "typing", at("chat", 0) + 0.15, 0.22), ("chat-type2", "typing", at("chat", 0) + 1.55, 0.22),
    ("chat-send", "click", at("chat", 6), 0.7),
    ("chat-tick1", "click-soft", at("chat", 11), 0.55), ("chat-tick2", "click-soft", at("chat", 13), 0.55),
    ("chat-r0", "pop", at("chat", 16), 0.25), ("chat-r1", "pop", at("chat", 17), 0.25), ("chat-r2", "pop", at("chat", 18), 0.25),
    ("chat-r3", "error", at("chat", 19), 0.18),
    ("chat-out", "whoosh", at("chat", 29), 0.3),
    ("head-type", "typing", at("headline", 0) + 0.15, 0.25),
    ("c2-file", "pop", at("chat2", 0.5), 0.5), ("c2-tick", "click-soft", at("chat2", 3.5), 0.55),
    ("c2-approve", "click", at("chat2", 7), 0.8), ("c2-zoom", "whoosh", at("chat2", 10.8), 0.35),
]
for i in range(6):
    SFX.append((f"pt-type{i}", "key-press", at("portal", 1 + 2 * i), 0.35))
    SFX.append((f"pt-typeb{i}", "key-press", at("portal", 1 + 2 * i) + 0.35, 0.25))
SFX += [
    ("pt-att", "pop", at("portal", 12.5), 0.4), ("pt-submit", "click", at("portal", 15), 0.8),
    ("pt-cert", "notification", at("portal", 16), 0.4), ("pt-out", "whoosh", at("portal", 19.2), 0.3),
    ("sc-send", "click", at("scale", 1), 0.6),
    ("sc-toast", "pop", at("scale", 12), 0.5), ("sc-out", "whoosh-short", at("scale", 15.2), 0.3),
    ("cl-type", "typing", at("claim", 0) + 0.2, 0.25),
    ("en-mark", "sparkle", at("endcard", 0.5), 0.35),
]
for k in range(6):
    SFX.append((f"sc-tick{k}", "click-soft", round(at("scale", 1.5) + 0.7 + k * 0.8, 3), 0.3))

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
      <audio id="bgm" class="clip" src="assets/bgm/funky.mp3" data-start="0" data-duration="{DUR}" data-media-start="{MEDIA_START}" data-volume="0.34" data-fade-in="0.4" data-fade-out="1.0" data-track-index="3"></audio>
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
print("scenes:", scene_times())
