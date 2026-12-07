import { Activity, CircleCheck, FileWarning, UserCheck, type LucideIcon } from 'lucide-react'

import { ActivityFeed } from '@/components/ActivityFeed'
import { CaseTable } from '@/components/CaseTable'
import { ImportOrdersButton } from '@/components/ImportOrdersButton'
import { Page, PageHeader } from '@/components/PageHeader'
import type { AuditEvent, Case } from '@/lib/api'
import { useApi } from '@/lib/useApi'
import { KpiSkeleton, RowsSkeleton } from '@/components/Skeleton'

function Kpi({ icon: Icon, label, value, note, tone }: { icon: LucideIcon; label: string; value: number | string; note: string; tone?: string }) {
  return (
    <div className="rounded-[10px] border border-line bg-white px-3.5 py-3 shadow-sm">
      <div className="flex items-center gap-1.5 font-medium text-ink-3"><Icon className="size-[15px]" />{label}</div>
      <div className={`mt-1.5 text-2xl font-semibold tracking-tight ${tone ?? ''}`}>{value}</div>
      <div className="mt-0.5 text-[11.5px] text-ink-3">{note}</div>
    </div>
  )
}

const OPEN = (c: Case) => !['approved', 'denied', 'no_auth_needed', 'closed'].includes(c.status)

export function DashboardPage() {
  const cases = useApi<Case[]>('/cases')
  const audit = useApi<AuditEvent[]>('/audit/recent?limit=8')
  const all = cases.data ?? []
  const today = all.filter((c) => new Date(c.created_at).toDateString() === new Date().toDateString()).length
  const count = (s: Case['status']) => all.filter((c) => c.status === s).length

  const refresh = () => {
    void cases.reload()
    void audit.reload()
  }

  return (
    <Page>
      <PageHeader
        title="Prior approvals"
        subtitle="Agents get insurer approval for ordered tests. You only approve before anything is sent."
        actions={<ImportOrdersButton onDone={refresh} />}
      />
      {cases.error && <p className="mb-4 text-st-red">API not reachable: {cases.error}</p>}

      {cases.loading && !cases.data ? <KpiSkeleton /> : <div className="mb-4 grid grid-cols-2 gap-3 md:grid-cols-4">
        <Kpi icon={UserCheck} label="Needs your approval" value={count('needs_review')} note="Agents finished. You check and send." tone="text-st-amber" />
        <Kpi icon={Activity} label="Agents working" value={count('agent_working')} note={`${all.filter(OPEN).length} open cases, +${today} today`} />
        <Kpi icon={CircleCheck} label="Approved" value={count('approved')} note="Insurer said yes" tone="text-st-green" />
        <Kpi icon={FileWarning} label="Missing records" value={count('missing_records') + count('payer_pended')} note="The chart lacks a record the insurer needs" tone="text-st-red" />
      </div>}

      <div className="grid grid-cols-1 gap-4 2xl:grid-cols-[minmax(0,1fr)_360px]">
        <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
          <div className="flex items-center gap-2 border-b border-[#efeeea] px-3.5 py-3 font-semibold">Cases</div>
          {cases.loading && !cases.data ? <RowsSkeleton rows={5} /> : <CaseTable cases={all} />}
        </div>
        <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
          <div className="flex items-center gap-2 border-b border-[#efeeea] px-3.5 py-3 font-semibold">
            <Activity className="size-[15px]" /> What the agents did last
          </div>
          {audit.loading && !audit.data ? <RowsSkeleton rows={5} /> : <ActivityFeed events={audit.data ?? []} />}
        </div>
      </div>
    </Page>
  )
}
