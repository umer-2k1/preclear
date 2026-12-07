from common import *
# ---------- approve (28-33)
css = """
#ap-wrap { position:absolute; inset:0; transform-origin: 960px 760px; }
#ap-title { top:110px; font-size:110px; }
#ap-card { left:410px; top:300px; width:1100px; padding:50px 60px 56px; }
#ap-card .k { font-size:28px; font-weight:700; color:#86847d; letter-spacing:.06em; text-transform:uppercase; }
#ap-card h2 { font-size:58px; font-weight:900; letter-spacing:-0.035em; margin:10px 0 26px; }
.ln2 { display:flex; align-items:center; gap:20px; font-size:34px; font-weight:700; padding:10px 0; }
#ap-btn { position:absolute; left:290px; top:400px; width:520px; height:112px; border-radius:24px; background:#0f766e; color:#fff; font-size:42px; font-weight:900; letter-spacing:-0.02em; display:grid; place-items:center; box-shadow:0 18px 40px rgba(15,118,110,.35); }
#ap-btn2 { position:absolute; inset:0; border-radius:24px; background:#115e59; display:flex; align-items:center; justify-content:center; gap:16px; }
#ap-who { position:absolute; left:1180px; top:742px; background:#fff; border:1.5px solid #e8e7e3; padding:12px 26px 12px 12px; font-size:30px; box-shadow:0 12px 30px rgba(15,23,42,.08); }
#ap-who .av { width:56px; height:56px; border-radius:50%; background:#7c3aed; color:#fff; font-size:24px; } #ap-who .av[data-layout-ignore] { font-weight:900; display:grid; place-items:center; }
#ap-cur { left:1500px; top:960px; }
"""
body = f'''    <div id="ap-wrap">
    <div id="ap-title" class="title">One <span class="accent">human</span> click.</div>
    <div id="ap-card" class="card">
      <div class="k">Ready to send</div>
      <h2>Maria Alvarez · MRI, lower back</h2>
      <div class="ln2"><span class="ico ok" style="width:44px;height:44px;background:#16a34a">{CHECK.format(c="#fff",s=24)}</span>All 4 Northwind rules met</div>
      <div class="ln2"><span class="ico ok" style="width:44px;height:44px;background:#16a34a">{CHECK.format(c="#fff",s=24)}</span>Request and notes ready</div>
      <div style="height:150px"></div>
      <div id="ap-btn">Approve and send<div id="ap-btn2">{CHECK.format(c="#fff",s=40)}Approved</div></div>
    </div>
    <div id="ap-who" class="pill"><span class="av" data-layout-ignore>SK</span>Sara Khan approved</div>
    <div id="ap-cur" class="cursor">{CURSOR}</div>
    </div>'''
js = """
      tl.fromTo("#ap-card", { opacity: 0, y: 70, scale: 0.95 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }, 0);
      tl.fromTo("#ap-title", { opacity: 0, y: 40, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, 0.3);
      tl.fromTo("#ap-cur", { opacity: 0, x: 0, y: 0 }, { opacity: 1, duration: 0.2 }, 0.6);
      tl.fromTo("#ap-cur", { x: 0, y: 0 }, { x: -460, y: -200, duration: 1.2, ease: "power2.inOut", immediateRender: false }, 0.75);
      tl.fromTo("#ap-cur", { scale: 1 }, { keyframes: [{ scale: 0.82, duration: 0.08 }, { scale: 1, duration: 0.18 }] }, 1.98);
      tl.fromTo("#ap-btn", { scale: 1 }, { keyframes: [{ scale: 0.95, duration: 0.08 }, { scale: 1, duration: 0.25, ease: "back.out(3)" }] }, 1.98);
      tl.fromTo("#ap-btn2", { opacity: 0 }, { opacity: 1, duration: 0.15 }, 2.05);
      tl.fromTo("#ap-who", { opacity: 0, x: -30, scale: 0.9 }, { opacity: 1, x: 0, scale: 1, duration: 0.45, ease: "back.out(2)" }, 2.3);
      tl.fromTo("#ap-cur", { opacity: 1 }, { opacity: 0, duration: 0.2, immediateRender: false }, 3.4);
      tl.fromTo("#ap-wrap", { scale: 1, opacity: 1 }, { scale: 14, duration: 0.75, ease: "power3.in" }, 4.2);
      tl.fromTo("#ap-wrap", { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, 4.82);
"""
open("compositions/approve.html","w").write(scene("approve", css, body, js))

