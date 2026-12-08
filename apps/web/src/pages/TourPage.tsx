import {
  ArrowRight, Globe, FileSearch, FileText, Inbox, ListChecks, MessageSquareReply, ScrollText, ShieldCheck, UserCheck, type LucideIcon,
} from 'lucide-react'
import { Link } from 'react-router-dom'

import { Page, PageHeader } from '@/components/PageHeader'

type Stop = { icon: LucideIcon; agent: string; title: string; body: string; real: string; link: string; cta: string }

// The demo cases after a reset (docs/status.md): each stop links to one that shows it.
const STOPS: Stop[] = [
  { icon: Inbox, agent: 'Intake agent', title: 'A new order becomes a case',
    body: 'A doctor orders a test in the clinic system. The agent opens a case with the patient, the test and the insurer.',
    real: 'Epic FHIR sandbox (SMART backend auth) and HAPI FHIR', link: '/cases', cta: 'All cases' },
  { icon: ShieldCheck, agent: 'Insurance agent', title: 'Must the insurer approve it first?',
    body: 'Checks that the insurance plan is active, then checks if this insurer must approve this test. If not, the case closes here.',
    real: 'Stedi eligibility API (test mode)', link: '/cases/AUTH-1008', cta: 'X-ray, no auth needed' },
  { icon: FileSearch, agent: 'Chart agent', title: 'Facts, each with a quote',
    body: 'Reads the patient chart: diagnoses, orders and doctor notes. Each fact must quote the note it came from, or the agent drops it.',
    real: 'LLM extract role through LiteLLM, quote check in code', link: '/cases/AUTH-1004', cta: 'See evidence' },
  { icon: ListChecks, agent: 'Rules agent', title: 'Each insurer rule: met, or a task',
    body: 'Puts each insurer rule next to what the chart says. If a record is missing, the case stops and the clinic gets a task.',
    real: 'Reasoning role, guarded output', link: '/cases/AUTH-1005', cta: 'A case with a gap' },
  { icon: FileText, agent: 'Request agent', title: 'The request, three ways',
    body: 'Writes a letter to the insurer, fills the electronic form and builds the data package. Each claim points to a chart quote.',
    real: 'HL7 Da Vinci PAS, X12 278', link: '/cases/AUTH-1004', cta: 'See the request' },
  { icon: UserCheck, agent: 'You', title: 'A person approves every send',
    body: 'The agents stop and wait. Nothing goes to an insurer until a person approves it.',
    real: 'Review row in Postgres (D-021)', link: '/review', cta: 'Review queue' },
  { icon: Globe, agent: 'Submit agent', title: 'API or portal',
    body: 'Some insurers take a direct electronic request. For the others, a browser agent signs in to their website and fills the form.',
    real: 'Playwright, idempotency key per send', link: '/browser', cta: 'Watch the portal run' },
  { icon: MessageSquareReply, agent: 'Follow-up agent', title: 'More info, or a no',
    body: 'Answers insurer questions and writes appeals from the chart. If a record is missing, it asks the clinic first.',
    real: 'X12 306 review actions A1, A3, A4', link: '/follow-up', cta: 'Insurer answers' },
  { icon: ScrollText, agent: 'Record', title: 'See every step again',
    body: 'Every agent step, person decision and insurer answer, in order, with the model cost.',
    real: 'Append-only audit_events, agent_runs', link: '/audit?case=AUTH-1007', cta: 'Replay a denial and appeal' },
]

/** A short guided path through the demo, one agent at a time. */
export function TourPage() {
  return (
    <Page>
      <PageHeader title="Product tour" subtitle="Preclear AI gets insurer approval for ordered tests with a team of agents. A person approves every send. Made-up patients and insurers, real test systems." />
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
