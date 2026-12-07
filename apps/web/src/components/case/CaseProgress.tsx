import { Check } from 'lucide-react'

import type { Case } from '@/lib/api'
import { currentStep, STEPS } from '@/lib/plain'
import { cn } from '@/lib/utils'

/** Nine plain steps, from the doctor's order to the booked test (SPEC-014). */
export function CaseProgress({ c, live }: { c: Case; live: boolean }) {
  const at = currentStep(c)
  const failed = c.status === 'denied' || c.status === 'missing_records'
  return (
    <ol className="flex gap-1.5">
      {STEPS.map((s, i) => {
        const done = i < at
        const now = i === at
        return (
          <li key={s} className="min-w-0 flex-1">
            <div className={cn('h-1.5 rounded-full bg-line', done && 'bg-emerald-500',
              now && (failed ? 'bg-red-500' : 'bg-amber-500'), now && live && 'animate-pulse')} />
            <div className={cn('mt-1.5 flex items-center gap-1 truncate text-[11.5px] text-ink-4',
              done && 'text-emerald-700', now && (failed ? 'font-semibold text-red-700' : 'font-semibold text-amber-800'))}>
              {done && <Check className="size-3 shrink-0" />}{s}
            </div>
          </li>
        )
      })}
    </ol>
  )
}