# ---------- portal (33-43)
fields = [("f1","Member ID","NWH-448120"),("f2","Patient","Maria Alvarez"),("f3","Test","MRI lumbar spine (72148)"),("f4","Reason","Lumbar radiculopathy (M54.16)")]
fhtml = "\n".join(f'''          <div class="fld"><div class="lb">{l}</div><div id="pt-{k}" class="in"><span id="pt-{k}-v"></span><span id="pt-{k}-c" class="caret"></span></div></div>''' for k,l,v in fields)
css = """
#pt-title { top:70px; font-size:96px; }
#pt-win { left:180px; top:230px; width:1560px; height:800px; overflow:hidden; border-radius:24px; }
#pt-bar { height:80px; background:#f3f2ef; border-bottom:1.5px solid #e8e7e3; display:flex; align-items:center; gap:14px; padding:0 30px; }
#pt-bar .d { width:18px; height:18px; border-radius:50%; background:#dcdad4; }
#pt-url { margin-left:24px; flex:1; height:54px; border-radius:12px; background:#fff; border:1.5px solid #e8e7e3; font-size:28px; color:#5f5d57; display:flex; align-items:center; padding:0 22px; }
#pt-live { background:#fee2e2; color:#dc2626; font-size:28px; padding:10px 22px; }
#pt-live .dt { width:14px; height:14px; border-radius:50%; background:#dc2626; }
#pt-page { padding:40px 70px; position:relative; height:720px; }
#pt-brand { display:flex; align-items:center; gap:18px; font-size:32px; font-weight:900; color:#1e3a8a; letter-spacing:-0.02em; }
#pt-brand .nm { width:50px; height:50px; border-radius:12px; background:#1e3a8a; color:#fff; display:grid; place-items:center; font-size:30px; }
#pt-page h2 { font-size:46px; font-weight:900; letter-spacing:-0.03em; margin:24px 0 26px; }
.grid { display:grid; grid-template-columns:1fr 1fr; gap:26px 40px; }
.fld .lb { font-size:28px; font-weight:700; color:#86847d; margin-bottom:10px; }
.in { height:78px; border:2px solid #e2e0da; border-radius:14px; font-size:34px; font-weight:700; display:flex; align-items:center; padding:0 22px; }
.caret { width:3px; height:40px; background:#0f766e; margin-left:3px; opacity:0; }
#pt-att { margin-top:30px; display:inline-flex; background:#e8f6f4; color:#0f766e; font-size:30px; padding:16px 28px; }
#pt-submit { position:absolute; right:70px; bottom:60px; width:300px; height:90px; border-radius:18px; background:#1e3a8a; color:#fff; font-size:36px; font-weight:900; display:grid; place-items:center; }
#pt-res { position:absolute; left:70px; right:70px; bottom:40px; height:200px; border-radius:22px; background:#f0fdf4; border:3px solid #16a34a; display:flex; align-items:center; gap:34px; padding:0 44px; }
#pt-res .big { font-size:60px; font-weight:900; letter-spacing:-0.035em; color:#15803d; }
#pt-res .ref { font-size:30px; color:#5f5d57; font-weight:700; margin-top:6px; }
#pt-cur { left:1500px; top:700px; width:64px; height:86px; }
#pt-agent { left:250px; top:972px; background:#0f766e; color:#fff; font-size:28px; padding:12px 26px; z-index:5; }
#pt-flood { position:absolute; left:1450px; top:880px; width:200px; height:200px; margin:-100px 0 0 -100px; border-radius:50%; background:#0f766e; }
"""
body = f'''    <div id="pt-title" class="title">Filled in for you. <span class="accent">Live.</span></div>
    <div id="pt-win" class="card">
      <div id="pt-bar"><span class="d"></span><span class="d"></span><span class="d"></span><div id="pt-url">provider.northwind-health.example / prior-auth / new</div><span id="pt-live" class="pill"><span id="pt-ldot" class="dt"></span>Live</span></div>
      <div id="pt-page">
        <div id="pt-brand"><span class="nm">N</span>Northwind Health · Provider website</div>
        <h2>New prior authorization request</h2>
        <div class="grid">
{fhtml}
        </div>
        <div id="pt-att" class="pill">{CHECK.format(c="#0f766e",s=30)}Doctor's notes attached, 3 quotes</div>
        <div id="pt-submit">Submit</div>
        <div id="pt-res"><span class="ico" style="width:110px;height:110px;background:#16a34a">{CHECK.format(c="#fff",s=64)}</span><div><div class="big">Certified in total</div><div class="ref">Reference NWH-7A152161 · Approved by Northwind</div></div></div>
        <div id="pt-cur" class="cursor">{CURSOR}</div>
      </div>
    </div>
    <div id="pt-agent" class="pill abs">Preclear is typing</div>
    <div id="pt-flood"></div>'''
