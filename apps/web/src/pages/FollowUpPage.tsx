import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { Page, PageHeader } from '@/components/PageHeader'
import { StatusPill } from '@/components/StatusPill'
import type { Case } from '@/lib/api'
import { STATUS } from '@/lib/caseStatus'
import { procedureText } from '@/lib/plain'
import { useApi } from '@/lib/useApi'
import { RowsSkeleton } from '@/components/Skeleton'

const ANSWER: Record<string, string> = { A1: 'Approved', A3: 'Denied', A4: 'More info' }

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
      <PageHeader title="Insurer answers" subtitle="What each insurer said. If it asks for more info, an agent writes a reply. If it says no, an agent writes an appeal. You approve both before they go." />
      {error && <p className="text-st-red">{error}</p>}
      <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
        {loading && !data && <RowsSkeleton rows={4} />}
        {!loading && !rows.length && <div className="px-4 py-10 text-center text-ink-3">No insurer answers yet.</div>}
        {rows.map((r) => (
          <Link key={r.id} to={`/cases/${r.case.id}`} className="flex items-center gap-3 border-b border-[#efeeea] px-3.5 py-3 last:border-0 hover:bg-[#fcfcfa]">
            <span title={`Insurer code ${r.review_action_code}`} className={`w-20 shrink-0 rounded border py-0.5 text-center text-xs font-semibold ${CODE[r.review_action_code] ?? 'border-line'}`}>{ANSWER[r.review_action_code] ?? r.review_action_code}</span>
            <div className="min-w-0 flex-1">
              <div className="text-[13px] font-semibold">{r.status} · {r.case.patient_name}</div>
              <div className="truncate text-xs text-ink-3">
                <span className="font-mono">{r.case.id}</span> · {procedureText(r.case)} · {r.case.payer}{r.reason && ` · ${r.reason}`}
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
