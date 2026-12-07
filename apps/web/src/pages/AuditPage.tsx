import { Pause, Play, RotateCcw, ScrollText, Wallet } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import { CostTable, tok, usd } from '@/components/audit/CostTable'
import { ReplayStepRow } from '@/components/audit/ReplayStepRow'
import { Panel } from '@/components/case/Panel'
import { Page, PageHeader } from '@/components/PageHeader'
import type { Costs, Replay } from '@/lib/api'
import { useApi } from '@/lib/useApi'
import { KpiSkeleton, PanelSkeleton, RowsSkeleton } from '@/components/Skeleton'

const STEP_MS = 700

/** Step through one case's audit trail, with token and cost totals (SPEC-011). */
export function AuditPage() {
  const [params, setParams] = useSearchParams()
  const costs = useApi<Costs>('/costs')
  const caseId = params.get('case') ?? costs.data?.cases[0]?.case_id ?? null
  return (
    <Page>
      <PageHeader title="Audit replay" subtitle="Every agent step and person decision, in order. Costs are estimates at list price." />
      {costs.error && <p className="text-st-red">{costs.error}</p>}
      {costs.loading && !costs.data && <KpiSkeleton />}
      {costs.data && (
        <div className="mb-4 grid grid-cols-2 gap-3 md:grid-cols-4">
          <Kpi label="Agent runs" value={String(costs.data.runs)} />
          <Kpi label="Words read / written (tokens)" value={`${tok(costs.data.tokens_in)} / ${tok(costs.data.tokens_out)}`} />
          <Kpi label="Agent time" value={`${(costs.data.latency_ms / 1000).toFixed(0)}s`} />
          <Kpi label="AI cost (estimate)" value={usd(costs.data.cost)} />
        </div>
      )}
      <div className="grid gap-4 lg:grid-cols-[260px_minmax(0,1fr)]">
        <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
          {costs.loading && !costs.data && <RowsSkeleton rows={5} avatar={false} />}
          {costs.data?.cases.map((c) => (
            <button
              key={c.case_id}
              onClick={() => setParams({ case: c.case_id })}
              className={`flex w-full items-center justify-between border-b border-[#efeeea] px-3 py-2.5 text-left text-[13px] last:border-0 ${c.case_id === caseId ? 'bg-brand-bg font-semibold' : 'hover:bg-[#fcfcfa]'}`}
            >
              <span className="font-mono">{c.case_id}</span>
              <span className="font-mono text-[11px] text-ink-3">{c.runs} runs · {usd(c.cost)}</span>
            </button>
          ))}
        </div>
        {caseId ? <CaseReplay key={caseId} caseId={caseId} /> : costs.loading ? <PanelSkeleton lines={8} /> : <div className="text-ink-3">No agent runs yet.</div>}
      </div>
      {costs.data && (
        <div className="mt-4">
          <Panel icon={Wallet} title="Cost by agent, all cases">
            <div className="px-3.5 pb-3"><CostTable rows={costs.data.by_node} /></div>
          </Panel>
        </div>
      )}
    </Page>
  )
}

function Kpi({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-[10px] border border-line bg-white px-3.5 py-3 shadow-sm">
      <div className="text-[11px] text-ink-3">{label}</div>
      <div className="mt-0.5 font-mono text-lg font-semibold">{value}</div>
    </div>
  )
}

function CaseReplay({ caseId }: { caseId: string }) {
  const { data, error } = useApi<Replay>(`/cases/${caseId}/replay`)
  const steps = data?.steps ?? []
  const [shown, setShown] = useState<number | null>(null)
  const [playing, setPlaying] = useState(false)
  const n = shown ?? steps.length

  useEffect(() => {
    if (!playing) return
    if (n >= steps.length) {
      setPlaying(false)
      return
    }
    const id = setTimeout(() => setShown(n + 1), STEP_MS)
    return () => clearTimeout(id)
  }, [playing, n, steps.length])

  if (error) return <p className="text-st-red">{error}</p>
  if (!data) return <PanelSkeleton lines={8} />
  const play = () => {
    if (n >= steps.length) setShown(0)
    setPlaying(true)
  }
  return (
    <Panel
      icon={ScrollText}
      title={`${data.case.id} · ${data.case.patient_name ?? 'Unknown patient'}`}
      meta={<Link to={`/cases/${caseId}`} className="text-brand hover:underline">Open case</Link>}
    >
      <div className="flex items-center gap-2 border-b border-[#efeeea] px-3.5 pb-3">
        <button onClick={playing ? () => setPlaying(false) : play} className="flex items-center gap-1.5 rounded-md bg-brand px-2.5 py-1 text-xs font-semibold text-white">
          {playing ? <Pause className="size-3.5" /> : <Play className="size-3.5" />} {playing ? 'Pause' : 'Replay'}
        </button>
        <button onClick={() => { setPlaying(false); setShown(null) }} className="flex items-center gap-1 rounded-md border border-line px-2 py-1 text-xs" title="Show all steps">
          <RotateCcw className="size-3.5" /> All
        </button>
        <input
          type="range"
          min={0}
          max={steps.length}
          value={n}
          onChange={(e) => { setPlaying(false); setShown(Number(e.target.value)) }}
          className="flex-1 accent-[var(--color-brand)]"
          aria-label="Replay position"
        />
        <span className="w-14 text-right font-mono text-[11px] text-ink-3">{n} / {steps.length}</span>
      </div>
      <div className="max-h-[560px] space-y-1 overflow-y-auto px-2 py-2">
        {steps.slice(0, n).map((s, i) => <ReplayStepRow key={`${s.kind}-${s.id}`} s={s} active={playing && i === n - 1} />)}
      </div>
      <div className="border-t border-[#efeeea] px-3.5 py-2.5">
        <CostTable rows={data.totals.by_node} />
      </div>
    </Panel>
  )
}
