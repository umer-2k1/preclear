# Preclear docs

This folder is the single source of context for the project. Any agent or person must be able to continue the work from these files alone, without a deep read of the code.

## Read in this order

| # | File | What it tells you |
|---|---|---|
| 1 | [status.md](status.md) | Where the work stands now, and the next step. **Read first.** |
| 2 | [context.md](context.md) | The problem, the goal, the users, the constraints. |
| 3 | [product.md](product.md) | Features, the end-to-end workflow, the demo story. |
| 4 | [architecture.md](architecture.md) | Tech stack, components, data flow, repo layout. |
| 5 | [integrations.md](integrations.md) | Epic, Stedi, OpenCode/LiteLLM, Neon, mocks. How each is set up. |
| 6 | [data-model.md](data-model.md) | Tables and the LangGraph state. |
| 7 | [decisions.md](decisions.md) | Every decision, with the reason. Append only. |
| 8 | [milestones.md](milestones.md) | The build plan and exit criteria. |
| 9 | [specs/](specs/) | One spec per feature. Code is written from a spec. |
| 10 | [workflow.md](workflow.md) | How we work: spec-driven development and doc rules. |
| 11 | [glossary.md](glossary.md) | Healthcare and project terms. |

Visual reference: [../design/ui-mockup.html](../design/ui-mockup.html) (static mockup of every screen).

## Rules for keeping docs alive

- A change to behavior starts with a change to its spec.
- A new decision gets a new entry in `decisions.md`. Never edit an old entry; supersede it.
- At the end of every work session, update `status.md`.
- Never put secret values in docs. Name the env var instead.
