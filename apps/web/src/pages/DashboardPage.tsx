import { Activity, CircleCheck, FolderOpen, HelpCircle, Hourglass, UserCheck, Wallet, type LucideIcon } from 'lucide-react'

import { ActivityFeed } from '@/components/ActivityFeed'
import { CaseTable } from '@/components/CaseTable'
import { ImportOrdersButton } from '@/components/ImportOrdersButton'
import { Page, PageHeader } from '@/components/PageHeader'
import { usd } from '@/components/audit/CostTable'
import type { AuditEvent, Case, Costs } from '@/lib/api'
import { useApi } from '@/lib/useApi'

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
  const costs = useApi<Costs>('/costs')
  const perCase = costs.data?.cases.length ? costs.data.cost / costs.data.cases.length : 0
  const all = cases.data ?? []
  const today = all.filter((c) => new Date(c.created_at).toDateString() === new Date().toDateString()).length
  const count = (s: Case['status']) => all.filter((c) => c.status === s).length

  const refresh = () => {
    void cases.reload()
    void audit.reload()
    void costs.reload()
  }

  return (
    <Page>
      <PageHeader
        title="Authorization operations"
        subtitle={`${all.filter(OPEN).length} open cases. ${count('agent_working')} have agents working on them.`}
        actions={<ImportOrdersButton onDone={refresh} />}
      />
      {cases.error && <p className="mb-4 text-st-red">API not reachable: {cases.error}</p>}

      <div className="mb-4 grid grid-cols-2 gap-3 md:grid-cols-4 2xl:grid-cols-7">
        <Kpi icon={FolderOpen} label="Open cases" value={all.filter(OPEN).length} note={`+${today} new today`} />
        <Kpi icon={UserCheck} label="Awaiting review" value={count('needs_review')} note="Human approval gates" tone="text-st-amber" />
        <Kpi icon={Activity} label="Agent working" value={count('agent_working')} note="Running now" />
        <Kpi icon={CircleCheck} label="Approved" value={count('approved')} note="Payer certified (A1)" tone="text-st-green" />
        <Kpi icon={Hourglass} label="Payer pended" value={count('payer_pended')} note="Follow-up agent" />
        <Kpi icon={HelpCircle} label="Payer unknown" value={all.filter((c) => !c.payer).length} note="No coverage on file" />
        <Kpi icon={Wallet} label="Model cost / case" value={costs.data ? usd(perCase) : '–'} note="Estimate (D-024)" />
      </div>

      <div className="grid grid-cols-1 gap-4 2xl:grid-cols-[minmax(0,1fr)_360px]">
        <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
          <div className="flex items-center gap-2 border-b border-[#efeeea] px-3.5 py-3 font-semibold">Authorization cases</div>
          {cases.loading && !cases.data ? <div className="px-4 py-10 text-center text-ink-3">Loading cases…</div> : <CaseTable cases={all} />}
        </div>
        <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
          <div className="flex items-center gap-2 border-b border-[#efeeea] px-3.5 py-3 font-semibold">
            <Activity className="size-[15px]" /> Agent activity
          </div>
          <ActivityFeed events={audit.data ?? []} />
        </div>
      </div>
    </Page>
  )
}
