# Shared pieces for the scene files. Run: python3 tools/build.py
CSS = """
#root { position:absolute; inset:0; font-family: Inter, sans-serif; color:#1c1b19; overflow:hidden; }
.abs { position:absolute; }
.card { position:absolute; background:#fff; border:1.5px solid #e8e7e3; border-radius:28px; box-shadow:0 30px 80px rgba(15,23,42,.10), 0 2px 6px rgba(15,23,42,.04); }
.title { position:absolute; left:0; right:0; text-align:center; font-weight:900; letter-spacing:-0.045em; line-height:1.02; }
.accent { color:#0f766e; }
.muted { color:#86847d; }
.pill { display:inline-flex; align-items:center; gap:14px; border-radius:999px; font-weight:700; }
.ico { display:inline-grid; place-items:center; border-radius:50%; flex:none; }
.word { display:inline-block; }
.cursor { position:absolute; width:84px; height:112px; z-index:50; }
"""
SHIELD = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></svg>'
def mark(size, idv):
    r = int(size*0.26)
    return f'<div id="{idv}" style="width:{size}px;height:{size}px;border-radius:{r}px;background:linear-gradient(135deg,#0f766e,#14b8a6);display:grid;place-items:center;box-shadow:0 20px 60px rgba(15,118,110,.35)">{SHIELD.format(s=int(size*0.56))}</div>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
CROSS = '<svg viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" style="width:{s}px;height:{s}px"><path d="M7 7l10 10M17 7L7 17"/></svg>'
CURSOR = '<svg viewBox="0 0 24 32" style="width:100%;height:100%;filter:drop-shadow(0 6px 10px rgba(0,0,0,.25))"><path d="M2 2 L2 26 L8.5 20 L13 30 L17 28.2 L12.6 18.6 L21 18.6 Z" fill="#111" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg>'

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
      const typeIn = (sel, text, at, dur) => {{
        const el = document.querySelector(sel); const p = {{ n: 0 }};
        tl.fromTo(p, {{ n: 0 }}, {{ n: text.length, duration: dur, ease: "none", onUpdate: () => {{ el.textContent = text.slice(0, Math.round(p.n)); }} }}, at);
      }};
      const count = (sel, from, to, at, dur, fmt) => {{
        const el = document.querySelector(sel); const p = {{ v: from }};
        tl.fromTo(p, {{ v: from }}, {{ v: to, duration: dur, ease: "none", onUpdate: () => {{ el.textContent = fmt(p.v); }} }}, at);
      }};
{js}
      window.__timelines["{cid}"] = tl;
    }})();
  </script>
</template>
"""