vals = {k:v for k,l,v in fields}
js = """
      tl.fromTo("#pt-win", { opacity: 0, scale: 1.25, filter: "blur(16px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 0);
      tl.fromTo("#pt-title", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, 0.4);
      tl.fromTo("#pt-agent", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 1.2);
      tl.fromTo("#pt-ldot", { opacity: 1 }, { keyframes: Array.from({ length: 18 }, (_, i) => ({ opacity: i % 2 ? 1 : 0.2, duration: 0.5 })) }, 0.5);
      const F = __F__;
      ["f1","f2","f3","f4"].forEach((k, i) => {
        const at = 1.5 + i * 1.3;
        tl.fromTo("#pt-" + k, { borderColor: "#e2e0da", boxShadow: "0 0 0 0px rgba(20,184,166,0)" }, { borderColor: "#14b8a6", boxShadow: "0 0 0 6px rgba(20,184,166,.18)", duration: 0.15 }, at - 0.1);
        tl.fromTo("#pt-" + k + "-c", { opacity: 0 }, { opacity: 1, duration: 0.05 }, at - 0.1);
        typeIn("#pt-" + k + "-v", F[k], at, 1.0);
        tl.fromTo("#pt-" + k, { borderColor: "#14b8a6", boxShadow: "0 0 0 6px rgba(20,184,166,.18)" }, { borderColor: "#e2e0da", boxShadow: "0 0 0 0px rgba(20,184,166,0)", duration: 0.15, immediateRender: false }, at + 1.15);
        tl.fromTo("#pt-" + k + "-c", { opacity: 1 }, { opacity: 0, duration: 0.05, immediateRender: false }, at + 1.15);
      });
      tl.fromTo("#pt-att", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.2)" }, 5.6);
      tl.fromTo("#pt-cur", { opacity: 0, x: -500, y: -260 }, { opacity: 1, x: -40, y: -60, duration: 0.8, ease: "power2.inOut" }, 6.0);
      tl.fromTo("#pt-cur", { scale: 1 }, { keyframes: [{ scale: 0.8, duration: 0.08 }, { scale: 1, duration: 0.18 }] }, 6.8);
      tl.fromTo("#pt-submit", { scale: 1 }, { keyframes: [{ scale: 0.94, duration: 0.08 }, { scale: 1, duration: 0.2 }] }, 6.8);
      tl.fromTo(["#pt-cur", "#pt-submit"], { opacity: 1 }, { opacity: 0, duration: 0.2, immediateRender: false }, 7.2);
      tl.fromTo(["#pt-agent", "#pt-att"], { opacity: 1 }, { opacity: 0, duration: 0.2, immediateRender: false }, 7.25);
      tl.fromTo("#pt-res", { opacity: 0, y: 80, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }, 7.5);
      tl.fromTo("#pt-flood", { scale: 0 }, { scale: 24, duration: 0.55, ease: "power3.in" }, 9.45);
""".replace("__F__", repr(vals).replace("'", '"'))
open("compositions/portal.html","w").write(scene("portal", css, body, js))

