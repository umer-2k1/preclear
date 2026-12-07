import { useEffect, useState } from 'react'
import { Info, RefreshCw, X } from 'lucide-react'

import { Page, PageHeader } from '@/components/PageHeader'
import { StatusPill } from '@/components/StatusPill'
import { Button } from '@/components/ui/button'
import { api, type IntegrationCheck, type IntegrationsHealth } from '@/lib/api'
import { Skeleton } from '@/components/Skeleton'

const META: Record<IntegrationCheck['name'], { title: string; sub: string; logo: string; color: string; env: string }> = {
  epic: { title: 'Epic on FHIR', sub: 'EHR · FHIR R4 · backend app', logo: 'E', color: '#c8102e', env: 'Sandbox' },
  stedi: { title: 'Stedi', sub: 'Clearinghouse · X12 270/271', logo: 'S', color: '#111', env: 'Test mode' },
  llm: { title: 'LiteLLM router', sub: 'OpenCode Go · model roles', logo: 'L', color: '#6366f1', env: 'Subscription' },
  database: { title: 'Neon Postgres', sub: 'Cases · audit · LangGraph state', logo: 'N', color: '#00b37a', env: 'Cloud' },
}

type About = { what: string; problem: string; why: string; demo: string }

/** Each service in plain words, for a reader with no tech or health background. */
const ABOUT: Record<IntegrationCheck['name'], About> = {
  epic: {
    what: 'Epic is the software many US hospitals and clinics use to keep patient records. FHIR is a common way for other programs to read those records.',
    problem: 'Today a staff member opens the patient record and copies the diagnosis, the order and the doctor notes into the insurer form by hand. This is slow, and copy mistakes cause denials.',
    why: 'The agents read the patient record directly. Every fact comes from the record with a quote, and nobody retypes it.',
    demo: 'Epic gives a free test system with made-up patients. We read from it here. We do not use real patient data.',
  },
  stedi: {
    what: 'Stedi is a clearinghouse. A clearinghouse is a middleman that carries standard messages between clinics and insurers.',
    problem: 'Before a test, staff must check that the patient\'s insurance is active and covers it. They phone the insurer or sign in to its website, and that can take 10 to 30 minutes.',
    why: 'The insurance agent sends one standard question and gets the answer in seconds: is the plan active, and which plan is it.',
    demo: 'Stedi runs in test mode here. No real insurer gets the question.',
  },
  llm: {
    what: 'These are the AI models that read doctor notes, compare the chart with the insurer rules and write the letter. LiteLLM is a switchboard that sends each job to the right model.',
    problem: 'A person must read long doctor notes, find the proof each insurer rule needs and write a letter. That is often 20 to 45 minutes for each request.',
    why: 'One switchboard lets us change a model in one place, limit the cost and count each word the AI reads. That is how each case shows its AI cost.',
    demo: 'The models run on a paid plan. They only see made-up patients.',
  },
  database: {
    what: 'Neon Postgres is the database. It keeps every case, every chart fact, every decision and every agent step.',
    problem: 'In manual work the history of a request is spread across email, phone notes and insurer websites. When an insurer asks a question later, nobody can show the full story.',
    why: 'Every step is saved in order. You can replay a case from start to end, and the agents can stop for your approval and continue later.',
    demo: 'A cloud database with made-up data only.',
  },
}

