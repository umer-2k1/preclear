# Builds the V4 film: compositions/*.html and index.html.
# Run from the project root: python3 tools/v4.py
# Look: evidence chain in one panel, tilted card walls, mask-rise type, one continuous take (see SPEC.md).
import json, subprocess

P = 0.5193                    # one beat, seconds
MEDIA_START = round(79.86 - 26 * P, 3)   # song break under the problem, energy back at beat 36
DUR = 67.0

def b(n):
    return round(n * P, 3)

SCENES = [("open", 0, 8), ("problem", 8, 34), ("meet", 34, 44), ("chain", 44, 104), ("scale", 104, 116), ("cta", 116, None)]

def scene_times():
    return [(c, b(s), round((DUR if e is None else b(e)) - b(s), 3)) for c, s, e in SCENES]

SERIF = "'EB Garamond', serif"
CSS = """
#root { position:absolute; inset:0; font-family: Inter, sans-serif; color:#18181b; overflow:hidden; }
.abs { position:absolute; }
.h { position:absolute; left:0; right:0; text-align:center; font-weight:500; letter-spacing:-0.035em; line-height:1.05; }
.serif { font-family: 'EB Garamond', serif; font-weight:500; letter-spacing:-0.02em; }
.accent { color:#0f766e; }
.mk { display:inline-block; overflow:hidden; vertical-align:top; padding:0 0.04em 0.12em; margin-bottom:-0.12em; }
.mk > span { display:inline-block; }
.card { position:absolute; background:#fff; border:1.5px solid #e7e3d9; border-radius:26px; box-shadow:0 24px 70px rgba(24,24,27,.08); }
.ico { display:inline-grid; place-items:center; flex:none; }
.mono { display:grid; place-items:center; flex:none; border-radius:12px; color:#fff; font-weight:800; }
.cursor { position:absolute; left:0; top:0; width:58px; height:78px; z-index:60; }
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
FAX = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round" style="width:26px;height:26px"><path d="M7 9V3h10v6"/><rect x="3" y="9" width="18" height="9" rx="2"/><path d="M7 15h10v6H7z"/></svg>'
CURSOR = '<svg viewBox="0 0 24 32" style="width:100%;height:100%;filter:drop-shadow(0 5px 8px rgba(0,0,0,.25))"><path d="M2 2 L2 26 L8.5 20 L13 30 L17 28.2 L12.6 18.6 L21 18.6 Z" fill="{f}" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg>'
def cursor(idv, label=None, fill="#111"):
    tag = f'<span class="tagc" data-layout-allow-overlap>{label}</span>' if label else ""
    return f'<div id="{idv}" class="cursor" data-layout-allow-overlap>{CURSOR.format(f=fill)}{tag}</div>'
def masked(idv, text, cls=""):
    return f'<span class="mk"><span id="{idv}" class="{cls}">{text}</span></span>'
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" style="width:40px;height:40px"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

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
      const rise = (sel, at, d) => tl.fromTo(sel, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: d || 0.5, ease: "expo.out" }, at);
      const pop = (sel, at) => tl.fromTo(sel, { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, at);
      const out = (sel, at, d) => tl.fromTo(sel, { opacity: 1 }, { opacity: 0, duration: d || 0.2, immediateRender: false }, at);
      const fadeIn = (sel, at, d) => tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: d || 0.25 }, at);
      const click = (sel, at) => tl.fromTo(sel, { scale: 1 }, { keyframes: [{ scale: 0.82, duration: 0.08 }, { scale: 1, duration: 0.18 }] }, at);
      const press = (sel, at) => tl.fromTo(sel, { scale: 1 }, { keyframes: [{ scale: 0.94, duration: 0.08 }, { scale: 1, duration: 0.25, ease: "back.out(3)" }] }, at);
      const mv = (sel, x0, y0, x1, y1, at, d, ease) => tl.fromTo(sel, { x: x0, y: y0 }, { x: x1, y: y1, duration: d, ease: ease || "power2.inOut", immediateRender: false }, at);
      const maskUp = (sel, at, d) => tl.fromTo(sel, { yPercent: 115 }, { yPercent: 0, duration: d || 0.6, ease: "expo.out" }, at);
      const maskOut = (sel, at, d) => tl.fromTo(sel, { yPercent: 0 }, { yPercent: -115, duration: d || 0.4, ease: "expo.in", immediateRender: false }, at);
      const checkIn = (sel, at) => tl.fromTo(sel, { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }, at);
      const appear = (sel, at) => tl.fromTo(sel, { opacity: 0, y: 26, scale: 0.98 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "expo.out" }, at);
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

# ================================================================ ground: cream canvas, dark layer for the open
GROUND = """<template>
  <style>
    #root { position:absolute; inset:0; overflow:hidden; background:#f4f1ea; }
    .blob { position:absolute; border-radius:50%; filter:blur(120px); }
    #g-a { width:1100px; height:760px; left:-380px; top:-420px; background:rgba(45,212,191,.22); }
    #g-b { width:1000px; height:760px; right:-380px; bottom:-440px; background:rgba(153,246,228,.30); }
    #g-dark { position:absolute; inset:0; background:#071412; }
    #g-glow { width:1400px; height:700px; left:260px; top:-520px; background:rgba(20,184,166,.20); }
  </style>
  <div id="root" data-composition-id="ground" data-width="1920" data-height="1080">
    <div id="g-a" class="blob" data-layout-ignore></div>
    <div id="g-b" class="blob" data-layout-ignore></div>
    <div id="g-dark" data-layout-ignore><div id="g-glow" class="blob" data-layout-ignore></div></div>
  </div>
  <script>
    (function () {
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      tl.fromTo("#g-a", { x: 0, y: 0 }, { x: 260, y: 80, duration: 67, ease: "none" }, 0);
      tl.fromTo("#g-b", { x: 0, y: 0 }, { x: -240, y: -60, duration: 67, ease: "none" }, 0);
      tl.fromTo("#g-glow", { x: -300 }, { x: 300, duration: 19, ease: "none" }, 0);
      tl.fromTo("#g-dark", { opacity: 1 }, { opacity: 0, duration: 0.05, immediateRender: false }, __CUT__);
      window.__timelines["ground"] = tl;
    })();
  </script>
