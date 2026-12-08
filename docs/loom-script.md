# Loom script: Preclear AI in under 2 minutes

Target length: about 1:50. About 250 spoken words. Speak at a calm pace.

The longer live demo (about 5 minutes, from the doctor's order) is in `demo-script.md`. This short version starts from a case that already waits at the approval step, so you do not wait for the chart reading on camera.

## Before you record

1. Start the app from the repo folder, in two terminals:
   ```bash
   pnpm dev:api
   ```
   ```bash
   pnpm dev:web
   ```
2. Load the case that waits at the approval step (Maria Alvarez, AUTH-1003):
   ```bash
   cd api && .venv/bin/python -m scripts.snapshot load portal-ready --yes
   ```
3. Open 2 browser tabs:
   - Tab 1: http://localhost:5173/ (the landing page, scrolled to the top)
   - Tab 2: http://localhost:5173/cases/AUTH-1003
4. Set the browser zoom to 110%. Hide the bookmarks bar. Turn on Do Not Disturb.
5. Do one dry run. Then load the snapshot again (step 2) before the real take, because approving changes the case.

## The script

### 0:00 to 0:20 · The problem
**Screen:** Tab 1. Start on the hero. Scroll slowly to "The problem".

**Say:**
> Before a clinic can do many tests, like an MRI, the patient's insurer has to approve it. That's prior authorization. Today staff do it by hand: phone calls on hold, faxes, and a different insurer website for every payer. It eats hours every week, and patients wait days for care.

### 0:20 to 0:30 · The idea
**Screen:** Scroll to "Twelve steps by hand". Pause for one second. Switch to Tab 2.

**Say:**
> That's twelve manual steps for every order. I built Preclear AI so agents run the whole workflow, from the doctor's order to the insurer's answer. People only approve.

### 0:30 to 0:55 · What the agents already did
**Screen:** Tab 2. Point at the step tracker at the top. Then scroll the "What the agents did" panel: the insurance card, the chart quotes, the rules card.

**Say:**
> Here's a real case. Maria needs an MRI of her lower back. The agents opened the case from the clinic system, checked her insurance, and read her chart. Every fact is quoted word for word from the doctor's notes. Then they matched each insurer rule to that proof and wrote the request. Now it waits for me.

### 0:55 to 1:30 · Approve, and watch the browser agent
**Screen:** Click **Live preview** (top right). Then click **Approve as Sara Khan**. Let the panel run.

**Say:**
> Nothing goes out without a person. I approve, and the browser agent takes over. This insurer has no direct connection, so the agent uses its website like a staff member would. It signs in, finds each field by its label, and types the data from the chart. Every step is saved with a screenshot.

If the run takes longer than your words, stay quiet and let it play. You can trim the pause in the Loom editor.

### 1:30 to 1:45 · The result
**Screen:** The panel shows "Certified in total" and a reference number. Close the panel (Esc). Show the green booked box and the full step tracker.

**Say:**
> The insurer approved it. The agent saved the reference number, and the MRI is booked. My part was one click.

### 1:45 to 1:55 · Close
**Screen:** Switch to Tab 1. Scroll to the bottom call to action, "Want to automate your healthcare workflows?".

**Say:**
> That's Preclear AI. If your team loses hours to prior auth, book a call. The link is on the page.

## If something goes wrong

- **No booked box after the approval:** click **Run agents** on the case once.
- **The case is already approved:** you approved it in the dry run. Load the snapshot again (step 2).
- **"API not reachable":** start the API with `pnpm dev:api`.
