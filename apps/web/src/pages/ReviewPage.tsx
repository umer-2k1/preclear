import { ArrowRight, UserCheck } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Page, PageHeader } from '@/components/PageHeader'
import { StatusPill } from '@/components/StatusPill'
import type { ReviewItem } from '@/lib/api'
import { STATUS } from '@/lib/caseStatus'
import { procedureText } from '@/lib/plain'
import { useApi } from '@/lib/useApi'
import { RowsSkeleton } from '@/components/Skeleton'

const GATE: Record<ReviewItem['gate'], string> = {
  submit: 'Approve the request to send',
  appeal: 'Approve appeal',
  info_reply: 'Approve the reply to the insurer',
  conflict: 'Chart facts disagree: choose one',
  coverage_unknown: 'Confirm the insurance',
}

/** Every open human gate across cases. Agents never pass these alone. */
export function ReviewPage() {
  const { data, error, loading } = useApi<ReviewItem[]>('/reviews?decision=pending')
  const items = data ?? []
  return (
    <Page>
      <PageHeader title="Review queue" subtitle={`${items.length} decisions waiting for a person. Agents stop here and never send without approval.`} />
      {error && <p className="text-st-red">{error}</p>}
      <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
        {loading && !data && <RowsSkeleton rows={4} />}
        {!loading && !items.length && <div className="px-4 py-10 text-center text-ink-3">Nothing to review.</div>}
        {items.map((r) => (
          <Link key={r.id} to={`/cases/${r.case.id}`} className="flex items-center gap-3 border-b border-[#efeeea] px-3.5 py-3 last:border-0 hover:bg-[#fcfcfa]">
            <span className="grid size-7 place-items-center rounded-md bg-amber-100 text-amber-800"><UserCheck className="size-4" /></span>
            <div className="min-w-0 flex-1">
              <div className="text-[13px] font-semibold">{GATE[r.gate] ?? r.gate} · {r.case.patient_name ?? 'Unknown patient'}</div>
              <div className="truncate text-xs text-ink-3">
                <span className="font-mono">{r.case.id}</span> · {procedureText(r.case)} · {r.case.payer ?? 'insurer unknown'}
                {r.comment && ` · ${r.comment}`}
              </div>
            </div>
            <StatusPill tone={STATUS[r.case.status].tone}>{STATUS[r.case.status].label}</StatusPill>
            <ArrowRight className="size-4 text-ink-4" />
          </Link>
        ))}
      </div>
    </Page>
  )
}
