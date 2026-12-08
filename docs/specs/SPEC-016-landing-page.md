# SPEC-016 · Public landing page

- **Status:** done
- **Milestone:** Launch
- **Owner:** Muhammad Umer
- **Related decisions:** D-027, D-029, D-030

## Goal
A visitor with no healthcare or AI background understands the problem, the manual way of working, what Preclear AI built, and how much time it can save. From the page they can book a call or open the real dashboard.

## Scope
In:
- New public page at `/`. The dashboard moves to `/dashboard`. Other app routes stay the same.
- Story order: Problem, Manual workflow, Solution (the browser agent), How it works, Integrations, Impact, Demo video, final CTA, footer.
- "Book a call" opens https://cal.com/muhammad-umer-cla9p1/30min in a new tab.
- "Get started" opens `/dashboard`.
- Demo video: launch film V3, served from `public/media/`.
- Footer links: GitHub, Portfolio, LinkedIn.
- Metrics are labelled as illustrative estimates, with the assumptions shown.
Out:
- Sign up, accounts, pricing, analytics, a public deploy.

## Behavior
1. `/` shows the landing page with no app sidebar.
2. The nav jumps to each section. On small screens, the nav shows only the two buttons.
3. The browser agent is the main feature: the hero shows it filling an insurance portal, and one section says it works on any insurer website that has a login, because it reads each page by its labels the way a person does.
4. The sidebar logo in the app links back to `/`.
5. The video uses `preload="metadata"` and a poster image, so the page loads fast.

## Interfaces
- `apps/web/src/pages/LandingPage.tsx`, `apps/web/src/components/landing/*`.
- `apps/web/src/App.tsx`: `/` → LandingPage, `/dashboard` → DashboardPage.
- `apps/web/src/lib/nav.ts`: Dashboard item → `/dashboard`.
- `apps/web/public/media/preclear-ai-demo-v3.mp4` and its poster.

## Acceptance criteria
- [ ] `/` renders the landing page. `/dashboard` renders the dashboard inside the app layout.
- [ ] Every "Book a call" link points to the Cal.com URL and opens a new tab.
- [ ] Every "Get started" button goes to `/dashboard`.
- [ ] The V3 demo video plays on the page.
- [ ] GitHub, Portfolio and LinkedIn links are in the footer.
- [ ] Each metric says it is an estimate, and the assumptions are on the page.
- [ ] The page has no horizontal scroll at 375, 768, 1280 and 1440 px.
- [ ] `pnpm build` and `pnpm lint` pass.

## Verification
- 2026-12-08: `pnpm build` and `pnpm lint` pass (lint has warnings only, no errors).
- No horizontal scroll: scrollWidth equals the viewport at 375, 768 and 1440 px.
- `/` serves prerendered HTML. `llms.txt` and `llms-full.txt` are written at build.
- `/dashboard` renders the dashboard, both on a direct load and from the Get started link. No landing text shows there.
- Metrics carry an "estimates" note. Footer has GitHub, Portfolio, LinkedIn and the Ask AI icons.

## Open questions
- Real measured metrics from a pilot clinic would replace the estimates.
