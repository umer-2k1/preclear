import { CoverageBadge } from '@/components/CoverageBadge'
import type { Coverage } from '@/lib/api'

function Row({ k, v }: { k: string; v: string | null | undefined }) {
  return (
    <div className="flex justify-between gap-3 py-1 text-[12.5px]">
      <span className="text-ink-3">{k}</span>
      <span className="text-right">{v ?? '—'}</span>
    </div>
  )
}

/** Coverage agent result: 271 facts, decision and the rule behind it. */
export function CoverageCard({ payer, coverage }: { payer: string | null; coverage: Coverage | null }) {
  return (
    <div className="px-3.5 py-3">
      <div className="font-medium">{payer ?? 'Payer unknown'}</div>
      <CoverageBadge coverage={coverage} />
      {coverage && (
        <div className="mt-2.5 border-t border-[#efeeea] pt-2">
          <Row k="Decision" v={coverage.reason} />
          <Row k="Plan (271)" v={coverage.plan} />
          <Row k="Clearinghouse payer" v={coverage.payer_name} />
          <Row k="Member" v={coverage.member_id && `${coverage.member_id}${coverage.test_member ? ' (Stedi test member)' : ''}`} />
          <Row k="Control number" v={coverage.stedi_control_number} />
          <Row k="Rule source" v={coverage.rule_source} />
          {coverage.pa_hints.map((h) => (
            <p key={h} className="mt-1 rounded bg-st-amber-bg px-2 py-1 text-[11.5px] text-st-amber">{h}</p>
          ))}
        </div>
      )}
    </div>
  )
}
