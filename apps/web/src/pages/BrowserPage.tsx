import { Globe } from 'lucide-react'
import { Link, useSearchParams } from 'react-router-dom'

import { BrowserReplay } from '@/components/browser/BrowserReplay'
import { Panel } from '@/components/case/Panel'
import { Page, PageHeader } from '@/components/PageHeader'
import { StatusPill } from '@/components/StatusPill'
import type { BrowserSession } from '@/lib/api'
import { useApi } from '@/lib/useApi'
import { PanelSkeleton, RowsSkeleton } from '@/components/Skeleton'

const TONE = { done: 'green', error: 'red', running: 'blue' } as const

/** Browser agent runs on payer portals, with a screenshot for every step (SPEC-009). */
export function BrowserPage() {
  const { data, error, loading } = useApi<BrowserSession[]>('/browser-sessions')
  const [params, setParams] = useSearchParams()
  const rows = data ?? []
  const current = rows.find((r) => String(r.id) === params.get('session')) ?? rows[0]
  return (
    <Page>
      <PageHeader title="Insurer websites" subtitle="Some insurers take requests only on their website. A browser agent signs in, fills the form like a person and saves a screenshot of each step." />
      {error && <p className="text-st-red">{error}</p>}
      {loading && !data && <div className="grid gap-4 lg:grid-cols-[260px_minmax(0,1fr)]"><div className="self-start overflow-hidden rounded-[10px] border border-line bg-white shadow-sm"><RowsSkeleton rows={3} avatar={false} /></div><PanelSkeleton lines={8} /></div>}
      {!loading && !rows.length && <div className="rounded-[10px] border border-line bg-white px-4 py-10 text-center text-ink-3">No website runs yet. Approve a Northwind Health case to start one.</div>}
      {current && (
        <div className="grid gap-4 lg:grid-cols-[240px_minmax(0,1fr)]">
          <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
            {rows.map((r) => (
              <button key={r.id} onClick={() => setParams({ session: String(r.id) })}
                className={`block w-full border-b border-[#efeeea] px-3 py-2.5 text-left last:border-0 ${r.id === current.id ? 'bg-brand-bg' : 'hover:bg-[#fcfcfa]'}`}>
                <div className="flex items-center justify-between text-[13px] font-semibold">
                  <span>Session {r.id}</span>
                  <StatusPill tone={TONE[r.status as keyof typeof TONE] ?? 'gray'}>{r.status}</StatusPill>
                </div>
                <div className="mt-0.5 truncate text-xs text-ink-3"><span className="font-mono">{r.case_id}</span> · {r.portal} · {r.steps.length} steps</div>
              </button>
            ))}
          </div>
          <Panel icon={Globe} title={`${current.case_id} · ${current.patient_name ?? ''}`}
            meta={<Link to={`/cases/${current.case_id}`} className="text-brand hover:underline">Open case</Link>}>
            <BrowserReplay key={current.id} session={current} />
          </Panel>
        </div>
      )}
    </Page>
  )
}
