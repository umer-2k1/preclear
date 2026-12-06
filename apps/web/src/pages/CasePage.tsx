import { Activity, ArrowLeft, FileSearch, ShieldCheck } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'

import { ActivityFeed } from '@/components/ActivityFeed'
import { CoverageCard } from '@/components/case/CoverageCard'
import { EvidenceList } from '@/components/case/EvidenceList'
import { Panel } from '@/components/case/Panel'
import { Page } from '@/components/PageHeader'
import { StageBar } from '@/components/StageBar'
import { StatusPill } from '@/components/StatusPill'
import type { CaseDetail } from '@/lib/api'
import { STATUS, sourceOf } from '@/lib/caseStatus'
import { useApi } from '@/lib/useApi'

export function CasePage() {
  const { id = '' } = useParams()
  const { data: c, error } = useApi<CaseDetail>(`/cases/${id}`)

  if (error) return <Page><p className="text-st-red">Could not load {id}: {error}</p></Page>
  if (!c) return <Page><p className="text-ink-3">Loading {id}…</p></Page>

  const noteFacts = c.evidence.filter((e) => e.source_type === 'document').length
  return (
    <Page>
      <Link to="/cases" className="mb-3 inline-flex items-center gap-1 text-xs text-ink-3 hover:text-neutral-900">
        <ArrowLeft className="size-3.5" /> Cases
      </Link>
      <div className="mb-4.5 flex flex-wrap items-end gap-3">
        <div>
          <div className="font-mono text-xs text-ink-3">{c.id} · {sourceOf(c.source_order_ref).toUpperCase()}</div>
          <h1 className="text-xl font-semibold tracking-tight">{c.patient_name ?? 'Unknown patient'}</h1>
          <p className="mt-0.5 text-ink-3">
            {c.service_display ?? c.service_code}
            {/^\d{5}$/.test(c.service_code) && <span className="ml-1.5 font-mono text-xs">CPT {c.service_code}</span>}
            {c.diagnosis_codes.length > 0 && <span className="ml-1.5 font-mono text-xs">· {c.diagnosis_codes.join(', ')}</span>}
          </p>
        </div>
        <div className="ml-auto flex items-center gap-3">
          <StageBar c={c} />
          <StatusPill tone={STATUS[c.status].tone}>{STATUS[c.status].label}</StatusPill>
        </div>
      </div>
      {c.next_action && (
        <div className="mb-4 rounded-lg border border-line bg-white px-3.5 py-2.5 text-[13px]">
          <span className="text-ink-3">Next action:</span> <b className="font-semibold">{c.next_action}</b>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[1fr_360px]">
        <Panel icon={FileSearch} title="Evidence" meta={`${c.evidence.length} facts · ${noteFacts} quoted from notes`}>
          <EvidenceList items={c.evidence} />
        </Panel>
        <div className="flex flex-col gap-4">
          <Panel icon={ShieldCheck} title="Coverage">
            <CoverageCard payer={c.payer} coverage={c.coverage} />
          </Panel>
          <Panel icon={Activity} title="Audit trail" meta={`${c.audit.length} events`}>
            <ActivityFeed events={[...c.audit].reverse()} />
          </Panel>
        </div>
      </div>
    </Page>
  )
}