</template>
""".replace("__CUT__", str(b(37)))
open("compositions/ground.html", "w").write(GROUND)

# ================================================================ open (0-8): dark, streak, two lines
css = """
#op-streak { position:absolute; left:0; top:300px; width:900px; height:3px; border-radius:2px; background:linear-gradient(90deg, rgba(94,234,212,0), #5eead4 70%, #fff); box-shadow:0 0 24px #2dd4bf; }
#op-l1, #op-l2 { top:440px; font-size:104px; color:#f4f1ea; }
"""
body = f'''    <div id="op-streak" data-layout-ignore></div>
    <div id="op-l1" class="h serif">{masked("op-a", "The doctor ordered the MRI.")}</div>
    <div id="op-l2" class="h serif">{masked("op-b", 'Now someone has to get it <span style="color:#5eead4">approved.</span>')}</div>'''
js = """
      tl.fromTo("#op-streak", { x: -1000, opacity: 1 }, { x: 2000, opacity: 1, duration: 1.4, ease: "power2.inOut" }, 0.1);
      maskUp("#op-a", B(0.6), 0.7);
      maskOut("#op-a", B(3.6));
      maskUp("#op-b", B(4), 0.7);
      maskOut("#op-b", B(7.4));
"""
write("open", css, body, js)

# ================================================================ problem (8-34): tilted wall of problem cards
CARDS = [  # kind, title, sub
    ("phone", "Calling the insurer", "On hold <b id='pb-hold'>46:58</b>"),
    ("fax", "Faxing 11 pages", "<span id='pb-faxp'>Page 1 of 11</span>"),
    ("err", "Northwind Health · Sign in", "Wrong password (2 of 3)"),
    ("note", "Find the PT notes!", ""),
    ("mail", "More information needed", "Request returned. Send again."),
    ("err", "Harbor Health portal", "Session timed out"),
    ("day", "<span id='pb-day'>Day 1</span>", "Still waiting for a decision"),
    ("err", "Summit Mutual · Provider", "Form version 4 required"),
    ("phone", "Calling the insurer", "Transferred again"),
    ("fax", "Fax failed", "Line busy. Retry at 4 pm."),
    ("mail", "Peer to peer call", "Booked for Friday"),
    ("fax", "Chart notes", "Printed, scanned, faxed"),
    ("err", "Bluewater Care portal", "Upload failed"),
    ("deny", "DENIED", "Missing documents"),
    ("phone", "Calling the clinic", "Where is the MRI order?"),
]
CW, CH, GAP, COLS = 400, 190, 36, 5
POP_ORDER = [6, 0, 12, 3, 9, 1, 14, 5, 10, 2, 7, 11, 4, 8, 13]   # DENIED pops last
def pcard(i):
    k, t, s = CARDS[i]
    x, y = (i % COLS) * (CW + GAP), (i // COLS) * (CH + GAP)
    st = f"left:{x}px;top:{y}px"
    if k == "note":
        return f'<div class="pc note" id="pb-c{i}" style="{st}">{t}</div>'
    if k == "deny":
        return f'<div class="pc deny" id="pb-c{i}" style="{st}"><div class="dt">{t}</div><div class="s">{s}</div></div>'
    tone = {"phone": "#dc2626", "fax": "#52525b", "err": "#dc2626", "mail": "#4338ca", "day": "#dc2626"}[k]
    return f'<div class="pc" id="pb-c{i}" style="{st}"><div class="t">{t}</div><div class="s" style="color:{tone}">{s}</div></div>'
css = f"""
#pb-stage {{ position:absolute; inset:0; }}
#pb-tilt {{ position:absolute; left:{(1920 - (COLS*CW + (COLS-1)*GAP))//2}px; top:{(1080 - (3*CH + 2*GAP))//2}px; width:{COLS*CW + (COLS-1)*GAP}px; height:{3*CH + 2*GAP}px; transform:perspective(1700px) rotateX(30deg) rotateZ(-10deg) scale(1.12); }}
#pb-wall {{ position:absolute; inset:0; }}
.pc {{ position:absolute; width:{CW}px; height:{CH}px; background:#fbfaf7; border-radius:22px; padding:30px 30px; box-shadow:0 30px 60px rgba(0,0,0,.45); }}
.pc .t {{ font-size:32px; font-weight:700; letter-spacing:-0.02em; }}
.pc .s {{ font-size:28px; font-weight:600; margin-top:10px; font-variant-numeric:tabular-nums; }}
.pc.note {{ background:#fde68a; color:#713f12; font-size:38px; font-weight:800; line-height:1.15; }}
.pc.deny {{ background:#fff; border:8px solid #dc2626; }}
.pc.deny .dt {{ color:#dc2626; font-size:64px; font-weight:900; letter-spacing:.04em; line-height:1; }}
.pc.deny .s {{ color:#dc2626; }}
#pb-t {{ top:380px; font-size:136px; white-space:nowrap; color:#f4f1ea; z-index:30; }}
#pb-t2 {{ top:600px; font-size:42px; font-weight:450; color:#cbd5d1; z-index:30; letter-spacing:-0.01em; }}
"""
words = [("pb-w0", "Prior"), ("pb-w1", "auth"), ("pb-w2", "is"), ("pb-w3", 'admin'), ("pb-w4", 'work.')]
head = " ".join(masked(i, w, "red" if n >= 3 else "") for n, (i, w) in enumerate(words))
body = f'''    <div id="pb-stage" data-layout-ignore><div id="pb-tilt" data-layout-ignore><div id="pb-wall" data-layout-ignore>
{chr(10).join("      " + pcard(i) for i in range(len(CARDS)))}
    </div></div></div>
    <div id="pb-t" class="h serif">{head}</div>
    <div id="pb-t2" class="h">{masked("pb-sub", "Phone calls, faxes, portals and paperwork. For every order.")}</div>'''
css += "#pb-t .red { color:#f87171; }\n"
js = f"""
      tl.fromTo("#pb-wall", {{ x: 120, y: 60 }}, {{ x: -140, y: -30, duration: B(26), ease: "none" }}, 0);
      const ORDER = {J(POP_ORDER)};
      ORDER.forEach((c, k) => tl.fromTo("#pb-c" + c, {{ opacity: 0, scale: 0.6, y: 40 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.45, ease: "back.out(1.8)" }}, B(0.5 + k * 0.75)));
      count("#pb-hold", 46 * 60 + 58, 47 * 60 + 14, B(1.25), B(20), (v) => {{ v = Math.floor(v); return Math.floor(v / 60) + ":" + String(v % 60).padStart(2, "0"); }});
      count("#pb-faxp", 1, 9, B(4.25), B(14), (v) => "Page " + Math.floor(v) + " of 11");
      count("#pb-day", 1, 14, B(0.5), B(12), (v) => "Day " + Math.floor(v));
      tl.fromTo("#pb-stage", {{ x: 0 }}, {{ keyframes: [{{ x: -14, duration: 0.04 }}, {{ x: 10, duration: 0.05 }}, {{ x: -5, duration: 0.05 }}, {{ x: 0, duration: 0.06 }}] }}, B(11) + 0.3);
      tl.fromTo("#pb-stage", {{ opacity: 1, filter: "blur(0px)" }}, {{ opacity: 0.22, filter: "blur(8px)", duration: 0.8, ease: "power2.out", immediateRender: false }}, B(12.5));
      ["#pb-w0", "#pb-w1", "#pb-w2", "#pb-w3", "#pb-w4"].forEach((w, i) => maskUp(w, B(13 + i * 0.5), 0.6));
      maskUp("#pb-sub", B(16.5), 0.6);
      ["#pb-w0", "#pb-w1", "#pb-w2", "#pb-w3", "#pb-w4"].forEach((w, i) => maskOut(w, B(22.5) + i * 0.05));
      maskOut("#pb-sub", B(22.5));
      tl.fromTo("#pb-stage", {{ scale: 1, opacity: 0.22 }}, {{ scale: 0.02, opacity: 0, duration: B(2.4), ease: "expo.in", immediateRender: false }}, B(23.2));
"""
write("problem", css, body, js)

# ================================================================ meet (34-44): dot -> pill -> flood -> lockup
css = """
#mt-dot { position:absolute; left:946px; top:526px; width:28px; height:28px; border-radius:50%; background:#14b8a6; box-shadow:0 0 30px #2dd4bf; }
#mt-pill { position:absolute; left:660px; top:485px; width:600px; height:110px; border-radius:999px; background:#0f766e; display:grid; place-items:center; box-shadow:0 0 60px rgba(45,212,191,.45); }
#mt-pill .mk { font-size:44px; font-weight:650; color:#fff; letter-spacing:-0.02em; }
#mt-flood { position:absolute; left:-90px; top:-500px; width:2100px; height:2100px; border-radius:50%; background:#f4f1ea; }
#mt-lock { position:absolute; left:0; right:0; top:330px; display:flex; justify-content:center; align-items:center; gap:42px; }
#mt-name { font-size:170px; line-height:1; }
#mt-s { top:600px; font-size:50px; font-weight:450; color:#3f3f46; letter-spacing:-0.02em; }
"""
body = f'''    <div id="mt-dot"></div>
    <div id="mt-pill">{masked("mt-pl", "Meet Preclear AI")}</div>
    <div id="mt-flood" data-layout-ignore></div>
    <div id="mt-lock"><div id="mt-mw">{mark(170, "", "box-shadow:0 24px 70px rgba(15,118,110,.4)")}</div><div id="mt-name" class="serif">{masked("mt-nm", 'Preclear <span class="accent">AI</span>')}</div></div>
    <div id="mt-s" class="h">{masked("mt-sb", 'Prior auth admin work, <span class="accent">automated.</span>')}</div>'''
js = """
      tl.fromTo("#mt-dot", { scale: 0, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.2, ease: "back.out(3)" }, 0.02);
      tl.fromTo("#mt-pill", { scaleX: 0.05, scaleY: 0.25, opacity: 0 }, { scaleX: 1, scaleY: 1, opacity: 1, duration: 0.4, ease: "expo.out" }, B(0.45));
      out("#mt-dot", B(0.45) + 0.05, 0.1);
      maskUp("#mt-pl", B(0.65), 0.45);
      out("#mt-pill", B(2.05), 0.05);
      tl.fromTo("#mt-flood", { scale: 0 }, { scale: 1, duration: 0.42, ease: "expo.in" }, B(2) - 0.42);
      tl.fromTo("#mt-mw", { scale: 0.3, opacity: 0, rotation: -20 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.8, ease: "back.out(1.6)" }, B(2.2));
      maskUp("#mt-nm", B(2.6), 0.7);
      maskUp("#mt-sb", B(4), 0.6);
      tl.fromTo("#mt-flood", { opacity: 1 }, { opacity: 0, duration: 1.2, ease: "power1.inOut", immediateRender: false }, B(4.5));
      maskOut("#mt-sb", B(8.4));
      tl.fromTo("#mt-lock", { scale: 1, y: 0, opacity: 1 }, { scale: 0.33, y: -440, opacity: 0, duration: B(1.6), ease: "expo.in", immediateRender: false }, B(8.4));
"""
write("meet", css, body, js)

# ================================================================ chain (44-104): the evidence chain in one panel
PL, PT, PW, PH, HDR = 360, 40, 1200, 1000, 104
VW, VH = PW - 112, PH - HDR
RULES = [("Leg pain", "“Pain goes down the left leg”", False), ("Pain over 6 weeks", "“Since early September”", False),
         ("Exam findings", "“Straight leg raise positive”", False), ("6 weeks of physical therapy", "Chart shows 4 of 6 weeks", True)]
FIELDS = [("Member ID", "NWH-448120"), ("Date of birth", "03/14/1978"), ("Patient", "Maria Alvarez"),
          ("Service", "MRI lumbar spine, 72148"), ("Diagnosis", "Lumbar radiculopathy"), ("Ordering clinic", "Cedar Grove Clinic")]
def chip(k, mono, color, name, what, fs=28):
    return f'<div class="chip"><span class="mono" style="width:48px;height:48px;background:{color};font-size:{fs}px">{mono}</span><b>{name}</b><span class="cs">{what}</span><span class="sp" id="ch-{k}-sp"></span><span class="dn" id="ch-{k}-dn">{check("#fff", 22)}</span></div>'
def doc_row(t):
    return f'<div class="dr">{doc_icon("#0f766e", 30)}<span>{t}</span></div>'
rules_html = "".join(f'<div class="rr{" miss" if m else ""}" id="ch-rr{i}"><span class="ic"><span id="ch-rr{i}-k" style="background:{"#dc2626" if m else "#16a34a"}">{cross("#fff", 22) if m else check("#fff", 24)}</span><span id="ch-rr{i}-k2" style="background:#16a34a">{check("#fff", 24)}</span></span><span class="rt">{r}</span><span class="rq" id="ch-rr{i}-q">{q}</span></div>' for i, (r, q, m) in enumerate(RULES))
fields_html = "".join(f'<div class="fld"><div class="lb">{l}</div><div class="in" id="ch-f{i}"><span id="ch-f{i}-v"></span></div></div>' for i, (l, v) in enumerate(FIELDS))
ITEMS = [  # id, height, html, appear beat, align right
    ("ord", 150, f'<div class="bub"><div class="k">New order from Dr. Lee</div><div class="b1">MRI, lower back · Maria Alvarez, 47</div><div class="k">Northwind Health PPO</div></div>', 1, True),
    ("c-epic", 56, chip("epic", "E", "#c8102e", "Epic", "reading the chart"), 4, False),
    ("k-epic", 196, f'<div class="kc">{doc_row("Visit note · Oct 2")}{doc_row("MRI order · Oct 2")}{doc_row("Cedar Grove PT notes · 4 weeks")}<span class="pill gray">14 notes read</span></div>', 6, False),
    ("c-stedi", 56, chip("stedi", "S", "#18181b", "Stedi", "checking coverage"), 9, False),
    ("k-stedi", 112, '<div class="kc row"><span class="pill green">Coverage active</span><span class="b2">Northwind Health PPO</span><span class="k">Prior auth needed for MRI 72148</span></div>', 11, False),
    ("c-read", 56, chip("read", doc_icon("#fff", 26), "#0f766e", "Chart reader", "checking the insurer's rules"), 14, False),
    ("k-rules", 470, f'<div class="kc"><div class="rh"><b>Northwind MRI rules</b><span class="pill amber" id="ch-cnt">0 of 4 met</span></div>{rules_html}</div>', 15.5, False),
    ("r1", 112, '<div class="reply serif"><span id="ch-r1t"></span></div>', 21, False),
    ("c-fax", 56, chip("fax", FAX, "#64748b", "Fax inbox", "looking for the PT record"), 25, False),
    ("k-fax", 112, f'<div class="kc row"><span class="pdf" data-layout-ignore>PDF</span><span class="b2">Lakeview PT progress note</span><span class="pill green" id="ch-wk">6 of 6 weeks · all 4 rules met</span></div>', 27, False),
    ("k-ok", 130, f'<div class="kc row ap"><span class="av">SK</span><div><div class="b2">Ready to send to Northwind</div><div class="k">Sara Khan reviews · one click</div></div><div id="ch-btn">Approve<div id="ch-btn2">{check("#fff", 30)}Approved</div></div></div>', 30, False),
    ("c-portal", 56, chip("portal", "N", "#1e3a8a", "Insurance portal", "filling the request"), 35, False),
    ("k-portal", 540, f'<div class="kc br"><div class="bb"><i></i><i></i><i></i><span class="url" id="ch-url"></span></div><div class="fm"><div class="grid">{fields_html}</div><div class="ups"><span class="lb2">Documents</span>' + "".join(f'<span class="up" id="ch-up{i}"><span class="pdf sm" data-layout-ignore>PDF</span>{n}</span>' for i, n in enumerate(["Visit note", "PT note", "MRI order"])) + '</div><div id="ch-sub">Submit</div></div></div>', 35.5, False),
    ("k-res", 140, f'<div class="kc row res"><span class="ok">{check("#fff", 46)}</span><div><div class="big">Certified in total</div><div class="k">Reference NWH-7A152161 · Approved</div></div></div>', 48, False),
    ("r2", 112, '<div class="reply serif"><span id="ch-r2t"></span></div>', 50, False),
]
GAP_I = 26
tops, y = {}, 36
for it in ITEMS:
    tops[it[0]] = y
    y += it[1] + GAP_I
H = {it[0]: it[1] for it in ITEMS}
# scroll so the newest item sits above the bottom edge
scroll_ev, cur = [], 0
for iid, h, _, at, _ in ITEMS:
    need = max(0, tops[iid] + h + 44 - VH)
    if iid == "k-portal":
        need = max(0, tops[iid] + h + 30 - VH)
    if need > cur:
        scroll_ev.append((at - 0.15, -cur, -need)); cur = need
    if iid == "k-portal":
        SCROLL_AT_PORTAL = cur
items_html = "\n".join(f'        <div class="it{" rt" if r else ""}" id="ch-{iid}" style="top:{tops[iid]}px;height:{h}px">{html}</div>' for iid, h, html, at, r in ITEMS)
# portal card geometry (card-local): bar 64, form pad 36, grid cols 2 x 493, row pitch 112
PX_COL = lambda i: 36 + (i % 2) * (493 + 30)
PY_ROW = lambda i: 84 + (i // 2) * 112
mk = tops["k-portal"]
FX = [PX_COL(i) + 260 for i in range(6)]
FY = [mk + PY_ROW(i) + 34 + 32 for i in range(6)]
SUBX, SUBY = VW - 36 - 130, mk + 440 + 18
APX, APY = VW - 28 - 150, tops["k-ok"] + 44
# zoom: portal card center in panel-local coords while scrolled
ZOX, ZOY = 56 + VW / 2, HDR + (mk - SCROLL_AT_PORTAL) + H["k-portal"] / 2
ZS = 1.42
ZX, ZY = 960 - (PL + ZOX), 540 - (PT + ZOY)
css = f"""
#ch-cam {{ position:absolute; inset:0; transform-origin:960px 120px; }}
#ch-panel {{ left:{PL}px; top:{PT}px; width:{PW}px; height:{PH}px; border-radius:36px; overflow:hidden; transform-origin:{ZOX}px {ZOY}px; }}
#ch-hd {{ height:{HDR}px; display:flex; align-items:center; gap:18px; padding:0 40px; border-bottom:1.5px solid #efece4; }}
#ch-hd .nm {{ font-size:34px; font-weight:700; letter-spacing:-0.02em; }}
#ch-hd .cl {{ margin-left:auto; font-size:28px; color:#8a8a92; font-weight:550; }}
#ch-live {{ display:flex; gap:10px; align-items:center; border-radius:999px; background:#ccfbf1; color:#0f766e; font-size:28px; font-weight:700; padding:6px 18px; }}
#ch-live i {{ width:12px; height:12px; border-radius:50%; background:#0f766e; display:block; }}
#ch-vp {{ position:absolute; left:56px; right:56px; top:{HDR}px; bottom:0; overflow:hidden; }}
#ch-ct {{ position:absolute; left:0; right:0; top:0; }}
.it {{ position:absolute; left:0; right:0; }}
.it.rt {{ display:flex; justify-content:flex-end; }}
.bub {{ width:780px; background:#f1eee6; border-radius:28px; padding:22px 30px; }}
.bub .b1 {{ font-size:34px; font-weight:700; letter-spacing:-0.02em; margin:4px 0; }}
.k {{ font-size:28px; color:#71717a; font-weight:500; }}
.b2 {{ font-size:30px; font-weight:700; letter-spacing:-0.01em; }}
.chip {{ display:flex; align-items:center; gap:16px; height:56px; font-size:30px; }}
.chip b {{ font-weight:700; }}
.chip .cs {{ color:#8a8a92; font-weight:500; }}
.sp {{ width:34px; height:34px; border-radius:50%; border:4px solid #ccfbf1; border-top-color:#14b8a6; flex:none; }}
.dn {{ width:34px; height:34px; border-radius:50%; background:#16a34a; display:grid; place-items:center; margin-left:-50px; opacity:0; flex:none; }}
.kc {{ position:relative; height:100%; background:#fbfaf7; border:1.5px solid #ebe7dd; border-radius:24px; padding:20px 28px; }}
.kc.row {{ display:flex; align-items:center; gap:22px; padding:0 28px; white-space:nowrap; }}
.dr {{ display:flex; gap:14px; align-items:center; font-size:30px; font-weight:600; height:52px; }}
.pill {{ border-radius:999px; padding:8px 20px; font-size:28px; font-weight:700; white-space:nowrap; }}
.kc > .pill.gray {{ position:absolute; right:24px; top:20px; }}
.gray {{ background:#efece4; color:#52525b; }}
.green {{ background:#dcfce7; color:#15803d; }}
.amber {{ background:#fef3c7; color:#b45309; }}
.rh {{ display:flex; align-items:center; justify-content:space-between; font-size:34px; height:60px; margin-bottom:8px; }}
.rr {{ display:flex; align-items:center; gap:20px; height:94px; border-top:1.5px solid #efece4; padding:0 4px; position:relative; }}
.rr .ic {{ width:44px; height:44px; border-radius:50%; border:3px solid #d4d4d8; position:relative; flex:none; }}
.rr .ic > span {{ position:absolute; inset:-3px; border-radius:50%; display:grid; place-items:center; opacity:0; }}
.rr .rt {{ font-size:30px; font-weight:650; width:430px; flex:none; }}
.rr .rq {{ font-size:28px; color:#0f766e; font-weight:600; opacity:0; white-space:nowrap; }}
.rr.miss .rq {{ color:#b91c1c; }}
.reply {{ font-size:44px; line-height:1.22; color:#18181b; }}
.pdf {{ width:52px; height:62px; border-radius:10px; background:#fee2e2; color:#dc2626; font-weight:800; font-size:18px; display:grid; place-items:center; flex:none; }}
.kc.row > .pill.green {{ margin-left:auto; }}
.av {{ width:66px; height:66px; border-radius:50%; background:#7c3aed; color:#fff; font-size:28px; font-weight:800; display:grid; place-items:center; flex:none; }}
#ch-btn {{ margin-left:auto; position:relative; height:72px; width:220px; border-radius:18px; background:#0f766e; color:#fff; font-size:30px; font-weight:700; display:grid; place-items:center; }}
#ch-btn2 {{ position:absolute; inset:0; border-radius:18px; background:#16a34a; display:flex; gap:10px; align-items:center; justify-content:center; opacity:0; }}
.kc.br {{ padding:0; overflow:hidden; background:#fff; }}
.bb {{ height:64px; background:#f3f1ec; border-bottom:1.5px solid #e7e3d9; display:flex; align-items:center; gap:10px; padding:0 22px; }}
.bb i {{ width:14px; height:14px; border-radius:50%; background:#d9d6cd; display:block; }}
.url {{ margin-left:16px; flex:1; height:42px; border-radius:10px; background:#fff; border:1.5px solid #e7e3d9; font-size:28px; color:#52525b; display:flex; align-items:center; padding:0 16px; white-space:nowrap; overflow:hidden; }}
.fm {{ position:absolute; left:36px; right:36px; top:84px; bottom:0; }}
.grid {{ display:grid; grid-template-columns:493px 493px; gap:18px 30px; }}
.fld .lb {{ font-size:28px; font-weight:600; color:#8a8a92; height:34px; }}
.in {{ height:60px; border:2px solid #e2e0da; border-radius:12px; font-size:28px; font-weight:600; display:flex; align-items:center; padding:0 18px; white-space:nowrap; overflow:hidden; }}
.ups {{ position:absolute; left:0; top:356px; display:flex; gap:14px; align-items:center; }}
.lb2 {{ font-size:28px; font-weight:600; color:#8a8a92; margin-right:6px; }}
.up {{ display:flex; gap:10px; align-items:center; font-size:28px; font-weight:600; border:1.5px solid #e7e3d9; border-radius:12px; padding:6px 14px 6px 8px; opacity:0; }}
.pdf.sm {{ width:34px; height:40px; font-size:12px; border-radius:6px; }}
#ch-sub {{ position:absolute; right:0; top:350px; width:200px; height:64px; border-radius:14px; background:#1e3a8a; color:#fff; font-size:30px; font-weight:700; display:grid; place-items:center; }}
.res {{ background:#f0fdf4; border:3px solid #16a34a; }}
.res .ok {{ width:84px; height:84px; border-radius:50%; background:#16a34a; display:grid; place-items:center; flex:none; }}
.res .big {{ font-size:46px; font-weight:700; letter-spacing:-0.03em; color:#15803d; }}
"""
body = f'''    <div id="ch-cam"><div id="ch-panel" class="card">
      <div id="ch-hd">{mark(56)}<span class="nm">Preclear AI</span><span id="ch-live"><i id="ch-ldot"></i>Working</span><span class="cl">Cedar Grove Clinic</span></div>
      <div id="ch-vp"><div id="ch-ct">
{items_html}
        {cursor("ch-cur", None, "#111")}
        {cursor("ch-ag", "Preclear AI", "#0f766e")}
      </div></div>
    </div></div>'''
R1 = "Three of four rules met. The physical therapy weeks are missing, so I checked the fax inbox."
R2 = "Approved. The MRI is booked for Oct 14, and nobody made a phone call."
js = f"""
      tl.fromTo("#ch-panel", {{ opacity: 0, y: -160, scaleY: 0.2 }}, {{ opacity: 1, y: 0, scaleY: 1, duration: 0.6, ease: "expo.out" }}, 0);
      tl.fromTo("#ch-cam", {{ scale: 1.32 }}, {{ scale: 1, duration: B(9), ease: "power2.inOut" }}, B(6));
      tl.fromTo("#ch-ldot", {{ opacity: 1 }}, {{ keyframes: Array.from({{ length: 58 }}, (_, i) => ({{ opacity: i % 2 ? 1 : 0.25, duration: B(1) }})) }}, B(0.5));
      const ITEMS = {J([[iid, at] for iid, _, _, at, _ in ITEMS])};
      ITEMS.forEach(([k, a]) => appear("#ch-" + k, B(a)));
      const SCROLL = {J(scroll_ev)};
      SCROLL.forEach(([a, y0, y1]) => mv("#ch-ct", 0, y0, 0, y1, B(a), 0.6, "expo.inOut"));
      const CHIPS = {J([["epic", 4, 6], ["stedi", 9, 11], ["read", 14, 15.5], ["fax", 25, 27], ["portal", 35, 47]])};
      CHIPS.forEach(([k, a, d]) => {{
        tl.fromTo("#ch-" + k + "-sp", {{ rotation: 0 }}, {{ rotation: 360 * Math.ceil((B(d) - B(a)) / 0.7), duration: B(d) - B(a), ease: "none" }}, B(a));
        out("#ch-" + k + "-sp", B(d), 0.1);
        checkIn("#ch-" + k + "-dn", B(d));
      }});
      [0, 1, 2].forEach((i) => {{ checkIn("#ch-rr" + i + "-k", B(16.5 + i)); fadeIn("#ch-rr" + i + "-q", B(16.5 + i)); }});
      checkIn("#ch-rr3-k", B(19.5)); fadeIn("#ch-rr3-q", B(19.5));
      tl.fromTo("#ch-rr3", {{ backgroundColor: "rgba(254,242,242,0)" }}, {{ backgroundColor: "rgba(254,242,242,1)", duration: 0.3 }}, B(19.5));
      count("#ch-cnt", 0, 3, B(16.5), B(2) + 0.01, (v) => Math.min(3, Math.floor(v + 1)) + " of 4 met");
      typeIn("#ch-r1t", {J(R1)}, B(21), 1.5);
      // fax finds the record: rules card flips to 4 of 4
      checkIn("#ch-rr3-k2", B(28)); out("#ch-rr3-k", B(28), 0.1);
      tl.fromTo("#ch-rr3", {{ backgroundColor: "rgba(254,242,242,1)" }}, {{ backgroundColor: "rgba(240,253,244,1)", duration: 0.3, immediateRender: false }}, B(28));
      // approve with one click
      tl.fromTo("#ch-cur", {{ opacity: 0, x: {APX + 160}, y: {APY + 220} }}, {{ opacity: 1, x: {APX}, y: {APY}, duration: B(2), ease: "power2.out" }}, B(30.5));
      click("#ch-cur", B(33)); press("#ch-btn", B(33));
      fadeIn("#ch-btn2", B(33) + 0.06, 0.15);
      out("#ch-cur", B(34));
      // zoom into the insurance portal
      tl.fromTo("#ch-panel", {{ scale: 1, x: 0, y: 0 }}, {{ scale: {ZS}, x: {ZX}, y: {ZY}, duration: 0.8, ease: "expo.inOut", immediateRender: false }}, B(36));
      typeIn("#ch-url", "provider.northwind-health.example", B(36), 0.6);
      const C = "#ch-ag";
      tl.fromTo(C, {{ opacity: 0, x: {VW - 120}, y: {mk + 520} }}, {{ opacity: 1, x: {FX[0]}, y: {FY[0]}, duration: B(1.3), ease: "power2.out" }}, B(36.4));
      const F = {J([v for _, v in FIELDS])}, FX = {J(FX)}, FY = {J(FY)};
      F.forEach((v, i) => {{
        const a = B(38 + i);
        if (i > 0) mv(C, FX[i - 1], FY[i - 1], FX[i], FY[i], a - 0.3, 0.26);
        click(C, a - 0.03);
        tl.fromTo("#ch-f" + i, {{ borderColor: "#e2e0da" }}, {{ borderColor: "#14b8a6", duration: 0.1 }}, a);
        typeIn("#ch-f" + i + "-v", v, a + 0.03, 0.38);
        tl.fromTo("#ch-f" + i, {{ borderColor: "#14b8a6" }}, {{ borderColor: "#e2e0da", duration: 0.12, immediateRender: false }}, a + 0.45);
      }});
      mv(C, FX[5], FY[5], 330, {mk + 456}, B(43.6), 0.3);
      [0, 1, 2].forEach((i) => tl.fromTo("#ch-up" + i, {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }}, B(44 + i * 0.6)));
      mv(C, 330, {mk + 456}, {SUBX}, {SUBY}, B(45.6), 0.35);
      click(C, B(46.2)); press("#ch-sub", B(46.2));
      tl.fromTo("#ch-sub", {{ backgroundColor: "#1e3a8a" }}, {{ backgroundColor: "#16a34a", duration: 0.15 }}, B(46.2) + 0.06);
      out(C, B(47));
      tl.fromTo("#ch-panel", {{ scale: {ZS}, x: {ZX}, y: {ZY} }}, {{ scale: 1, x: 0, y: 0, duration: 0.8, ease: "expo.inOut", immediateRender: false }}, B(47));
      typeIn("#ch-r2t", {J(R2)}, B(50), 1.3);
      tl.fromTo("#ch-panel", {{ opacity: 1, y: 0 }}, {{ opacity: 0, y: -1100, duration: 0.7, ease: "expo.in", immediateRender: false }}, B(58.6));
"""
write("chain", css, body, js)

# ================================================================ scale (104-116): tilted wall flips to Approved
PEOPLE = ["Maria Alvarez", "James Okafor", "Priya Raman", "Tom Becker", "Lena Novak", "Omar Haddad", "Grace Kim", "Luis Ortega",
          "Hannah Weiss", "Samir Patel", "Ruth Mensah", "Diego Ramos", "Ana Costa", "Ben Carter", "Mei Lin", "Noah Fischer",
          "Ivy Brooks", "Karim Saleh", "Sofia Rossi", "Daniel Park", "Ella Grant", "Yusuf Ali", "Nora Quinn", "Leo Dubois", "Iris Moreau"]
TESTS = ["MRI, lower back", "CT, chest", "Physical therapy", "MRI, knee", "Sleep study", "CT, head", "MRI, shoulder", "PET scan",
         "Heart ultrasound", "MRI, brain", "Allergy testing", "CT, abdomen"]
INS = ["Northwind Health", "Harbor Health", "Summit Mutual", "Bluewater Care", "Cedar Plan"]
NEED = {9, 17, 21}
SW, SH, SG, SC = 420, 170, 30, 5
def scard(i):
    t = TESTS[(i * 5) % len(TESTS)] if i else TESTS[0]
    ins = INS[(i * 3) % len(INS)] if i else INS[0]
    x, y = (i % SC) * (SW + SG), (i // SC) * (SH + SG)
    fin = '<span class="st s-need">Needs a record</span>' if i in NEED else '<span class="st s-ok">Approved</span>'
    return f'<div class="sc" id="sc-c{i}" style="left:{x}px;top:{y}px"><div class="nm">{PEOPLE[i]}</div><div class="k">{t} · {ins}</div><span class="stw"><span class="st s-run">Checking</span>{fin}</span></div>'
WW, WH = SC * SW + (SC - 1) * SG, 5 * SH + 4 * SG
css = f"""
#sc-t {{ top:60px; font-size:100px; z-index:10; }}
#sc-scrim {{ position:absolute; left:0; right:0; top:0; height:260px; background:linear-gradient(180deg, #f4f1ea 55%, rgba(244,241,234,0)); z-index:5; }}
#sc-stage {{ position:absolute; inset:0; }}
#sc-tilt {{ position:absolute; left:{(1920 - WW)//2}px; top:250px; width:{WW}px; height:{WH}px; transform:perspective(1800px) rotateX(34deg) rotateZ(-7deg); transform-origin:50% 0; }}
#sc-wall {{ position:absolute; inset:0; }}
.sc {{ position:absolute; width:{SW}px; height:{SH}px; background:#fff; border:1.5px solid #e7e3d9; border-radius:22px; padding:22px 26px; box-shadow:0 20px 40px rgba(24,24,27,.08); }}
.sc .nm {{ font-size:32px; font-weight:700; letter-spacing:-0.02em; }}
.sc .k {{ font-size:28px; color:#71717a; white-space:nowrap; overflow:hidden; }}
.stw {{ position:absolute; left:26px; bottom:20px; height:44px; width:300px; }}
.st {{ position:absolute; left:0; top:0; height:44px; padding:0 18px; border-radius:999px; font-size:28px; font-weight:650; display:flex; align-items:center; white-space:nowrap; }}
.s-run {{ background:#f1eee6; color:#8a8a92; }}
.s-ok {{ background:#dcfce7; color:#15803d; opacity:0; }}
.s-need {{ background:#ffedd5; color:#c2410c; opacity:0; }}
#sc-tw {{ position:absolute; left:0; right:0; top:960px; display:flex; justify-content:center; z-index:10; }}
#sc-toast {{ background:#18181b; color:#fff; border-radius:999px; padding:18px 34px; font-size:30px; font-weight:600; display:flex; gap:14px; align-items:center; white-space:nowrap; }}
"""
body = f'''    <div id="sc-stage" data-layout-ignore><div id="sc-tilt" data-layout-ignore><div id="sc-wall" data-layout-ignore>
{chr(10).join("      " + scard(i) for i in range(len(PEOPLE)))}
    </div></div></div>
    <div id="sc-scrim" data-layout-ignore></div>
    <div id="sc-t" class="h serif">{masked("sc-a", "Every order.")} {masked("sc-b", '<span class="accent">Every insurer.</span>')}</div>
    <div id="sc-tw"><div id="sc-toast">{check('#4ade80', 30)}22 approved today · zero phone calls</div></div>'''
js = f"""
      maskUp("#sc-a", 0.1, 0.6); maskUp("#sc-b", B(1), 0.6);
      tl.fromTo("#sc-stage", {{ y: 900 }}, {{ y: 0, duration: 0.8, ease: "expo.out" }}, 0);
      tl.fromTo("#sc-wall", {{ x: 80 }}, {{ x: -120, duration: B(12), ease: "none" }}, 0);
      const N = {len(PEOPLE)}, NEED = {J(sorted(NEED))};
      for (let i = 0; i < N; i++) {{
        const c = "#sc-c" + i, a = B(1.5) + i * 0.11;
        out(c + " .s-run", a, 0.12);
        fadeIn(c + (NEED.includes(i) ? " .s-need" : " .s-ok"), a, 0.18);
        if (!NEED.includes(i)) tl.fromTo(c, {{ borderColor: "#e7e3d9" }}, {{ borderColor: "#86efac", duration: 0.2 }}, a);
      }}
      tl.fromTo("#sc-toast", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.8)" }}, B(6));
      maskOut("#sc-a", B(11)); maskOut("#sc-b", B(11) + 0.05);
      tl.fromTo(["#sc-stage", "#sc-tw"], {{ y: 0 }}, {{ y: -1200, duration: 0.6, ease: "expo.in", immediateRender: false }}, B(11));
"""
write("scale", css, body, js)

# ================================================================ cta (116-end)
css = """
#ct-glow { position:absolute; left:560px; top:-20px; width:800px; height:520px; border-radius:50%; background:rgba(45,212,191,.42); filter:blur(90px); }
#ct-lock { position:absolute; left:0; right:0; top:170px; display:flex; justify-content:center; align-items:center; gap:36px; }
#ct-name { font-size:150px; line-height:1; }
#ct-q { top:420px; font-size:62px; font-weight:500; letter-spacing:-0.03em; }
#ct-btn { position:absolute; left:50%; top:570px; width:460px; height:120px; margin-left:-230px; border-radius:999px; background:#0f766e; color:#fff; font-size:46px; font-weight:700; display:flex; align-items:center; justify-content:center; gap:18px; box-shadow:0 24px 60px rgba(15,118,110,.4); }
#ct-ring { position:absolute; left:50%; top:570px; width:460px; height:120px; margin-left:-230px; border-radius:999px; border:4px solid #14b8a6; opacity:0; }
#ct-chips { position:absolute; left:0; right:0; top:780px; display:flex; justify-content:center; gap:18px; }
#ct-chips span { background:rgba(255,255,255,.85); border:1.5px solid #e7e3d9; border-radius:999px; padding:14px 28px; font-size:28px; font-weight:600; color:#3f3f46; }
"""
body = f'''    <div id="ct-glow" data-layout-ignore></div>
    <div id="ct-lock"><div id="ct-mw">{mark(140, "", "box-shadow:0 20px 60px rgba(15,118,110,.35)")}</div><div id="ct-name" class="serif">{masked("ct-nm", 'Preclear <span class="accent">AI</span>')}</div></div>
    <div id="ct-q" class="h">{masked("ct-qq", "Want to automate your healthcare workflows?")}</div>
    <div id="ct-ring"></div>
    <div id="ct-btn">Book a call{ARROW}</div>
    <div id="ct-chips"><span id="ct-c1">Works with Epic</span><span id="ct-c2">Stedi insurance checks</span><span id="ct-c3">Insurer portals</span><span id="ct-c4">Fax inbox</span></div>
    {cursor("ct-cur", None, "#111")}'''
js = """
      tl.fromTo("#ct-glow", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 1.2, ease: "power2.out" }, 0);
      tl.fromTo("#ct-glow", { scale: 1 }, { scale: 1.12, duration: 4, ease: "sine.inOut", immediateRender: false }, 1.2);
      tl.fromTo("#ct-mw", { scale: 0.3, opacity: 0, rotation: -20 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.8, ease: "back.out(1.6)" }, B(0.3));
      maskUp("#ct-nm", B(1), 0.7);
      maskUp("#ct-qq", B(2.5), 0.6);
      pop("#ct-btn", B(4.5));
      ["#ct-c1", "#ct-c2", "#ct-c3", "#ct-c4"].forEach((c, i) => rise(c, B(5) + i * 0.1, 0.45));
      tl.fromTo("#ct-cur", { opacity: 0, x: 1300, y: 900 }, { opacity: 1, x: 1110, y: 640, duration: B(1.7), ease: "power2.inOut" }, B(5.6));
      click("#ct-cur", B(7.4)); press("#ct-btn", B(7.4));
      tl.fromTo("#ct-ring", { scale: 1, opacity: 0.9 }, { scale: 1.35, opacity: 0, duration: 0.5, ease: "power2.out", immediateRender: false }, B(7.4));
      tl.fromTo("#ct-btn", { backgroundColor: "#0f766e" }, { backgroundColor: "#115e59", duration: 0.15 }, B(7.4));
"""
write("cta", css, body, js)

# ================================================================ root
T = {c: (s, d) for c, s, d in scene_times()}
def at(c, beats):
    return round(T[c][0] + b(beats) + 1 / 30, 3)

SFX = [("op-streak", "whoosh-short", 0.15, 0.3), ("op-a", "click-soft", at("open", 0.6), 0.4), ("op-b", "click-soft", at("open", 4), 0.4)]
for k in range(len(POP_ORDER)):
    c = POP_ORDER[k]
    kind = CARDS[c][0]
    if kind == "deny":
        SFX.append((f"pb-c{c}", "impact-bass-2", at("problem", 0.5 + k * 0.75), 0.32))
    elif kind == "err" and k % 2 == 0:
        SFX.append((f"pb-c{c}", "error", at("problem", 0.5 + k * 0.75), 0.12))
    elif k % 2 == 0:
        SFX.append((f"pb-c{c}", "pop", at("problem", 0.5 + k * 0.75), 0.3))
SFX += [("pb-head", "whoosh-short", at("problem", 13), 0.25),
        ("riser", "riser", round(b(36) - 2.7, 3), 0.2, 0.8, 2.7),
        ("mt-dot", "pop", at("meet", 0), 0.4), ("mt-pill", "whoosh-short", at("meet", 0.45), 0.3),
        ("mt-hit", "impact-bass-1", at("meet", 2), 0.6), ("mt-mark", "sparkle", at("meet", 2.2), 0.35), ("mt-out", "whoosh", at("meet", 8.4), 0.3),
        ("ch-in", "whoosh-short", at("chain", 0), 0.25)]
for iid, _, _, a, _ in ITEMS:
    if iid.startswith("c-"):
        SFX.append((f"ch-{iid}", "click-soft", at("chain", a), 0.45))
    elif iid.startswith("r"):
        SFX.append((f"ch-{iid}", "typing", at("chain", a), 0.22))
    elif iid != "k-res":
        SFX.append((f"ch-{iid}", "pop", at("chain", a), 0.3))
for k, d in [("epic", 6), ("stedi", 11), ("read", 15.5), ("fax", 27)]:
    SFX.append((f"ch-dn-{k}", "ping", at("chain", d) + 0.05, 0.14))
for i in range(3):
    SFX.append((f"ch-rule{i}", "click-soft", at("chain", 16.5 + i), 0.4))
SFX += [("ch-miss", "error", at("chain", 19.5), 0.16), ("ch-all", "chime", at("chain", 28), 0.3),
        ("ch-approve", "click", at("chain", 33), 0.8), ("ch-zin", "whoosh", at("chain", 36), 0.3)]
for i in range(6):
    SFX.append((f"ch-key{i}", "key-press", at("chain", 38 + i), 0.3))
for i in range(3):
    SFX.append((f"ch-up{i}", "pop", at("chain", 44 + i * 0.6), 0.28))
SFX += [("ch-submit", "click", at("chain", 46.2), 0.8), ("ch-zout", "whoosh", at("chain", 47), 0.28),
        ("ch-cert", "notification", at("chain", 48), 0.4), ("ch-out", "whoosh", at("chain", 58.6), 0.3),
        ("sc-in", "whoosh-short", at("scale", 0), 0.25), ("sc-toast", "pop", at("scale", 6), 0.5), ("sc-out", "whoosh", at("scale", 11), 0.3),
        ("ct-mark", "sparkle", at("cta", 0.3), 0.3), ("ct-btn", "pop", at("cta", 4.5), 0.4), ("ct-click", "click", at("cta", 7.4), 0.9)]
for k in range(5):
    SFX.append((f"sc-t{k}", "click-soft", round(at("scale", 1.5) + k * 0.55, 3), 0.25))

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/sfx/{f}.mp3"]).strip())
hosts = "\n".join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{s}" data-duration="{d}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for c, s, d in scene_times())
aud = []
for n, e in enumerate(SFX):
    i, f, s, v = e[:4]
    ms = e[4] if len(e) > 4 else 0
    d = e[5] if len(e) > 5 else round(min(dur(f) - ms, DUR - s), 3)
    aud.append(f'      <audio id="s-{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{s}" data-duration="{d}" data-media-start="{ms}" data-volume="{v}" data-track-index="{4 + n % 8}"></audio>')
INDEX = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #071412; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
      <div id="ground" data-composition-id="ground" data-composition-src="compositions/ground.html" data-start="0" data-duration="{DUR}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
{hosts}
      <audio id="bgm" class="clip" src="assets/bgm/funky.mp3" data-start="0" data-duration="{DUR}" data-media-start="{MEDIA_START}" data-volume="0.34" data-fade-in="0.3" data-fade-out="1.2" data-track-index="3"></audio>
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
print("chain tops", tops, "scroll", scroll_ev, "zoom", ZOX, ZOY, ZX, ZY)
