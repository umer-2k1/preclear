import { useNavigate } from 'react-router-dom'

import { CoverageBadge } from '@/components/CoverageBadge'
import { StageBar } from '@/components/StageBar'
import { StatusPill } from '@/components/StatusPill'
import type { Case } from '@/lib/api'
import { STATUS, avatarColor, initials, sourceOf } from '@/lib/caseStatus'

/** Columns that only show on wide screens, so the table fits without a sideways scroll. */
const HIDE: Record<string, string> = { Progress: 'hidden 2xl:table-cell', 'Next action': 'hidden 2xl:table-cell' }

export function CaseTable({ cases }: { cases: Case[] }) {
  const nav = useNavigate()
  if (!cases.length) {
    return <div className="px-4 py-10 text-center text-ink-3">No cases yet. Use “Import orders” to read new orders from the EHR.</div>
  }
  return (
    <div className="overflow-x-auto"><table className="w-full border-collapse text-[13px]">
      <thead>
        <tr className="bg-[#fbfbfa] text-left text-[11.5px] text-ink-3">
          {['Case', 'Patient', 'Service', 'Payer', 'Progress', 'Status', 'Next action'].map((h) => (
            <th key={h} className={`border-b border-[#efeeea] px-3.5 py-2.5 font-medium ${HIDE[h] ?? ''}`}>{h}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {cases.map((c) => (
          <tr key={c.id} onClick={() => nav(`/cases/${c.id}`)} className="cursor-pointer border-b border-[#efeeea] last:border-0 hover:bg-[#fcfcfa]">
            <td className="px-3.5 py-2.5 font-mono text-xs whitespace-nowrap">
              {c.id}
              <div className="mt-0.5 text-[10.5px] text-ink-4 uppercase">{sourceOf(c.source_order_ref)}</div>
            </td>
            <td className="px-3.5 py-2.5">
              <div className="flex items-center gap-2.5">
                <div className="grid size-6.5 shrink-0 place-items-center rounded-full text-[11px] font-semibold text-white" style={{ background: avatarColor(c.patient_ref) }}>
                  {initials(c.patient_name)}
                </div>
                <span className="font-semibold whitespace-nowrap">{c.patient_name ?? 'Unknown patient'}</span>
              </div>
            </td>
            <td className="max-w-64 px-3.5 py-2.5">
              <div className="truncate">{c.service_display ?? c.service_code}</div>
              <span className="rounded bg-st-gray-bg px-1.5 font-mono text-[11px] text-neutral-600">
                {/^\d{5}$/.test(c.service_code) ? `CPT ${c.service_code}` : 'no CPT'}
              </span>
            </td>
            <td className="px-3.5 py-2.5 whitespace-nowrap">
              {c.payer ?? <span className="text-st-amber">Unknown</span>}
              <CoverageBadge coverage={c.coverage} />
            </td>
            <td className={`px-3.5 py-2.5 ${HIDE.Progress}`}><StageBar c={c} /></td>
            <td className="px-3.5 py-2.5"><StatusPill tone={STATUS[c.status].tone}>{STATUS[c.status].label}</StatusPill></td>
            <td className={`px-3.5 py-2.5 text-neutral-600 ${HIDE['Next action']}`}>{c.next_action ?? '-'}</td>
          </tr>
        ))}
      </tbody>
    </table></div>
  )
}
