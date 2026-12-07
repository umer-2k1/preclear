import { Database, FileText, User } from 'lucide-react'

import type { Evidence } from '@/lib/api'

const SOURCE = {
  fhir: { label: 'FHIR', Icon: Database },
  document: { label: 'Note', Icon: FileText },
  human: { label: 'Staff', Icon: User },
} as const

/** Every fact with its source; note facts show the exact quote. */
export function EvidenceList({ items }: { items: Evidence[] }) {
  if (!items.length) return <div className="px-4 py-8 text-center text-ink-3">No evidence yet. The Evidence agent runs after coverage.</div>
  return (
    <ul>
      {items.map((e) => {
        const s = SOURCE[e.source_type]
        return (
          <li key={e.id} className="grid grid-cols-[150px_minmax(0,1fr)] gap-3 border-b border-[#efeeea] px-3.5 py-2.5 last:border-0">
            <div className="text-xs font-medium text-ink-3">{e.label}</div>
            <div className="min-w-0">
              <div>{e.value}</div>
              {e.quote && (
                <blockquote className="mt-1 border-l-2 border-brand-2 pl-2 text-xs text-neutral-600 italic">“{e.quote}”</blockquote>
              )}
              <div className="mt-1 flex items-center gap-1 font-mono text-[10.5px] text-ink-4">
                <s.Icon className="size-3" /> {s.label} · {e.source_ref}
              </div>
            </div>
          </li>
        )
      })}
    </ul>
  )
}
