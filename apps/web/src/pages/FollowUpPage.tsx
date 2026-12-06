import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Page, PageHeader } from '@/components/PageHeader'
import { StatusPill } from '@/components/StatusPill'
import type { Case } from '@/lib/api'
import { STATUS } from '@/lib/caseStatus'
import { useApi } from '@/lib/useApi'

type PayerResponse = {
  id: number
  status: string
  review_action_code: 'A1' | 'A3' | 'A4' | string
  reason: string | null
  created_at: string
  channel: string
  auth_ref: string | null
  case: Case
}

const CODE: Record<string, string> = {
  A1: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  A3: 'bg-red-50 text-red-800 border-red-200',
  A4: 'bg-amber-50 text-amber-800 border-amber-200',
}

/** Every payer answer (X12 306 review action) and where each case stands now. */
export function FollowUpPage() {
  const { data, error, loading } = useApi<PayerResponse[]>('/payer-responses')
  const rows = data ?? []
  return (
    <Page>
      <PageHeader title="Payer follow-up" subtitle="Payer answers from the PAS API (mock payer). Pended cases get a reply; denied cases get an appeal. Both need human approval." />
      {error && <p className="text-st-red">{error}</p>}
      <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
        {loading && !data && <div className="px-4 py-10 text-center text-ink-3">Loading…</div>}
        {!loading && !rows.length && <div className="px-4 py-10 text-center text-ink-3">No payer answers yet.</div>}
        {rows.map((r) => (
          <Link key={r.id} to={`/cases/${r.case.id}`} className="flex items-center gap-3 border-b border-[#efeeea] px-3.5 py-3 last:border-0 hover:bg-[#fcfcfa]">
            <span className={`w-12 shrink-0 rounded border py-0.5 text-center font-mono text-xs font-semibold ${CODE[r.review_action_code] ?? 'border-line'}`}>{r.review_action_code}</span>
            <div className="min-w-0 flex-1">
              <div className="text-[13px] font-semibold">{r.status} · {r.case.patient_name}</div>
              <div className="truncate text-xs text-ink-3">
                <span className="font-mono">{r.case.id}</span> · {r.case.service_display} · {r.case.payer}{r.reason && ` · ${r.reason}`}
              </div>
            </div>
            <span className="hidden font-mono text-[11px] text-ink-4 md:block">{r.auth_ref}</span>
            <StatusPill tone={STATUS[r.case.status].tone}>{STATUS[r.case.status].label}</StatusPill>
            <ArrowRight className="size-4 text-ink-4" />
          </Link>
        ))}
      </div>
    </Page>
  )
}