/** A small window with the plain explanation. Esc or a click outside closes it. */
function AboutDialog({ name, onClose }: { name: IntegrationCheck['name']; onClose: () => void }) {
  const m = META[name]
  const a = ABOUT[name]
  useEffect(() => {
    const key = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [onClose])
  const rows: [string, string][] = [
    ['What it is', a.what],
    ['The problem it solves', a.problem],
    ['Why Preclear uses it', a.why],
    ['In this demo', a.demo],
  ]
  return (
    <div className="fixed inset-0 z-50 grid place-items-center bg-black/30 p-4" onClick={onClose}>
      <div role="dialog" aria-modal="true" aria-labelledby="about-title" onClick={(e) => e.stopPropagation()}
        className="w-full max-w-lg rounded-xl border border-line bg-white shadow-xl">
        <div className="flex items-center gap-2.5 border-b border-[#efeeea] px-5 py-4">
          <div className="grid size-8 place-items-center rounded-lg text-[13px] font-bold text-white" style={{ background: m.color }}>{m.logo}</div>
          <h2 id="about-title" className="font-semibold">{m.title}</h2>
          <button onClick={onClose} aria-label="Close" className="ml-auto rounded-md p-1 text-ink-3 hover:bg-[#f4f4f2]"><X className="size-4" /></button>
        </div>
        <div className="flex flex-col gap-4 px-5 py-4">
          {rows.map(([label, text]) => (
            <div key={label}>
              <div className="text-[11px] font-semibold tracking-wide text-ink-4 uppercase">{label}</div>
              <p className="mt-1 text-[13.5px] leading-relaxed">{text}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export function IntegrationsPage() {
  const [data, setData] = useState<IntegrationsHealth | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [about, setAbout] = useState<IntegrationCheck['name'] | null>(null)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      setData(await api<IntegrationsHealth>('/health/integrations'))
    } catch (e) {
      setError(String(e))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load()
  }, [])

  return (
    <Page>
      <PageHeader
        title="Integrations"
        subtitle="Live checks against each service. Every connection is labelled sandbox, test or mock."
        actions={
          <Button variant="outline" size="sm" onClick={load} disabled={loading}>
            <RefreshCw className={loading ? 'animate-spin' : ''} /> Re-check
          </Button>
        }
      />
      {error && <p className="mb-4 text-st-red">API not reachable: {error}. Start it with <code>pnpm dev:api</code>.</p>}
      <div className="grid grid-cols-1 gap-3.5 md:grid-cols-2 xl:grid-cols-4">
        {(data?.integrations ?? (Object.keys(META) as IntegrationCheck['name'][]).map((name) => ({ name, status: undefined, detail: 'checking…', latency_ms: 0 }))).map((c) => {
          const m = META[c.name]
          return (
            <div key={c.name} className="rounded-[10px] border border-line bg-white p-3.5 shadow-sm">
              <div className="flex items-center gap-2.5">
                <div className="grid size-8.5 place-items-center rounded-lg text-[13px] font-bold text-white" style={{ background: m.color }}>{m.logo}</div>
                <div className="leading-tight">
                  <div className="font-semibold">{m.title}</div>
                  <div className="text-[11.5px] text-ink-3">{m.sub}</div>
                </div>
                <div className="ml-auto">
                  {c.status === 'ok' ? <StatusPill tone="green">Connected</StatusPill> : c.status === 'error' ? <StatusPill tone="red">Error</StatusPill> : <StatusPill tone="gray">Checking</StatusPill>}
                </div>
              </div>
              <dl className="mt-3 grid grid-cols-[90px_minmax(0,1fr)] gap-x-2 gap-y-1 text-xs">
                <dt className="text-ink-3">Environment</dt><dd>{m.env}</dd>
                <dt className="text-ink-3">Result</dt><dd className="break-words">{c.status ? c.detail : <Skeleton className="mt-1 h-2.5 w-28" />}</dd>
                <dt className="text-ink-3">Latency</dt><dd>{c.status ? (c.latency_ms ? `${c.latency_ms} ms` : '-') : <Skeleton className="mt-1 h-2.5 w-12" />}</dd>
              </dl>
              <button onClick={() => setAbout(c.name)}
                className="mt-3 flex items-center gap-1 text-xs font-medium text-brand hover:underline">
                <Info className="size-3.5" /> What is this?
              </button>
            </div>
          )
        })}
      </div>
      {about && <AboutDialog name={about} onClose={() => setAbout(null)} />}
    </Page>
  )
}
