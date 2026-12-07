from common import *
chips = [
 ("ph","On hold with the insurer","47:12","#86847d", -30, 120, -3),
 ("fx","Fax sent","11 pages","#86847d", 60, 250, 2),
 ("pt","Insurer website sign-in","4 of 6","#86847d", -10, 380, -1.5),
 ("fm","Which form? Version 3 or 4?","","#86847d", 80, 510, 2.5),
 ("ms","Missing: physical therapy notes","","#dc2626", 0, 640, -2),
 ("rs","Send it again by Friday","","#86847d", 70, 770, 1.5),
]
chip_html = "\n".join(f'''    <div id="old-{k}" class="card chip" style="left:{1000+x}px;top:{y}px;transform:rotate({r}deg)"><span class="dot" style="background:{c}"></span><span>{t}</span>{f'<b id="old-{k}-v" style="color:{c}">{v}</b>' if v else ''}</div>''' for k,t,v,c,x,y,r in chips)
css = """
#old-bg { position:absolute; inset:0; background:#ecebe7; }
#old-order { left:560px; top:250px; width:800px; padding:56px 60px; }
#old-order .lab { font-size:32px; font-weight:700; color:#86847d; letter-spacing:.06em; text-transform:uppercase; }
#old-order h2 { font-size:76px; font-weight:900; letter-spacing:-0.04em; margin:16px 0 8px; }
#old-order .who { font-size:34px; color:#5f5d57; }
#old-sigrow { margin-top:44px; display:flex; align-items:flex-end; justify-content:space-between; border-top:2px dashed #e8e7e3; padding-top:26px; }
#old-signed { background:#dcfce7; color:#15803d; font-size:34px; padding:12px 26px; }
.chip { display:flex; align-items:center; gap:20px; padding:26px 34px; font-size:36px; font-weight:700; white-space:nowrap; border-radius:22px; }
.chip b { margin-left:auto; padding-left:24px; font-variant-numeric:tabular-nums; }
.chip .dot { width:18px; height:18px; border-radius:50%; flex:none; }
#old-stamp { left:1010px; top:380px; padding:18px 48px; border:10px solid #dc2626; color:#dc2626; border-radius:22px; font-size:150px; font-weight:900; letter-spacing:.04em; background:rgba(255,255,255,.55); }
#old-title { top:400px; font-size:150px; }
#old-title .red { color:#dc2626; }
#old-flash { position:absolute; inset:0; background:#fff; opacity:0; }
"""
body = f'''    <div id="old-bg"></div>
    <div id="old-stage" class="abs" style="inset:0">
    <div id="old-order" class="card">
      <div class="lab">New order</div>
      <h2>MRI, lower back</h2>
      <div class="who">Maria Alvarez, 47 · Northwind Health</div>
      <div id="old-sigrow">
        <svg viewBox="0 0 340 90" style="width:340px;height:90px"><path id="old-sig" d="M8 62 C 30 10, 52 10, 50 58 S 80 80, 96 40 S 128 18, 132 56 C 140 70, 160 30, 178 44 S 214 70, 236 36 C 248 22, 262 70, 290 48 L 330 40" fill="none" stroke="#1c1b19" stroke-width="5" stroke-linecap="round"/></svg>
        <span id="old-signed" class="pill">Signed</span>
      </div>
    </div>
{chip_html}
    <div id="old-stamp" class="abs" data-layout-allow-overlap>DENIED</div>
    </div>
    <div id="old-title" class="title"><span class="word" id="old-t1">One MRI.</span><br><span class="word red" id="old-t2">Weeks</span> <span class="word" id="old-t3">of paperwork.</span></div>
    <div id="old-flash"></div>'''
js = """
      tl.fromTo("#old-order", { y: 30, scale: 0.97 }, { y: 0, scale: 1, duration: 0.45, ease: "expo.out" }, 0);
      tl.fromTo("#old-sig", { strokeDasharray: 700, strokeDashoffset: 700 }, { strokeDashoffset: 0, duration: 0.55, ease: "power2.out" }, 0.1);
      tl.fromTo("#old-signed", { scale: 0.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.2)" }, 1.0);
      tl.fromTo("#old-order", { x: 0, scale: 1 }, { x: -420, scale: 0.86, duration: 0.5, ease: "power2.inOut", immediateRender: false }, 1.5);
      ["ph","fx","pt","fm","ms","rs"].forEach((k, i) => {
        tl.fromTo("#old-" + k, { opacity: 0, y: 40, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "expo.out" }, 2.0 + i * 0.5);
      });
      count("#old-ph-v", 47 * 60 + 12, 47 * 60 + 18, 2.0, 4, (v) => { v = Math.floor(v); return Math.floor(v / 60) + ":" + String(v % 60).padStart(2, "0"); });
      tl.fromTo("#old-stamp", { opacity: 0, scale: 1.8, rotation: -14 }, { opacity: 1, scale: 1, rotation: -9, duration: 0.3, ease: "power4.in" }, 5.2);
      tl.fromTo("#old-stage", { x: 0 }, { keyframes: [{ x: -14, duration: 0.04 }, { x: 10, duration: 0.05 }, { x: -5, duration: 0.05 }, { x: 0, duration: 0.06 }] }, 5.5);
      tl.fromTo("#old-stage", { filter: "blur(0px)", opacity: 1 }, { filter: "blur(14px)", opacity: 0.18, duration: 0.5, ease: "power2.out", immediateRender: false }, 6.0);
      tl.fromTo("#old-t1", { opacity: 0, y: 50, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, 6.0);
      tl.fromTo(["#old-t2", "#old-t3"], { opacity: 0, y: 50, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out", stagger: 0.25 }, 6.5);
      tl.fromTo("#old-title", { scale: 1 }, { scale: 1.06, duration: 1.2, ease: "power2.in" }, 6.8);
      tl.fromTo("#old-flash", { opacity: 0 }, { opacity: 1, duration: 0.15, ease: "power2.in" }, 7.85);
"""
open("compositions/old.html","w").write(scene("old", css, body, js))
