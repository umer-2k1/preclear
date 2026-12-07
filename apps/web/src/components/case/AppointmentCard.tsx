import { CalendarCheck } from 'lucide-react'

import type { Appointment } from '@/lib/api'

const when = (iso: string) =>
  new Date(iso).toLocaleString('en-US', { weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZone: 'America/Chicago' })

/** The scheduling agent's booking after an approval (SPEC-013). */
export function AppointmentCard({ a }: { a: Appointment }) {
  const booked = a.status === 'booked'
  return (
    <div className={`mb-4 flex items-start gap-2.5 rounded-lg border px-3.5 py-2.5 text-[13px] ${booked ? 'border-emerald-300 bg-emerald-50 text-emerald-900' : 'border-amber-300 bg-amber-50 text-amber-900'}`}>
      <CalendarCheck className="mt-0.5 size-4 shrink-0" />
      <div>
        <b className="font-semibold">{booked ? 'Procedure booked' : 'Slot proposed'} · {a.service}</b> · {when(a.start)} (clinic time)
        <div className="mt-0.5 font-mono text-[11px] opacity-75">
          {a.ehr_ref ? `${a.ehr_ref.replace('hapi:', 'EHR ')}` : 'Not in the EHR yet'}{a.auth ? ` · auth ${a.auth}` : ''}{a.note ? ` · ${a.note}` : ''}
        </div>
      </div>
    </div>
  )
}
