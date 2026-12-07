from common import *
# ---------- intro (8-12)
css = """
#in-flash { position:absolute; inset:0; background:#fff; }
#in-markwrap { position:absolute; left:50%; top:250px; margin-left:-120px; }
#in-ring { position:absolute; left:50%; top:250px; width:240px; height:240px; margin-left:-120px; border-radius:62px; border:4px solid #14b8a6; }
#in-intro { top:540px; font-size:52px; font-weight:700; letter-spacing:-0.02em; color:#86847d; }
#in-name { top:610px; font-size:190px; }
#in-sub { top:830px; font-size:52px; font-weight:700; letter-spacing:-0.02em; }
"""
body = f'''    <div id="in-ring"></div>
    <div id="in-markwrap">{mark(240,"in-mark")}</div>
    <div id="in-intro" class="title">Introducing</div>
    <div id="in-name" class="title">Preclear</div>
    <div id="in-sub" class="title">The prior auth <span class="accent">agent</span> for clinics.</div>
    <div id="in-flash"></div>'''
js = """
      tl.fromTo("#in-flash", { opacity: 1 }, { opacity: 0, duration: 0.6, ease: "power2.out" }, 0);
      tl.fromTo("#in-markwrap", { scale: 0.5, opacity: 0, rotation: -12 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.7, ease: "expo.out" }, 0.05);
      tl.fromTo("#in-ring", { scale: 1, opacity: 0.9 }, { scale: 1.9, opacity: 0, duration: 1.0, ease: "power2.out" }, 0.3);
      tl.fromTo("#in-intro", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, 0.5);
      tl.fromTo("#in-name", { opacity: 0, y: 60, filter: "blur(16px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.8, ease: "expo.out" }, 1.0);
      tl.fromTo("#in-sub", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, 2.0);
      tl.fromTo(["#in-markwrap", "#in-intro", "#in-name", "#in-sub"], { opacity: 1, filter: "blur(0px)", scale: 1 }, { opacity: 0, filter: "blur(20px)", scale: 1.04, duration: 0.3, ease: "power3.in", immediateRender: false }, 3.7);
"""
open("compositions/intro.html","w").write(scene("intro", css, body, js))

# ---------- agent (12-22)
rows = [("r1","Order picked up from Epic"),("r2","Insurance checked: Northwind, active"),("r3","Chart read: every fact quoted"),("r4","Compared with Northwind's MRI rules")]
row_html = "\n".join(f'''        <div id="ag-{k}" class="row"><span id="ag-{k}-i" class="ico ring"><span id="ag-{k}-c" class="ico ok">{CHECK.format(c="#fff",s=30)}</span></span><span id="ag-{k}-t">{t}</span></div>''' for k,t in rows)
rules = [("u1","Back pain going down the leg","Note, Oct 2"),("u2","Pain for more than 6 weeks","Note, Sep 4"),("u3","Exam findings written down","Note, Oct 2")]
rule_html = "\n".join(f'''        <div id="ag-{k}" class="rule"><span class="ico ok">{CHECK.format(c="#fff",s=26)}</span><div><div>{t}</div><div class="src">{s}</div></div></div>''' for k,t,s in rules)
AGENT_CSS = """
#ag-card { left:340px; top:300px; width:1240px; padding:48px 56px; }
.hdr { display:flex; align-items:center; gap:26px; padding-bottom:30px; border-bottom:1.5px solid #e8e7e3; margin-bottom:18px; }
.avatar { width:84px; height:84px; border-radius:50%; background:#ede9fe; color:#6d28d9; font-size:34px; font-weight:900; display:grid; place-items:center; }
.hdr .nm { font-size:44px; font-weight:900; letter-spacing:-0.03em; }
.hdr .sb { font-size:36px; color:#86847d; margin-top:4px; }
#ag-live { margin-left:auto; background:#e8f6f4; color:#0f766e; font-size:34px; padding:14px 26px; }
#ag-live .d { width:14px; height:14px; border-radius:50%; background:#14b8a6; }
.row { display:flex; align-items:center; gap:28px; padding:20px 0; font-size:38px; font-weight:700; letter-spacing:-0.015em; }
.ring { width:56px; height:56px; border:3.5px solid #d6d4ce; position:relative; }
.ok { width:56px; height:56px; background:#16a34a; position:absolute; inset:-3.5px; }
#ag-rules { left:1090px; top:300px; width:730px; padding:44px 48px; }
#ag-rules h3 { font-size:40px; font-weight:900; letter-spacing:-0.03em; display:flex; justify-content:space-between; align-items:center; margin-bottom:22px; }
#ag-count { font-size:30px; padding:10px 22px; background:#fef3c7; color:#b45309; border-radius:999px; }
.rule { display:flex; gap:24px; align-items:flex-start; padding:18px 0; font-size:32px; font-weight:700; border-top:1.5px solid #f0efeb; }
.rule .ok { position:relative; inset:auto; width:48px; height:48px; }
.rule .bad { width:48px; height:48px; background:#dc2626; }
.rule .src { font-size:28px; color:#86847d; font-weight:400; margin-top:4px; }
#ag-u4 { background:#fef2f2; margin:6px -24px 0; padding:18px 24px; border-radius:18px; border-top:none; }
#ag-u4 .src { color:#b91c1c; font-weight:700; }
"""
def rules_card(prefix):
    return f'''    <div id="{prefix}-rules" class="card">
      <h3>Northwind MRI rules <span id="{prefix}-count">3 of 4 met</span></h3>
'''
css = AGENT_CSS + """
#ag-title { top:110px; font-size:110px; }
"""
body = f'''    <div id="ag-title" class="title"><span class="accent">Caught</span> before it's sent.</div>
    <div id="ag-card" class="card">
      <div class="hdr"><div class="avatar" data-layout-ignore>MA</div><div><div class="nm">Maria Alvarez</div><div class="sb">MRI, lower back · Northwind Health</div></div><span id="ag-live" class="pill"><span id="ag-dot" class="d"></span>Agents working</span></div>
{row_html}
    </div>
    <div id="ag-rules" class="card">
      <h3>Northwind MRI rules <span id="ag-count">3 of 4 met</span></h3>
{rule_html}
        <div id="ag-u4" class="rule"><span class="ico bad">{CROSS.format(c="#fff",s=26)}</span><div><div>6 weeks of physical therapy</div><div class="src">Chart shows only 4 weeks</div></div></div>
    </div>'''
