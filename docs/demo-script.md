# Demo script: from the doctor's order to the booked MRI

Use this script to record a demo video or to show Preclear live. It takes about 5 minutes.

For a short Loom video (under 2 minutes), use `loom-script.md`.

The story: a doctor orders a lower back MRI for Maria Alvarez. Her insurer, Northwind Health, must approve it first. The agents do the paperwork. A person does only 3 things: sign the order, add one missing record, and approve the request.

All patients and insurers are made up. Northwind Health is a fictional insurer with a demo website.

## Before you start

1. Start the app from the repo folder, in two terminals (skip this if it already runs):
   ```bash
   pnpm dev:api
   ```
   ```bash
   pnpm dev:web
   ```
   The API runs on port 8080 and the web app on port 5173.
2. Reset the demo. This removes all cases and all open orders, and keeps the patient charts:
   ```bash
   cd api && .venv/bin/python -m scripts.reset_demo --yes && .venv/bin/python -m scripts.seed_hapi --charts-only
   ```
3. Open http://localhost:5173. The Dashboard shows 0 cases.

Do not click **Import orders** in this demo. That button also reads orders from the Epic test system. Those patients have no insurance on file, so they stop and wait for a person.

## The demo

### 1. The doctor signs the order
- Open **Order entry** (left menu, "Clinic system (demo)").
- Select **Maria Alvarez**. The test is already set: "MRI of the lower back, no dye".
- Click **Sign order**.
- Say: "This is the doctor's side. The order goes into the clinic system, and Preclear picks it up at once."
- Click the case link (**AUTH-1001**) in the green box.

### 2. The agents start by themselves
Nobody clicks anything. Watch the "What the agents did" panel fill in:
- **Intake agent**: opens the case.
- **Insurance agent**: checks that Maria's plan is active, and that this insurer must approve this test.
- **Chart agent**: reads Maria's chart and her doctor notes. Each fact has a quote from the note.
- **Rules agent**: puts each Northwind rule next to what the chart says.

The case stops at **Missing records**. On the Rules card, 3 rules are met. One is red: Northwind needs 6 weeks of treatment before an MRI, and the chart shows only 4 weeks of physical therapy.

Say: "A person would find this after a denial, weeks later. The agent finds it before anything is sent, and it tells the clinic what to get."

### 3. The clinic adds the missing record
In real life, staff call the other physical therapy clinic and get the note for weeks 5 and 6. Here you paste it.

In the **Add outside record** panel (right side):
- Title:
  ```
  Lakeview PT progress note
  ```
- Text:
  ```
  Lakeview Physical Therapy progress note dated 2026-10-16. Patient Maria Alvarez. Completed physical therapy weeks 5 and 6; total 6 weeks of physical therapy since 2026-09-04 with home exercise program. Radicular pain persists, no lasting relief. Continues naproxen.
  ```
- Click **Add record**. The AI reads the note. This takes about 20 seconds.

The agents continue by themselves:
- The Rules card now shows all 4 rules met, with a quote from the new note.
- The **Request agent** writes the letter to the insurer and fills the electronic form.
- The case stops at **Waiting for your approval**.

Say: "Nothing goes to an insurer until a person approves it."

### 4. Sara approves, and the browser agent fills the insurer website
- Click **Live preview** (top right) first. A panel opens from the left.
- Read the letter in the approval box, then click **Approve as Sara Khan**.
- Watch the panel. The browser agent:
  - opens the Northwind Health provider website and signs in;
  - opens "New prior authorization";
  - types each field: member ID, date of birth, name, test, reason, doctor, and the clinical summary;
  - clicks **Submit request** and reads the answer.
- The **Live** badge is red while it works. The step list grows under the screen.

Say: "Many insurers have no direct electronic connection. Staff fill their website by hand. Here the agent does it, and you watch every step."

### 5. The insurer approves, and the MRI is booked
- The panel shows "The insurer website answered: Certified in total" and a reference number.
- Close the panel (Esc or X).
- The **Scheduling agent** books the MRI. A green box at the top shows the date and time.
- The step tracker shows all 9 steps done, up to **Booked**.

## After the demo: what else to show

- **Insurer websites**: the replay of the browser run, with a screenshot for each step.
- **Audit replay**: play every step of the case again, with the AI cost.
- **Technical details** on any agent card: the raw data and the model, for technical viewers.
- **Integrations**: click **What is this?** on a card for a plain explanation.

## Run it again

Reset (step 2 of "Before you start"), then start again from step 1. Each reset gives a new AUTH-1001.

## If something goes wrong

- **"API not reachable"**: start the API with `pnpm dev:api` from the repo folder.
- **The case shows other patients (Epic test cases)**: you clicked **Import orders**. Reset and start again.
- **A step stops with an error**: click **Run agents** to try it again. Only one run per case can work at a time.
- **You want the finished case without a run**:
  ```bash
  cd api && .venv/bin/python -m scripts.snapshot load full-story --yes
  ```
