import { CircleCheck, CircleHelp, CircleX } from 'lucide-react'

import type { Evidence, Requirement } from '@/lib/api'

const RESULT = {
  met: { label: 'Met', Icon: CircleCheck, cls: 'text-st-green', bg: 'bg-st-green-bg' },
  not_met: { label: 'Not met', Icon: CircleX, cls: 'text-st-red', bg: 'bg-st-red-bg' },
  unknown: { label: 'Unknown', Icon: CircleHelp, cls: 'text-st-amber', bg: 'bg-st-amber-bg' },
} as const

/** Payer criteria with result, rationale and the evidence each one cites. */
export function CriteriaChecklist({ items, evidence }: { items: Requirement[]; evidence: Evidence[] }) {
  if (!items.length) return <div className="px-4 py-8 text-center text-ink-3">No criteria yet. The Policy agent runs after evidence.</div>
  const byId = new Map(evidence.map((e) => [e.id, e]))
  return (
    <ul>
      {items.map((r) => {
        const s = RESULT[r.result]
        return (
          <li key={r.id} className="flex gap-2.5 border-b border-[#efeeea] px-3.5 py-2.5 last:border-0">
            <s.Icon className={`mt-0.5 size-4 shrink-0 ${s.cls}`} />
            <div className="min-w-0 flex-1">
              <div className="flex items-start gap-2">
                <span className="flex-1 text-[13px]">{r.text}</span>
                <span className={`shrink-0 rounded px-1.5 py-0.5 text-[11px] font-medium ${s.bg} ${s.cls}`}>{s.label}</span>
              </div>
              {r.rationale && <p className="mt-0.5 text-xs text-ink-3">{r.rationale}</p>}
              {r.evidence_ids.map((id) => {
                const e = byId.get(id)
                if (!e) return null
                return (
                  <p key={id} className="mt-1 border-l-2 border-brand-2 pl-2 text-xs text-neutral-600">
                    <span className="font-medium">{e.label}:</span> {e.quote ? `“${e.quote}”` : e.value}
                  </p>
                )
              })}
            </div>
          </li>
        )
      })}
    </ul>
  )
}
