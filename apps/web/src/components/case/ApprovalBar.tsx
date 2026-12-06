import { Check, Loader2, X } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/components/ui/button'
import { postJson } from '@/lib/api'

export const REVIEWER = 'Sara Khan'

/** The human gate: nothing is sent to the payer until a person approves. */
export function ApprovalBar({ caseId, onDone, label = 'Approve submission' }: { caseId: string; onDone: () => void; label?: string }) {
  const [comment, setComment] = useState('')
  const [busy, setBusy] = useState<'approved' | 'rejected' | null>(null)
  const [error, setError] = useState<string | null>(null)

  const decide = async (decision: 'approved' | 'rejected') => {
    setBusy(decision)
    setError(null)
    try {
      await postJson(`/cases/${caseId}/review`, { decision, reviewer: REVIEWER, comment: comment || null })
      onDone()
    } catch (e) {
      setError(String(e))
    } finally {
      setBusy(null)
    }
  }

  return (
    <div className="mb-4 rounded-lg border border-amber-300 bg-amber-50 px-3.5 py-3">
      <div className="mb-2 text-[13px] font-semibold text-amber-900">Human approval required · {label}</div>
      <div className="flex flex-wrap items-center gap-2">
        <input value={comment} onChange={(e) => setComment(e.target.value)} placeholder="Comment (optional)"
          className="h-8 min-w-60 flex-1 rounded-md border border-line bg-white px-2.5 text-[13px]" />
        <Button size="sm" onClick={() => decide('approved')} disabled={!!busy} className="bg-emerald-700 text-white hover:bg-emerald-800">
          {busy === 'approved' ? <Loader2 className="animate-spin" /> : <Check />} Approve as {REVIEWER}
        </Button>
        <Button size="sm" variant="outline" onClick={() => decide('rejected')} disabled={!!busy}>
          {busy === 'rejected' ? <Loader2 className="animate-spin" /> : <X />} Reject
        </Button>
      </div>
      {error && <p className="mt-1.5 text-xs text-st-red">{error}</p>}
    </div>
  )
}
