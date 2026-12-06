import { Bot, Cpu, User } from 'lucide-react'

import { EVENT_LABEL } from '@/components/ActivityFeed'
import { tok, usd } from '@/components/audit/CostTable'
import type { ReplayStep } from '@/lib/api'

/** One replay step: an audit event (who did what) or an agent run (model, tokens, tools). */
export function ReplayStepRow({ s, active }: { s: ReplayStep; active: boolean }) {
  const ring = active ? 'border-accent bg-[#f6f8ff]' : 'border-transparent'
  if (s.kind === 'agent_run') {
    return (
      <div className={`rounded-lg border px-3 py-2 ${ring}`}>
        <div className="flex items-center gap-2 text-[13px]">
          <Cpu className="size-3.5 text-violet-600" />
          <b className="font-semibold capitalize">{s.node.replace('_', ' ')} agent</b>
          <span className="text-ink-4">ran</span>
          <span className="ml-auto font-mono text-[11px] text-ink-4">+{s.t.toFixed(1)}s</span>
        </div>
        <div className="mt-1 flex flex-wrap gap-x-3 text-[11px] text-ink-3">
          {s.model && <span className="font-mono">{s.model}</span>}
          {s.tokens_out > 0 && <span>{tok(s.tokens_in)} in / {tok(s.tokens_out)} out</span>}
          {s.cost > 0 && <span>{usd(s.cost)}</span>}
          {s.latency_ms != null && <span>{(s.latency_ms / 1000).toFixed(1)}s</span>}
        </div>
        {s.tool_calls.length > 0 && (
          <div className="mt-1.5 flex flex-wrap gap-1">
            {s.tool_calls.map((c) => (
              <span
                key={c.id}
                className={`rounded border px-1.5 py-0.5 font-mono text-[10.5px] ${c.status === 'ok' ? 'border-line text-ink-3' : 'border-red-200 text-st-red'}`}
              >
                {c.tool}
              </span>
            ))}
          </div>
        )}
      </div>
    )
  }
  const human = !s.actor.endsWith('_agent') && s.actor !== 'payer'
  const Icon = human ? User : Bot
  return (
    <div className={`flex items-center gap-2 rounded-lg border px-3 py-2 text-[13px] ${ring}`}>
      <Icon className={`size-3.5 ${human ? 'text-amber-600' : 'text-ink-4'}`} />
      <b className="font-semibold capitalize">{s.actor.replace('_', ' ')}</b>
      <span className="truncate text-ink">{EVENT_LABEL[s.action] ?? s.action}</span>
      <span className="ml-auto shrink-0 font-mono text-[11px] text-ink-4">+{s.t.toFixed(1)}s</span>
    </div>
  )
}
