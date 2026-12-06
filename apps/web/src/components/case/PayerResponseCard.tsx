import type { AuditEvent } from '@/lib/api'

const TONE: Record<string, string> = {
  A1: 'border-emerald-300 bg-emerald-50 text-emerald-900',
  A3: 'border-red-300 bg-red-50 text-red-900',
  A4: 'border-amber-300 bg-amber-50 text-amber-900',
}

/** Latest payer answer (X12 306 review action) from the audit trail. */
export function PayerResponseCard({ audit }: { audit: AuditEvent[] }) {
  const last = [...audit].reverse().find((e) => e.action === 'payer.responded')
  if (!last) return null
  const d = last.detail as { review_action?: string; display?: string; reason?: string | null; preAuthRef?: string; channel?: string }
  return (
    <div className={`mb-4 rounded-lg border px-3.5 py-2.5 text-[13px] ${TONE[d.review_action ?? ''] ?? 'border-line bg-white'}`}>
      <b className="font-semibold">Payer response · {d.review_action} {d.display}</b>
      {d.reason && <span> · {d.reason}</span>}
      <div className="mt-0.5 font-mono text-[11px] opacity-75">Auth ref {d.preAuthRef} · via {d.channel === 'portal' ? 'payer portal' : 'PAS API (mock payer)'}</div>
    </div>
  )
}
