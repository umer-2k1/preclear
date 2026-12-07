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
  'intake.case_created': 'opened a case for a new order',
  'coverage.eligibility_checked': 'checked the insurance plan',
  'coverage.decided': 'checked if the insurer must approve',
  'evidence.collected': 'read the patient chart',
  'policy.matched': 'compared the chart with the insurer rules',
  'request.prepared': 'wrote the request to the insurer',
  'review.decided': 'reviewed the request',
  'submission.sent': 'sent the request to the insurer',
  'payer.responded': 'got the insurer answer',
  'followup.drafted': 'wrote a reply to the insurer',
  'document.added': 'added an outside record',
  'browser.session': 'filled the insurer website form',
  'appointment.booked': 'booked the test for the patient',
}

/** Agent names as the case timeline shows them (SPEC-014). */
const AGENT: Record<string, string> = {
  intake_agent: 'Intake agent', coverage_agent: 'Insurance agent', evidence_agent: 'Chart agent',
  policy_agent: 'Rules agent', prepare_agent: 'Request agent', submit_agent: 'Submit agent',
  followup_agent: 'Follow-up agent', scheduling_agent: 'Scheduling agent', payer: 'Insurer',
}
const who = (actor: string) => AGENT[actor] ?? 'You'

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
            <b className="font-semibold">{who(e.actor)}</b> {EVENT_LABEL[e.action] ?? e.action}{' '}
            <span className="font-mono text-xs">{e.case_id}</span>
            {typeof e.detail.service === 'string' && <span className="text-ink-3"> · {e.detail.service}</span>}
            <div className="mt-0.5 text-[11px] text-ink-4">
              {ago(e.created_at)}
              {typeof e.detail.met === 'number' && ` · ${e.detail.met} rules met, ${Number(e.detail.not_met) + Number(e.detail.unknown)} missing`}
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
