# SPEC-015 · Agents continue after each human step, and a live browser view

- **Status:** in progress
- **Milestone:** M6
- **Owner:** agent
- **Related decisions:** D-019, D-021, D-025, D-028

## Goal
The owner ran the full demo. Two things felt manual:
- After a person finishes a step (signs the order, adds the missing record, approves the request), they must click "Run agents" again. The agents must continue by themselves.
- The insurer website step shows a replay after the fact. The owner wants to watch the browser agent live, step by step.

## Scope
In: server-side start of the next run after each human step; a live event stream per case; a live video of the browser agent with the URL and the step list; a "Live preview" button that opens a panel from the left; a written demo script.
Out: a new browser library. Playwright stays (D-025). Out: real-time view for Epic orders imported in bulk.

## Behavior
- The API starts a run in the background (one run per case, as before) when:
  - a doctor signs an order on Order entry;
  - an outside record closes the missing-record gap;
  - a person approves a request, a reply or an appeal.
- `GET /api/cases/{id}/live` streams Server-Sent Events for the case: run events (`run_started`, `node_started`, `node_finished`, `run_finished`, `error`) and browser events (`browser_started`, `browser_frame`, `browser_url`, `browser_step`, `browser_finished`). A new viewer first gets a `state` event with the current agent, the browser session, the last frame and the steps so far.
- `POST /api/cases/{id}/run` starts a run and returns at once: `{started: true}` or `{started: false, message}`.
- The browser agent sends a video of its page (Chromium screencast, JPEG) while it works. It types like a person, one character at a time, and waits a moment between steps, so a viewer can follow.
- The case page listens to the live stream. It updates the cards and the step tracker with no click.
- A "Live preview" button on the case page opens a panel from the left: a browser frame with the address bar, the live video, a "Live" badge and the list of steps. While the browser agent works, the button pulses. When it ends, the panel shows the result and keeps the last frame.

## Acceptance criteria
- [ ] Unit tests: a second start on a busy case is refused; the live hub sends the current state first, then new events; frames do not fill a slow viewer's queue.
- [ ] Live run: sign an order, add the outside record, approve. The case reaches "Booked" with no click on "Run agents".
- [ ] The Live preview shows the Northwind website being filled, live.
- [ ] `docs/demo-script.md` has the full demo steps and the outside record text.

## Verification
