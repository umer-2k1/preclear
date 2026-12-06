"""HTML for the fictional Northwind Health provider portal (SPEC-009). Plain server-rendered forms.

The browser agent finds fields by their <label> text, the same way a person reads the page.
"""

from html import escape

CSS = """
body{margin:0;font:14px/1.45 system-ui,sans-serif;background:#f3f5f8;color:#1d2433}
header{background:#1f3a5f;color:#fff;padding:12px 24px;display:flex;align-items:center;gap:12px}
header b{font-size:16px} header small{opacity:.7} .mock{margin-left:auto;background:#f6c344;color:#3b2f00;
border-radius:4px;padding:2px 8px;font-size:12px;font-weight:600}
main{max-width:760px;margin:28px auto;background:#fff;border:1px solid #d9dee7;border-radius:8px;padding:24px 28px}
h1{font-size:20px;margin:0 0 4px} p.sub{color:#5b6475;margin:0 0 18px}
label{display:block;font-weight:600;margin:14px 0 4px} input,select,textarea{width:100%;box-sizing:border-box;
padding:8px 10px;border:1px solid #c5ccd8;border-radius:6px;font:inherit} textarea{min-height:110px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}
button,.btn{margin-top:20px;background:#1f6feb;color:#fff;border:0;border-radius:6px;padding:9px 18px;
font:inherit;font-weight:600;cursor:pointer;text-decoration:none;display:inline-block}
.err{background:#fdecea;color:#a12622;padding:8px 12px;border-radius:6px}
table{width:100%;border-collapse:collapse;margin-top:12px} td,th{text-align:left;padding:7px 6px;border-bottom:1px solid #e6e9ef}
.status{font-weight:700} .A1{color:#137333} .A3{color:#b3261e} .A4{color:#a15c00}
"""


def page(title: str, body: str) -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{escape(title)} · Northwind Health Provider Portal</title>
<style>{CSS}</style></head><body><header><b>Northwind Health</b><small>Provider Portal</small>
<span class="mock">Demo portal · fictional payer</span></header><main>{body}</main></body></html>"""


def login(error: str | None = None) -> str:
    err = f'<p class="err">{escape(error)}</p>' if error else ""
    return page("Sign in", f"""<h1>Provider sign in</h1><p class="sub">Prior authorization requests for Northwind Health members.</p>{err}
<form method="post" action="login"><label for="u">User ID</label><input id="u" name="username" autocomplete="off">
<label for="p">Password</label><input id="p" name="password" type="password">
<button type="submit">Sign in</button></form>""")


def home(user: str, rows: list[dict]) -> str:
    trs = "".join(f'<tr><td><a href="auth/{escape(r["ref"])}">{escape(r["ref"])}</a></td><td>{escape(r["patient"])}</td>'
                  f'<td>{escape(r["cpt"])}</td><td class="status {r["code"]}">{escape(r["display"])}</td></tr>' for r in rows)
    table = f"<table><tr><th>Reference</th><th>Patient</th><th>CPT</th><th>Status</th></tr>{trs}</table>" if rows else ""
    return page("Home", f"""<h1>Welcome, {escape(user)}</h1><p class="sub">Submit and track prior authorization requests.</p>
<a class="btn" href="auth/new">New prior authorization</a>{table}""")


def new_auth(error: str | None = None) -> str:
    err = f'<p class="err">{escape(error)}</p>' if error else ""
    return page("New request", f"""<h1>New prior authorization</h1><p class="sub">All fields are required.</p>{err}
<form method="post" action="new">
<div class="row"><div><label for="member">Member ID</label><input id="member" name="member_id"></div>
<div><label for="dob">Patient date of birth</label><input id="dob" name="dob" placeholder="YYYY-MM-DD"></div></div>
<label for="patient">Patient name</label><input id="patient" name="patient">
<div class="row"><div><label for="cpt">Procedure code (CPT)</label><input id="cpt" name="cpt"></div>
<div><label for="icd">Diagnosis code (ICD-10)</label><input id="icd" name="icd"></div></div>
<div class="row"><div><label for="npi">Ordering provider NPI</label><input id="npi" name="npi"></div>
<div><label for="urg">Urgency</label><select id="urg" name="urgency"><option value="routine">Routine</option>
<option value="urgent">Urgent</option></select></div></div>
<label for="notes">Clinical summary</label><textarea id="notes" name="clinical"></textarea>
<button type="submit">Submit request</button></form>""")


def confirmation(r: dict) -> str:
    reason = f"<tr><th>Reason</th><td>{escape(r['reason'])}</td></tr>" if r.get("reason") else ""
    return page("Request received", f"""<h1>Request received</h1><p class="sub">Keep this reference for follow-up.</p>
<table><tr><th>Reference</th><td id="ref">{escape(r["ref"])}</td></tr>
<tr><th>Patient</th><td>{escape(r["patient"])}</td></tr><tr><th>CPT</th><td>{escape(r["cpt"])}</td></tr>
<tr><th>Decision</th><td id="decision" class="status {r["code"]}" data-code="{r["code"]}">{escape(r["display"])}</td></tr>{reason}</table>
<a class="btn" href="../">Back to home</a>""")
