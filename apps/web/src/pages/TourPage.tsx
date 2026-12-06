import {
  ArrowRight, Globe, FileSearch, FileText, Inbox, ListChecks, MessageSquareReply, ScrollText, ShieldCheck, UserCheck, type LucideIcon,
} from 'lucide-react'
import { Link } from 'react-router-dom'

import { Page, PageHeader } from '@/components/PageHeader'

type Stop = { icon: LucideIcon; agent: string; title: string; body: string; real: string; link: string; cta: string }

// The demo cases after a reset (docs/status.md): each stop links to one that shows it.
const STOPS: Stop[] = [
  { icon: Inbox, agent: 'Intake agent', title: 'A new order becomes a case',
    body: 'Imaging, therapy and injection orders arrive from the EHR. Each one becomes a case with the patient, service and payer.',
    real: 'Epic FHIR sandbox (SMART backend auth) and HAPI FHIR', link: '/cases', cta: 'All cases' },
  { icon: ShieldCheck, agent: 'Coverage agent', title: 'Is prior auth needed?',
    body: 'Checks eligibility with a real X12 270/271, then reads the payer rule table for the CPT. No-auth-needed cases close here.',
    real: 'Stedi eligibility API (test mode)', link: '/cases/AUTH-1008', cta: 'X-ray, no auth needed' },
  { icon: FileSearch, agent: 'Evidence agent', title: 'Facts with quotes',
    body: 'Reads conditions, orders and clinical notes. Every fact from a note must quote the note, or code drops it.',
    real: 'LLM extract role through LiteLLM, quote check in code', link: '/cases/AUTH-1004', cta: 'See evidence' },
  { icon: ListChecks, agent: 'Policy agent', title: 'Criteria met, or a task for the gap',
    body: 'Matches each payer criterion to evidence. A gap never moves forward: it becomes a task for the clinic.',
    real: 'Reasoning role, guarded output', link: '/cases/AUTH-1005', cta: 'A case with a gap' },
  { icon: FileText, agent: 'Prepare agent', title: 'The request, three ways',
    body: 'Builds a Da Vinci PAS Claim bundle, an X12 278 view and a letter of medical necessity from cited evidence.',
    real: 'HL7 Da Vinci PAS, X12 278', link: '/cases/AUTH-1004', cta: 'See the request' },
  { icon: UserCheck, agent: 'Human gate', title: 'A person approves every send',
    body: 'Agents stop at a review gate. Nothing goes to a payer until a person approves it.',
    real: 'Review row in Postgres (D-021)', link: '/review', cta: 'Review queue' },
  { icon: Globe, agent: 'Submit agent', title: 'API or portal',
    body: 'PAS payers get an API call. Payers with no API get a browser agent that signs in to their portal and fills the form.',
    real: 'Playwright, idempotency key per send', link: '/browser', cta: 'Watch the portal run' },
  { icon: MessageSquareReply, agent: 'Follow-up agent', title: 'Pended and denied',
    body: 'Answers information requests and drafts appeals from evidence. If evidence is missing, it asks the clinic first.',
    real: 'X12 306 review actions A1, A3, A4', link: '/follow-up', cta: 'Payer answers' },
  { icon: ScrollText, agent: 'Audit', title: 'Replay every step',
    body: 'Every agent run, tool call, human decision and payer answer, in order, with tokens and estimated cost.',
    real: 'Append-only audit_events, agent_runs', link: '/audit?case=AUTH-1007', cta: 'Replay a denial and appeal' },
]

/** A short guided path through the demo, one agent at a time. */
export function TourPage() {
  return (
    <Page>
      <PageHeader title="Product tour" subtitle="Preclear runs prior authorization with a team of agents and keeps a person on every send. Synthetic patients, fictional payers, real sandboxes." />
      <ol className="relative space-y-3 border-l border-line pl-6">
        {STOPS.map((s, i) => (
          <li key={s.title} className="relative">
            <span className="absolute -left-[37px] top-3 grid size-[26px] place-items-center rounded-full border border-line bg-white font-mono text-[11px] font-semibold text-ink-3">{i + 1}</span>
            <div className="flex items-start gap-3 rounded-[10px] border border-line bg-white px-4 py-3 shadow-sm">
              <span className="grid size-8 shrink-0 place-items-center rounded-md bg-brand-bg text-brand"><s.icon className="size-4" /></span>
              <div className="min-w-0 flex-1">
                <div className="text-[11px] font-semibold uppercase tracking-wide text-ink-3">{s.agent}</div>
                <div className="text-[14px] font-semibold">{s.title}</div>
                <p className="mt-0.5 text-[13px] text-ink-3">{s.body}</p>
                <div className="mt-1.5 font-mono text-[11px] text-ink-4">{s.real}</div>
              </div>
              <Link to={s.link} className="flex shrink-0 items-center gap-1 self-center text-[12.5px] font-semibold text-brand hover:underline">
                {s.cta} <ArrowRight className="size-3.5" />
              </Link>
            </div>
          </li>
        ))}
      </ol>
    </Page>
  )
}