# ---------- booked (43-50)
css = """
#bk-wrap { position:absolute; inset:0; }
#bk-teal { position:absolute; inset:0; background:#0f766e; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:40px; }
#bk-circle { width:300px; height:300px; border-radius:50%; background:#fff; display:grid; place-items:center; }
#bk-ap { font-size:170px; font-weight:900; letter-spacing:-0.05em; color:#fff; line-height:1; }
#bk-title { top:110px; font-size:110px; }
#bk-table { left:210px; top:300px; width:1500px; padding:20px 0; }
.tr { display:grid; grid-template-columns:1.1fr 1fr 1fr 1.05fr; align-items:center; padding:26px 50px; font-size:34px; font-weight:700; }
.th { font-size:28px; color:#86847d; text-transform:uppercase; letter-spacing:.06em; border-bottom:1.5px solid #e8e7e3; padding-top:16px; padding-bottom:20px; }
.dim { color:#b9b7b0; }
#bk-main { background:#f6fbfa; border-top:1.5px solid #e8e7e3; border-bottom:1.5px solid #e8e7e3; }
.st { position:relative; height:60px; }
.st > span { position:absolute; left:0; top:0; height:60px; padding:0 26px; border-radius:999px; font-size:30px; white-space:nowrap; }
#bk-s1 { background:#fef3c7; color:#b45309; }
#bk-s2 { background:#dcfce7; color:#15803d; }
#bk-s3 { background:#0f766e; color:#fff; }
#bk-cal { left:1110px; top:740px; width:600px; padding:30px 36px; display:flex; gap:30px; align-items:center; }
#bk-cal .day { width:120px; border-radius:18px; overflow:hidden; text-align:center; border:2px solid #e8e7e3; flex:none; }
#bk-cal .day .m { background:#dc2626; color:#fff; font-size:28px; font-weight:900; padding:6px 0; }
#bk-cal .day .n { font-size:58px; font-weight:900; padding:6px 0 8px; }
#bk-cal .t { font-size:40px; font-weight:900; letter-spacing:-0.03em; }
#bk-cal .s { font-size:28px; color:#86847d; margin-top:4px; }
"""
st = lambda: f'''<div class="st"><span id="bk-s1" class="pill">Waiting on insurer</span><span id="bk-s2" class="pill">{CHECK.format(c="#15803d",s=30)}Approved</span><span id="bk-s3" class="pill">{CHECK.format(c="#fff",s=30)}MRI booked</span></div>'''
body = f'''    <div id="bk-wrap">
    <div id="bk-title" class="title">From order to <span class="accent">booked</span> MRI.</div>
    <div id="bk-table" class="card">
      <div class="tr th"><span>Patient</span><span>Test</span><span>Insurer</span><span>Status</span></div>
      <div class="tr dim"><span>James Okafor</span><span>CT, chest</span><span>Northwind</span><span>Booked</span></div>
      <div id="bk-main" class="tr"><span>Maria Alvarez</span><span>MRI, lower back</span><span>Northwind</span>{st()}</div>
      <div class="tr dim"><span>Priya Raman</span><span>Physical therapy</span><span>Harbor Health</span><span>Approved</span></div>
    </div>
    <div id="bk-cal" class="card"><div class="day"><div class="m">DEC</div><div class="n">10</div></div><div><div class="t">Thu, 9:00 AM</div><div class="s">MRI, lower back · Radiology</div></div></div>
    </div>
    <div id="bk-teal"><div id="bk-circle"><svg viewBox="0 0 24 24" fill="none" stroke="#0f766e" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="width:170px;height:170px"><path id="bk-tick" d="M5 12.5l4.5 4.5L19 7.5"/></svg></div><div id="bk-ap">Approved.</div></div>'''
