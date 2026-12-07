import type { Coverage } from '@/lib/api'

function Row({ k, v }: { k: string; v: string | null | undefined }) {
  return (
    <div className="flex justify-between gap-3 py-1 text-[12.5px]">
      <span className="text-ink-3">{k}</span>
      <span className="text-right">{v ?? '—'}</span>
    </div>
  )
}

/** Insurance in plain words; the 270/271 detail is one click away (SPEC-014). */
export function CoverageCard({ payer, coverage }: { payer: string | null; coverage: Coverage | null }) {
  return (
    <div className="px-3.5 py-3">
      <div className="font-medium">{payer ?? 'No insurance on file'}</div>
      {coverage && (
        <div className="mt-2 border-t border-[#efeeea] pt-1.5">
          <Row k="Plan active" v={coverage.active === null ? 'Not confirmed' : coverage.active ? 'Yes' : 'No'} />
          <Row k="Needs approval" v={{ required: 'Yes, before the test', not_required: 'No', unknown: 'Not clear, a person checks' }[coverage.decision]} />
          <Row k="Checked" v={new Date(coverage.checked_at).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })} />
          <details className="mt-1.5 text-[12px]">
            <summary className="cursor-pointer text-ink-4">Technical details</summary>
            <Row k="Eligibility check" v="X12 270/271 through Stedi (test mode)" />
            <Row k="Plan in the 271" v={coverage.plan} />
            <Row k="Member" v={coverage.member_id && `${coverage.member_id}${coverage.test_member ? ' (test member)' : ''}`} />
            <Row k="Control number" v={coverage.stedi_control_number} />
            <Row k="Rule source" v={coverage.rule_source} />
          </details>
        </div>
      )}
    </div>
  )
}