js = """
      tl.fromTo("#ag-card", { opacity: 0, y: 80, scale: 0.94, filter: "blur(18px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }, 0);
      tl.fromTo("#ag-dot", { opacity: 1 }, { keyframes: [{ opacity: 0.25, duration: 0.5 }, { opacity: 1, duration: 0.5 }, { opacity: 0.25, duration: 0.5 }, { opacity: 1, duration: 0.5 }, { opacity: 0.25, duration: 0.5 }, { opacity: 1, duration: 0.5 }, { opacity: 0.25, duration: 0.5 }, { opacity: 1, duration: 0.5 }, { opacity: 0.25, duration: 0.5 }, { opacity: 1, duration: 0.5 }, { opacity: 0.25, duration: 0.5 }, { opacity: 1, duration: 0.5 }] }, 0.5);
      ["r1","r2","r3","r4"].forEach((k, i) => {
        const at = 0.5 + i * 1.5;
        tl.fromTo("#ag-" + k, { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.45, ease: "expo.out" }, at);
        tl.fromTo("#ag-" + k + "-t", { color: "#a8a6a0" }, { color: "#1c1b19", duration: 0.2, immediateRender: true }, at + 1.0);
        tl.fromTo("#ag-" + k + "-i", { rotation: 0 }, { rotation: 360, duration: 1.0, ease: "none" }, at);
        tl.fromTo("#ag-" + k + "-c", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2.5)" }, at + 1.0);
      });
      tl.fromTo("#ag-card", { x: 0, scale: 1 }, { x: -380, scale: 0.78, duration: 0.6, ease: "power2.inOut", immediateRender: false }, 6.2);
      tl.fromTo("#ag-rules", { opacity: 0, x: 140 }, { opacity: 1, x: 0, duration: 0.6, ease: "expo.out" }, 6.3);
      ["u1","u2","u3"].forEach((k, i) => tl.fromTo("#ag-" + k, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, 6.5 + i * 0.3));
      tl.fromTo("#ag-u4", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }, 7.5);
      tl.fromTo("#ag-count", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 7.5);
      tl.fromTo("#ag-title", { opacity: 0, y: 40, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, 8.0);
      tl.fromTo(["#ag-card", "#ag-title"], { opacity: 1, x: (i) => (i === 0 ? -380 : 0) }, { opacity: 0, x: (i) => (i === 0 ? -1000 : 0), duration: 0.35, ease: "power3.in", immediateRender: false }, 9.65);
"""
open("compositions/agent.html","w").write(scene("agent", css, body, js))

