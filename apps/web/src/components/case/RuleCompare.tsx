import { Check, X } from 'lucide-react'

import type { Evidence } from '@/lib/api'
import type { RuleResult } from '@/lib/thread'
import { cn } from '@/lib/utils'

const source = (e: Evidence) =>
  e.source_ref.includes('CaseDocument') ? 'Outside record' : e.source_type === 'fhir' ? 'Chart' : 'Doctor note'

/** Each insurer rule next to what the chart says, so a viewer sees what matches and what is missing (SPEC-014). */
export function RuleCompare({ title, results, evidence }: { title?: string | null; results: RuleResult[]; evidence: Evidence[] }) {
  const byId = new Map(evidence.map((e) => [e.id, e]))
  return (
    <div className="mt-2.5 overflow-hidden rounded-lg border border-line">
      <div className="grid grid-cols-[minmax(0,1fr)_28px_minmax(0,1fr)] bg-[#fafaf8] px-3 py-1.5 text-[11px] font-semibold tracking-wide text-ink-4 uppercase">
        <span>The insurer's rule{title ? ` · ${title}` : ''}</span>
        <span />
        <span>What the chart says</span>
      </div>
      {results.map((r, i) => {
        const ok = r.result === 'met'
        const found = r.evidence_ids.map((id) => byId.get(id)).filter((e): e is Evidence => !!e).slice(0, 2)
        return (
          <div key={i} className={cn('border-t border-[#efeeea] px-3 py-2.5', !ok && 'bg-red-50/60')}>
            <div className="grid grid-cols-[minmax(0,1fr)_28px_minmax(0,1fr)] gap-x-1">
              <p className="text-[13px] leading-snug">{r.text}</p>
              <span className={cn('mt-0.5 grid size-5 place-items-center rounded-full', ok ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700')}>
                {ok ? <Check className="size-3" /> : <X className="size-3" />}
              </span>
              <div className="min-w-0">
                {found.length ? found.map((e) => (
                  <div key={e.id} className="mb-1 last:mb-0">
                    <p className="font-serif text-[13px] leading-snug text-neutral-800">“{e.quote ?? e.value}”</p>
                    <p className="text-[10.5px] text-ink-4">{source(e)}</p>
                  </div>
                )) : (
                  <p className="text-[13px] font-medium text-red-700">{r.result === 'unknown' ? 'Not found in the chart' : 'The chart does not show this'}</p>
                )}
              </div>
            </div>
            {r.rationale && <p className={cn('mt-1.5 text-[12px] leading-snug', ok ? 'text-ink-3' : 'text-red-800')}><b className="font-semibold">Why: </b>{r.rationale}</p>}
          </div>
        )
      })}
    </div>
  )
}
