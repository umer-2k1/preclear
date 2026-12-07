import type { Case } from '@/lib/api'
import { STAGE_DONE, STEPS } from '@/lib/caseStatus'
import { cn } from '@/lib/utils'

/** One small segment per step: done (teal), current (amber), failed (red), future (gray). */
export function StageBar({ c }: { c: Case }) {
  const done = STAGE_DONE[c.stage]
  const failed = c.status === 'denied'
  const finished = ['approved', 'no_auth_needed', 'closed'].includes(c.status)
  return (
    <div className="flex items-center gap-[3px]" title={`${done} of ${STEPS.length} steps`}>
      {STEPS.map((s, i) => (
        <i
          key={s}
          className={cn(
            'block h-[5px] w-3.5 rounded-sm bg-line',
            i < done && 'bg-brand-2',
            i === done && !finished && (failed ? 'bg-red-500' : 'bg-amber-500'),
          )}
        />
      ))}
    </div>
  )
}