# ---------- record (22-28)
css = AGENT_CSS + """
#rc-rules { left:1090px; top:300px; width:730px; padding:44px 48px; }
#rc-rules h3 { font-size:40px; font-weight:900; letter-spacing:-0.03em; display:flex; justify-content:space-between; align-items:center; margin-bottom:22px; }
#rc-count { font-size:30px; padding:10px 22px; background:#fef3c7; color:#b45309; border-radius:999px; position:relative; }
#rc-count2 { position:absolute; inset:0; padding:10px 22px; background:#dcfce7; color:#15803d; border-radius:999px; white-space:nowrap; }
#rc-u4 { margin:6px -24px 0; padding:18px 24px; border-radius:18px; border-top:none; position:relative; }
#rc-u4bg { position:absolute; inset:0; border-radius:18px; background:#fef2f2; }
#rc-u4ok { position:absolute; inset:0; border-radius:18px; background:#f0fdf4; border:3px solid #16a34a; }
#rc-u4 .icons { position:relative; width:48px; height:48px; flex:none; }
#rc-u4 .icons > span { position:absolute; inset:0; }
#rc-u4 .txt { position:relative; }
#rc-src1 { color:#b91c1c; font-weight:700; }
#rc-src2 { color:#15803d; font-weight:700; position:absolute; left:0; top:42px; white-space:nowrap; }
#rc-doc { left:160px; top:300px; width:600px; height:560px; padding:44px 46px; border-radius:20px; }
#rc-doc .k { font-size:30px; font-weight:700; color:#0f766e; letter-spacing:.05em; text-transform:uppercase; }
#rc-doc h4 { font-size:44px; font-weight:900; letter-spacing:-0.03em; margin:12px 0 26px; line-height:1.05; }
#rc-doc .ln { height:14px; border-radius:7px; background:#eeede9; margin:16px 0; }
#rc-doc .hl { font-size:32px; font-weight:700; background:#fef9c3; padding:8px 14px; border-radius:10px; display:inline-block; margin:10px 0; }
#rc-title { top:110px; font-size:110px; }
"""
body = f'''    <div id="rc-title" class="title">One note. All four <span class="accent">met.</span></div>
    <div id="rc-rules" class="card">
      <h3>Northwind MRI rules <span id="rc-count">3 of 4 met<span id="rc-count2">4 of 4 met</span></span></h3>
{rule_html.replace('ag-u','rc-u')}
      <div id="rc-u4" class="rule"><div id="rc-u4bg"></div><div id="rc-u4ok"></div>
        <div class="icons"><span class="ico bad">{CROSS.format(c="#fff",s=26)}</span><span id="rc-okic" class="ico ok" style="position:absolute;inset:0">{CHECK.format(c="#fff",s=26)}</span></div>
        <div class="txt"><div>6 weeks of physical therapy</div><div id="rc-src1" class="src">Chart shows only 4 weeks</div><div id="rc-src2" class="src">6 weeks, Lakeview note, Oct 16</div></div>
      </div>
    </div>
    <div id="rc-doc" class="card" data-layout-ignore>
      <div class="k">Outside record</div>
      <h4>Lakeview Physical Therapy progress note</h4>
      <div class="ln" style="width:92%"></div><div class="ln" style="width:78%"></div>
      <div class="hl">Weeks 5 and 6 completed</div>
      <div class="ln" style="width:85%"></div>
      <div class="hl">Total: 6 weeks of therapy</div>
      <div class="ln" style="width:60%"></div>
    </div>'''
js = """
      tl.fromTo("#rc-rules", { x: 0 }, { x: -200, duration: 0.8, ease: "power2.inOut" }, 0.1);
      tl.fromTo("#rc-doc", { x: -900, y: 120, rotation: -14, opacity: 1 }, { x: 0, y: 0, rotation: -4, duration: 0.8, ease: "expo.out" }, 0.0);
      tl.fromTo("#rc-doc", { x: 0, y: 0, scale: 1, rotation: -4 }, { x: 800, y: 250, scale: 0.18, rotation: 6, duration: 0.4, ease: "power3.in", immediateRender: false }, 2.12);
      tl.fromTo("#rc-doc", { opacity: 1 }, { opacity: 0, duration: 0.12, immediateRender: false }, 2.5);
      tl.fromTo("#rc-u4", { scale: 1 }, { keyframes: [{ scale: 1.06, duration: 0.12 }, { scale: 1, duration: 0.3, ease: "back.out(3)" }] }, 2.5);
      tl.fromTo("#rc-u4ok", { opacity: 0 }, { opacity: 1, duration: 0.25 }, 3.0);
      tl.fromTo("#rc-okic", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2.5)" }, 3.0);
      tl.fromTo("#rc-src1", { opacity: 1 }, { opacity: 0, duration: 0.2 }, 3.0);
      tl.fromTo("#rc-src2", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.3, ease: "expo.out" }, 3.05);
      tl.fromTo("#rc-count2", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }, 3.0);
      tl.fromTo("#rc-rules", { x: -200, scale: 1 }, { x: -495, y: 40, scale: 1.12, duration: 0.6, ease: "power2.inOut", immediateRender: false }, 3.3);
      tl.fromTo("#rc-title", { opacity: 0, y: 40, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, 3.5);
      tl.fromTo(["#rc-rules", "#rc-title"], { opacity: 1, scale: 1, filter: "blur(0px)" }, { opacity: 0, scale: 0.92, filter: "blur(14px)", duration: 0.35, ease: "power3.in", immediateRender: false }, 5.65);
"""
open("compositions/record.html","w").write(scene("record", css, body, js))