js = """
      tl.fromTo("#bk-circle", { scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: "expo.out" }, 0.2);
      tl.fromTo("#bk-tick", { strokeDasharray: 30, strokeDashoffset: 30 }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, 0.5);
      tl.fromTo("#bk-ap", { opacity: 0, y: 40, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, 0.6);
      tl.fromTo("#bk-teal", { yPercent: 0 }, { yPercent: -100, duration: 0.5, ease: "power3.in" }, 1.6);
      tl.fromTo("#bk-table", { opacity: 0, y: 120 }, { opacity: 1, y: 0, duration: 0.7, ease: "expo.out" }, 1.8);
      tl.fromTo("#bk-title", { opacity: 0, y: 40, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, 2.3);
      tl.fromTo("#bk-s2", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }, 3.0);
      tl.fromTo("#bk-s1", { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, 3.0);
      tl.fromTo("#bk-s3", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }, 4.5);
      tl.fromTo("#bk-s2", { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, 4.5);
      tl.fromTo("#bk-main", { backgroundColor: "#f6fbfa" }, { keyframes: [{ backgroundColor: "#ccfbf1", duration: 0.15 }, { backgroundColor: "#f6fbfa", duration: 0.6 }] }, 4.5);
      tl.fromTo("#bk-cal", { opacity: 0, y: 60, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)" }, 5.0);
      tl.fromTo("#bk-wrap", { x: 0, opacity: 1, filter: "blur(0px)" }, { x: -500, opacity: 0, filter: "blur(18px)", duration: 0.3, ease: "power3.in" }, 6.7);
"""
open("compositions/booked.html","w").write(scene("booked", css, body, js))

# ---------- claim (50-55)
css = """
#cl-stack { position:absolute; left:0; right:0; top:170px; text-align:center; }
.vb { display:block; font-size:170px; font-weight:900; letter-spacing:-0.05em; line-height:1.0; }
#cl-final { top:430px; font-size:170px; }
"""
body = '''    <div id="cl-stack"><span id="cl-v1" class="vb">Check.</span><span id="cl-v2" class="vb">Gather.</span><span id="cl-v3" class="vb">Submit.</span><span id="cl-v4" class="vb accent">Book.</span></div>
    <div id="cl-final" class="title">Prior auth, <span class="accent">cleared.</span></div>'''
js = """
      ["v1","v2","v3","v4"].forEach((k, i) => {
        tl.fromTo("#cl-" + k, { opacity: 0, x: 160, filter: "blur(14px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, i * 0.5);
        if (i < 3) tl.fromTo("#cl-" + k, { color: "#1c1b19" }, { color: "#c9c7c0", duration: 0.2, immediateRender: false }, 0.5 + i * 0.5);
      });
      tl.fromTo("#cl-stack", { opacity: 1, scale: 1, filter: "blur(0px)" }, { opacity: 0, scale: 0.9, filter: "blur(20px)", duration: 0.3, ease: "power3.in" }, 2.7);
      tl.fromTo("#cl-final", { opacity: 0, scale: 1.15, filter: "blur(20px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, 3.0);
      tl.fromTo("#cl-final", { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(18px)", duration: 0.3, ease: "power3.in", immediateRender: false }, 4.7);
"""
open("compositions/claim.html","w").write(scene("claim", css, body, js))

# ---------- endcard (55-60)
css = """
#en-lock { position:absolute; left:0; right:0; top:330px; display:flex; align-items:center; justify-content:center; gap:44px; }
#en-name { font-size:190px; font-weight:900; letter-spacing:-0.05em; line-height:1; }
#en-tag { top:580px; font-size:60px; font-weight:700; letter-spacing:-0.025em; color:#5f5d57; }
#en-chips { position:absolute; left:0; right:0; top:730px; display:flex; justify-content:center; gap:20px; }
#en-chips .pill { background:#fff; border:1.5px solid #e8e7e3; padding:16px 30px; font-size:30px; color:#3f3e3a; }
"""
body = f'''    <div id="en-lock"><div id="en-mw">{mark(200,"en-mark")}</div><div id="en-name">Preclear</div></div>
    <div id="en-tag" class="title">Prior auth on <span class="accent">autopilot.</span></div>
    <div id="en-chips"><span id="en-c1" class="pill">Works with Epic</span><span id="en-c2" class="pill">Insurance checks</span><span id="en-c3" class="pill">Insurer websites</span></div>'''
js = """
      tl.fromTo("#en-mw", { scale: 0.5, opacity: 0, rotation: -10 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.7, ease: "expo.out" }, 0.5);
      tl.fromTo("#en-name", { opacity: 0, x: -40, filter: "blur(14px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }, 0.65);
      tl.fromTo("#en-tag", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, 1.3);
      ["c1","c2","c3"].forEach((k, i) => tl.fromTo("#en-" + k, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 2.0 + i * 0.15));
"""
open("compositions/endcard.html","w").write(scene("endcard", css, body, js))
