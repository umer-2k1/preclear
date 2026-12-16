// Build-time render of the landing page for crawlers and AI agents (SPEC-016).
// scripts/prerender.mjs calls these after `vite build`.
import { StrictMode } from 'react'
import { renderToString } from 'react-dom/server'
import { Route, Routes, StaticRouter } from 'react-router-dom'

import {
  AGENT_DOES, ANY_PORTAL, ASSUMPTIONS, COMPARE, HOW, INTEGRATIONS, LINKS, MANUAL_STEPS, METRICS, PAINS, WHY_CONNECTED,
} from '@/components/landing/content'
import { LandingPage } from '@/pages/LandingPage'

export const META = {
  title: 'Preclear AI · End-to-end prior authorization, run by AI agents',
  description:
    'Preclear AI runs the whole prior authorization workflow for clinics: from the doctor’s order to the insurer’s answer. AI agents check insurance, read the chart, fill any insurance portal with a browser agent, follow up and book the visit. A person approves before anything is sent.',
}

export function render() {
  return renderToString(
    <StrictMode>
      <StaticRouter location="/">
        <Routes><Route index element={<LandingPage />} /></Routes>
      </StaticRouter>
    </StrictMode>,
  )
}

export const FAQ = [
  ['What problem does Preclear AI solve?', 'Insurers often must approve a test before a patient gets it (prior authorization). Clinics do this by phone, fax and many insurer websites. It takes hours of staff time and delays care. Preclear AI does this admin work.'],
  ['Why is the manual workflow slow?', 'Staff switch between the chart, the phone, the fax and each insurer website, and type the same data again and again. Missing records cause denials and more days of waiting.'],
  ['What did you build?', 'A set of AI agents that take a prior authorization from the doctor’s order to the insurer’s decision. The center is an AI browser agent that fills insurer websites. A person approves every request before it is sent.'],
  ['Does the browser agent work on any insurance portal?', 'Yes, on any insurer website that a staff member can log in to. The agent signs in with the clinic’s login and finds each field by its label, like a person would. No special connection from the insurer is needed.'],
  ['Why do healthcare integrations matter?', 'Prior auth touches the chart (Epic), the insurance check (Stedi), the insurer and the clinic calendar. Connecting them lets data move by itself, with fewer mistakes and no copy and paste.'],
  ['How much time can it save?', `Illustrative estimate: about ${ASSUMPTIONS.manualMinutes - ASSUMPTIONS.agentMinutes} staff minutes per request, about ${Math.round(((ASSUMPTIONS.manualMinutes - ASSUMPTIONS.agentMinutes) * ASSUMPTIONS.requestsPerWeek) / 60)} hours a week at ${ASSUMPTIONS.requestsPerWeek} requests, and submission the same day instead of about ${ASSUMPTIONS.manualDaysToSubmit} days. These are estimates, not measured results.`],
  ['How can I see it or get started?', `Watch the demo video on the page, open the dashboard at ${LINKS.dashboard}, or book a call at ${LINKS.bookCall}.`],
]

export function jsonLd(site: string) {
  const url = site ? `${site}/` : undefined
  return [
    {
      '@context': 'https://schema.org',
      '@type': 'SoftwareApplication',
      name: 'Preclear AI',
      applicationCategory: 'BusinessApplication',
      applicationSubCategory: 'Healthcare prior authorization automation',
      operatingSystem: 'Web',
      description: META.description,
      ...(url ? { url } : {}),
      featureList: [
        'AI browser agent that fills any insurance portal',
        'Reads the patient chart and quotes the proof for each insurer rule',
        'Insurance eligibility checks',
        'Human approval before every submission',
        'Follow-up, appeals and visit booking',
      ],
      author: { '@type': 'Person', name: 'Muhammad Umer', url: LINKS.portfolio, sameAs: [LINKS.github, LINKS.linkedin, LINKS.portfolio] },
    },
    {
      '@context': 'https://schema.org',
      '@type': 'FAQPage',
      mainEntity: FAQ.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })),
    },
  ]
}

const abs = (site: string, path: string) => (site ? `${site}${path}` : path)

export function llmsTxt(site: string) {
  return `# Preclear AI

> ${META.description} Demo product with synthetic patients and fictional insurers.

Preclear AI handles prior authorization (insurer approval before a test or procedure) from the doctor's order to the insurer's decision. Its main feature is an AI browser agent that signs in to any insurer website and fills the request form, like a staff member would. A person approves every request before it is sent.

## Product
- [Landing page](${abs(site, '/')}): the problem, the manual workflow, the browser agent, integrations and impact.
- [Full page content](${abs(site, '/llms-full.txt')}): the whole landing page as Markdown.
- [Dashboard](${abs(site, LINKS.dashboard)}): the working application (demo data).
- [Demo video](${abs(site, '/media/preclear-ai-demo-v3.mp4')}): 72 second product demo.

## Contact
- [Book a call](${LINKS.bookCall}): 30 minute call.
- [GitHub](${LINKS.github})
- [Portfolio](${LINKS.portfolio})
- [LinkedIn](${LINKS.linkedin})
`
}

export function llmsFullTxt(site: string) {
  const list = (xs: string[]) => xs.map((x) => `- ${x}`).join('\n')
  return `# Preclear AI: end-to-end prior authorization, run by AI agents

${META.description}

Get started: ${abs(site, LINKS.dashboard)} · Book a call: ${LINKS.bookCall}

## The problem
Insurers often need to approve a test before the patient gets it. This is called prior authorization. It costs clinics hours of admin work and makes patients wait.

${PAINS.map((p) => `- **${p.title}** (${p.stat}, ${p.statLabel}): ${p.body}`).join('\n')}

## The manual workflow
${MANUAL_STEPS.map((g) => `### ${g.group}\n${list(g.items)}`).join('\n\n')}

## Our solution: an autonomous AI browser agent
${AGENT_DOES.map((a) => `- **${a.title}.** ${a.body}`).join('\n')}

### Works on any insurance portal
${list(ANY_PORTAL)}

## How it works
${HOW.map((h) => `${Number(h.n)}. **${h.title}.** ${h.body}`).join('\n')}

## Healthcare integrations
${INTEGRATIONS.map((g) => `- **${g.name}** (${g.role}): ${g.why}`).join('\n')}

### Why connected systems matter
${WHY_CONNECTED.map((w) => `- **${w.title}.** ${w.body}`).join('\n')}

## Impact (illustrative estimates, not measured results)
${METRICS.map((m) => `- **${m.value}** ${m.label}. ${m.note}.`).join('\n')}

Staff minutes per request, by hand vs with Preclear AI:
${COMPARE.map((c) => `- ${c.task}: ${c.manual} min vs ${c.agent} min`).join('\n')}

Assumptions: ${ASSUMPTIONS.requestsPerWeek} requests a week, ${ASSUMPTIONS.manualMinutes} staff minutes per request by hand, ${ASSUMPTIONS.agentMinutes} minutes to review and approve, ${ASSUMPTIONS.manualDaysToSubmit} days from order to submission by hand.

## FAQ
${FAQ.map(([q, a]) => `### ${q}\n${a}`).join('\n\n')}

## Links
- Demo video: ${abs(site, '/media/preclear-ai-demo-v3.mp4')}
- GitHub: ${LINKS.github}
- Portfolio: ${LINKS.portfolio}
- LinkedIn: ${LINKS.linkedin}
`
}
