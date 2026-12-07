import { useState } from 'react'
import { DownloadCloud, Loader2 } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { postJson, type ScanResult } from '@/lib/api'

/** Runs the Intake agent on both FHIR sources, then the Coverage, Evidence and Policy agents on the new cases. */
export function ImportOrdersButton({ onDone }: { onDone: () => void }) {
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<string | null>(null)

  const run = async () => {
    setBusy(true)
    setMsg(null)
    try {
      const res = await Promise.all(
        (['epic', 'hapi'] as const).map((source) => postJson<ScanResult>('/intake/scan', { source })),
      )
      // Coverage agent: one Stedi eligibility check per new case (SPEC-004).
      const checked = Object.keys(await postJson<Record<string, unknown>>('/coverage/run', {})).length
      // Evidence agent: chart facts for cases that need prior auth (SPEC-005).
      const gathered = Object.keys(await postJson<Record<string, unknown>>('/evidence/run', {})).length
      // Policy agent: payer criteria against the evidence (SPEC-007).
      const matched = Object.keys(await postJson<Record<string, unknown>>('/policy/run', {})).length
      setMsg(
        [
          ...res.map((r) => `${r.source === 'epic' ? 'Epic test system' : 'Clinic system'}: ${r.created} new${r.error ? `, ${r.error} failed` : ''}`),
          `Insurance checked: ${checked}`,
          `Charts read: ${gathered}`,
          `Rules checked: ${matched}`,
        ].join(' · '),
      )
      onDone()
    } catch (e) {
      setMsg(`Import failed: ${e}`)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="flex items-center gap-3">
      {msg && <span className="text-xs text-ink-3">{msg}</span>}
      <Button size="sm" variant="outline" onClick={run} disabled={busy}
        title="Reads all open orders from the Epic test system and the clinic system. For the live demo, sign an order on Order entry instead.">
        {busy ? <Loader2 className="animate-spin" /> : <DownloadCloud />}
        {busy ? 'Reading orders…' : 'Import all open orders'}
      </Button>
    </div>
  )
}
