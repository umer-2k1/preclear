import { ShieldAlert, ShieldCheck, ShieldQuestion } from 'lucide-react'

import type { Coverage } from '@/lib/api'

const DECISION = {
  required: { label: 'Needs approval', cls: 'text-st-blue', Icon: ShieldAlert },
  not_required: { label: 'No approval needed', cls: 'text-st-green', Icon: ShieldCheck },
  unknown: { label: 'Approval rule unknown', cls: 'text-st-amber', Icon: ShieldQuestion },
} as const

/** One-line eligibility result under the payer name. */
export function CoverageBadge({ coverage }: { coverage: Coverage | null }) {
  if (!coverage) return <div className="mt-0.5 text-[11px] text-ink-4">Eligibility not checked</div>
  const d = DECISION[coverage.decision]
  const active = coverage.active === true ? 'Plan active' : coverage.active === false ? 'Plan inactive' : null
  return (
    <div className="mt-0.5 flex items-center gap-1 text-[11px] whitespace-nowrap" title={coverage.reason}>
      <d.Icon className={`size-3 ${d.cls}`} />
      <span className={`font-medium ${d.cls}`}>{d.label}</span>
      {active && <span className="text-ink-4">· {active}{coverage.plan ? ` · ${coverage.plan}` : ''}</span>}
    </div>
  )
}
