import { FilePlus2, FileSearch, Inbox, ListChecks, ShieldCheck } from 'lucide-react'

import type { AuditEvent } from '@/lib/api'

function ago(iso: string) {
  const s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000)
  if (s < 60) return 'just now'
  if (s < 3600) return `${Math.floor(s / 60)} min ago`
  if (s < 86400) return `${Math.floor(s / 3600)} h ago`
  return `${Math.floor(s / 86400)} d ago`
}

export const EVENT_LABEL: Record<string, string> = {
  'intake.case_created': 'created case from a new order',
  'coverage.eligibility_checked': 'checked eligibility with Stedi (270/271)',
  'coverage.decided': 'decided prior auth need',
  'evidence.collected': 'collected chart evidence',
  'policy.matched': 'checked payer policy criteria',
  'request.prepared': 'prepared the PAS request',
  'review.decided': 'decided a human approval',
  'submission.sent': 'sent to the payer',
  'payer.responded': 'answered',
  'followup.drafted': 'drafted a payer follow-up',
  'document.added': 'added an outside record',
  'browser.session': 'ran the browser agent on the payer portal',
  'appointment.booked': 'booked the procedure in the EHR',
}

const ICON = { intake: FilePlus2, coverage: ShieldCheck, evidence: FileSearch, policy: ListChecks } as const

export function ActivityFeed({ events }: { events: AuditEvent[] }) {
  if (!events.length) return <div className="px-3.5 py-6 text-center text-ink-3">No agent activity yet.</div>
  return (
    <div className="flex flex-col">
      {events.map((e) => (
        <div key={e.id} className="flex gap-2.5 border-b border-[#efeeea] px-3.5 py-2.5 last:border-0">
          <div className="grid size-6.5 shrink-0 place-items-center rounded-md bg-brand-bg text-brand">
            {(() => {
              const Icon = ICON[e.action.split('.')[0] as keyof typeof ICON] ?? Inbox
              return <Icon className="size-3.5" />
            })()}
          </div>
          <div className="leading-snug">
            <b className="font-semibold capitalize">{e.actor.replace('_', ' ')}</b> {EVENT_LABEL[e.action] ?? e.action}{' '}
            <span className="font-mono text-xs">{e.case_id}</span>
            {typeof e.detail.service === 'string' && <span className="text-ink-3"> · {e.detail.service}</span>}
            <div className="mt-0.5 text-[11px] text-ink-4">
              {ago(e.created_at)}
              {typeof e.detail.source === 'string' && ` · ${e.detail.source}`}
              {typeof e.detail.decision === 'string' && ` · ${e.detail.decision.replace('_', ' ')}`}
              {typeof e.detail.note_facts === 'number' && ` · ${e.detail.note_facts} note facts`}
              {typeof e.detail.met === 'number' && ` · ${e.detail.met} met, ${Number(e.detail.not_met) + Number(e.detail.unknown)} gaps`}
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
