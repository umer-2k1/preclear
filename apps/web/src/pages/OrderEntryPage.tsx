import { CheckCircle2, Loader2, PenLine, Stethoscope } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { Panel } from '@/components/case/Panel'
import { Page, PageHeader } from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { postJson, type EhrDirectory, type EhrPatient, type SignedOrder } from '@/lib/api'
import { avatarColor, initials } from '@/lib/caseStatus'
import { useApi } from '@/lib/useApi'

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="text-[11px] font-semibold uppercase tracking-wide text-ink-4">{label}</div>
      <div className="mt-0.5 text-[13px]">{children}</div>
    </div>
  )
}

/** The doctor's side: a small demo EHR where an order is signed (SPEC-013). Preclear takes it from there. */
export function OrderEntryPage() {
  const { data, error } = useApi<EhrDirectory>('/ehr/patients')
  const [mrn, setMrn] = useState<string | null>(null)
  const [cpt, setCpt] = useState('')
  const [reason, setReason] = useState('')
  const [busy, setBusy] = useState(false)
  const [signed, setSigned] = useState<SignedOrder | null>(null)
  const [fail, setFail] = useState<string | null>(null)

  const patients = data?.patients ?? []
  const p: EhrPatient | undefined = patients.find((x) => x.mrn === mrn) ?? patients[0]

  useEffect(() => {
    if (!p) return
    setCpt(p.cpt)
    setReason(`${p.dx} (${p.icd}). Please obtain prior authorization.`)
    setSigned(null)
    setFail(null)
  }, [p?.mrn]) // eslint-disable-line react-hooks/exhaustive-deps

  const sign = async () => {
    if (!p) return
    setBusy(true)
    setFail(null)
    try {
      setSigned(await postJson<SignedOrder>('/ehr/orders', { mrn: p.mrn, cpt, reason }))
    } catch (e) {
      setFail(String(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <Page>
      <PageHeader title="Order entry"
        subtitle="Demo EHR, the doctor's side. A signed order goes to the EHR (HAPI FHIR). Preclear's intake agent picks it up as a new case." />
      {error && <p className="text-st-red">{error}</p>}
      {p && (
        <div className="grid gap-4 lg:grid-cols-[260px_minmax(0,1fr)]">
          <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
            {patients.map((x) => (
              <button key={x.mrn} onClick={() => setMrn(x.mrn)}
                className={`flex w-full items-center gap-2.5 border-b border-[#efeeea] px-3 py-2.5 text-left last:border-0 ${x.mrn === p.mrn ? 'bg-brand-bg' : 'hover:bg-[#fcfcfa]'}`}>
                <span className="grid size-7 shrink-0 place-items-center rounded-full text-[11px] font-semibold text-white"
                  style={{ background: avatarColor(x.mrn) }}>{initials(x.name)}</span>
                <span className="min-w-0">
                  <span className="block text-[13px] font-semibold">{x.name}</span>
                  <span className="block truncate text-xs text-ink-3">{x.mrn} · {x.dx}</span>
                </span>
              </button>
            ))}
          </div>

          <div className="flex flex-col gap-4">
            <Panel icon={Stethoscope} title={`${p.name} · chart`} meta={<span className="font-mono">{p.mrn}</span>}>
              <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
                <Field label="Date of birth">{p.birth}</Field>
                <Field label="Sex">{p.gender}</Field>
                <Field label="Insurance">{p.payer} {p.plan}</Field>
                <Field label="Member ID"><span className="font-mono">{p.member}</span></Field>
                <Field label="Problem">{p.dx} <span className="font-mono text-ink-3">{p.icd}</span></Field>
                <Field label="Ordering provider">{p.requester}</Field>
              </div>
            </Panel>

            <Panel icon={PenLine} title="New order">
              <div className="flex flex-col gap-3">
                <label className="text-[13px]">
                  <span className="mb-1 block font-medium">Procedure</span>
                  <select value={cpt} onChange={(e) => setCpt(e.target.value)}
                    className="w-full rounded-md border border-line bg-white px-2.5 py-1.5">
                    {data?.procedures.map((x) => <option key={x.cpt} value={x.cpt}>{x.display} (CPT {x.cpt})</option>)}
                  </select>
                </label>
                <label className="text-[13px]">
                  <span className="mb-1 block font-medium">Reason for order</span>
                  <textarea value={reason} onChange={(e) => setReason(e.target.value)} rows={3}
                    className="w-full rounded-md border border-line bg-white px-2.5 py-1.5" />
                </label>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-ink-3">Signed by {p.requester}</span>
                  <Button size="sm" className="ml-auto bg-neutral-900 text-white hover:bg-neutral-800" onClick={sign} disabled={busy || !cpt}>
                    {busy ? <Loader2 className="animate-spin" /> : <PenLine />} {busy ? 'Signing and sending…' : 'Sign order'}
                  </Button>
                </div>
                {fail && <p className="text-[13px] text-st-red">{fail}</p>}
                {signed && (
                  <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2.5 text-[13px] text-emerald-900">
                    <div className="flex items-center gap-1.5 font-semibold"><CheckCircle2 className="size-4" /> Order signed in the EHR</div>
                    <div className="mt-1">
                      <span className="font-mono">{signed.order_ref.replace('hapi:', '')}</span>
                      {signed.case_id
                        ? <> · Preclear intake created case <Link to={`/cases/${signed.case_id}`} className="font-semibold underline">{signed.case_id}</Link>. Open it and press Run agents.</>
                        : <> · Intake did not create a case ({signed.intake}{signed.reason ? `: ${signed.reason}` : ''}).</>}
                    </div>
                  </div>
                )}
              </div>
            </Panel>
          </div>
        </div>
      )}
    </Page>
  )
}
