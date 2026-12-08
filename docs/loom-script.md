# Loom script: Preclear AI in about 2 minutes

Record on the live site, https://preclear.umer2k1.com, with the backend running from your Mac.

The story: a doctor orders a lower back MRI for Maria Alvarez. The agents check her insurance and read her chart. One insurer rule is not met: it asks for 6 weeks of therapy, and the chart shows only 4. The clinic adds the missing note, the agents finish the request, you approve, and the browser agent submits it on the insurer website.

Target length: about 2 minutes. While the agents work, press **pause** in Loom, so the waiting does not count.

The longer live demo (about 5 minutes) is in `demo-script.md`.

## Before you record

1. Reset the demo, so it starts from the doctor's order. This clears all cases and open orders and keeps the patient charts:
   ```bash
   cd ~/Documents/Github/preclear/api && .venv/bin/python -m scripts.reset_demo --yes && .venv/bin/python -m scripts.seed_hapi --charts-only
   ```
2. Start the backend. Keep this terminal tab running while you record. Stop `pnpm dev:api` first if it runs, because both use port 8080:
   ```bash
   cd ~/Documents/Github/preclear && scripts/serve-public.sh lego-credible-both.ngrok-free.dev
   ```
3. Open 2 browser tabs:
   - Tab 1: https://preclear.umer2k1.com (the landing page, scrolled to the top)
   - Tab 2: https://preclear.umer2k1.com/ehr (Order entry)
4. Have the demo key ready. The site asks for it the first time you click a button that starts the agents. It then remembers it in this browser:
   ```bash
   grep DEMO_KEY ~/Documents/Github/preclear/.env.public
   ```
   Enter it once before the real take (for example in a dry run), so the prompt does not show on camera.
5. Copy the note text from "Note to paste" below, so you can paste it quickly.
6. Set the browser zoom to 110%. Hide the bookmarks bar. Turn on Do Not Disturb.
7. Do one dry run. Then repeat step 1 before the real take, because each run changes the data.

## The script

### The problem
**Screen:** Tab 1, the landing page.

**Say:**
> Before a clinic can do many tests, like an MRI, the insurer has to approve it. That's prior authorization. Staff do it by hand, with phone calls, faxes and a different website for every insurer. It costs hours, and patients wait.

### The doctor's order
**Screen:** Tab 2, Order entry. Select **Maria Alvarez**. Click **Sign order**. Click the case link in the green box.

**Say:**
> I built Preclear AI so agents run the whole workflow. Here the doctor signs an MRI order, and Preclear picks it up at once.

### The agents work
**Screen:** The case page. Watch "What the agents did" fill in. Pause Loom if it is slow, then resume.

**Say:**
> The agents checked her insurance, read her chart and quoted every fact from the doctor's notes. Then they compared each insurer rule with that proof.

### The missing record
**Screen:** The case stops at **Missing records**. Point at the red rule on the Rules card.

**Say:**
> One rule is not met. The insurer asks for 6 weeks of therapy, and the chart shows only 4. A person would find this after a denial, weeks later. The agent found it before anything was sent.

### The clinic adds the note
**Screen:** The **Add outside record** panel on the right. Paste the title and the text (below). Click **Add record**. The AI reads the note in about 20 seconds; pause Loom if needed.

**Say:**
> The clinic gets the note for weeks 5 and 6 from the other therapy clinic. I add it here, and the agents continue by themselves.

### Ready for approval
**Screen:** The Rules card shows all rules met. The case stops at **Waiting for your approval**.

**Say:**
> Now every rule is met, and the request is written. Nothing goes out without a person.

### Approve, and the browser agent submits
**Screen:** Click **Live preview** (top right) first. Then click **Approve as Sara Khan**. Let the panel run.

**Say:**
> I approve, and the browser agent takes over. It signs in to the insurer website, fills each field from the chart and submits. Every step is saved with a screenshot.

### The result and close
**Screen:** The panel shows "Certified in total". Close the panel. Show the green booked box. Then switch to Tab 1 and scroll to the bottom call to action.

**Say:**
> The insurer approved it, and the MRI is booked. That's Preclear AI. If your team loses hours to prior auth, book a call.

## Note to paste

Title:
```
Lakeview PT progress note
```

Text:
```
Lakeview Physical Therapy progress note dated 2026-10-16. Patient Maria Alvarez. Completed physical therapy weeks 5 and 6; total 6 weeks of physical therapy since 2026-09-04 with home exercise program. Radicular pain persists, no lasting relief. Continues naproxen.
```

## After you record

Press **Ctrl+C** in the terminal tab that runs `serve-public.sh`. This stops the backend and the tunnel. The landing page stays online; the dashboard shows no data until you start the backend again.

## If something goes wrong

- **The site asks for a demo key:** paste the value from step 4.
- **The dashboard shows no cases:** the backend is not running. Start it (step 2).
- **The case shows other patients (Epic test cases):** someone clicked **Import orders**. Reset (step 1) and start again.
- **A step stops with an error:** click **Run agents** on the case once.
- **No booked box after the approval:** click **Run agents** on the case once.
