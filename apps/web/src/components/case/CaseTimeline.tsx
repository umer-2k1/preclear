import { Loader2 } from 'lucide-react'

import type { BrowserSession, CaseDetail } from '@/lib/api'
import type { ThreadMsg } from '@/lib/thread'

import { StepCard } from './StepCard'

/** Everything the agents did on a case, as plain cards, with a live line while a run streams (SPEC-014). */
export function CaseTimeline({ messages, c, sessions, running, line }: {
  messages: ThreadMsg[]; c: CaseDetail; sessions: BrowserSession[]; running: boolean; line: string | null
}) {
  const lastPolicy = [...messages].reverse().find((m) => m.card?.kind === 'policy')?.id
  return (
    <div className="relative px-4 pt-4 pb-2">
      <div className="absolute top-6 bottom-6 left-[31px] w-px bg-line" />
      {messages.map((m) => (
        <StepCard key={m.id} m={m} c={c} sessions={sessions} latestPolicy={m.id === lastPolicy} />
      ))}
      {running && (
        <div className="relative flex items-center gap-3 pb-4">
          <div className="z-10 grid size-8 place-items-center rounded-full bg-brand-bg text-brand ring-4 ring-white">
            <Loader2 className="size-4 animate-spin" />
          </div>
          <p className="text-[13.5px] font-medium text-brand">{line ?? 'Starting…'}</p>
        </div>
      )}
      {!running && line && <p className="pb-3 pl-11 text-[12px] text-ink-3">{line}</p>}
    </div>
  )
}
