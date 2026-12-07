import { FilePlus2, Loader2 } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/components/ui/button'
import { postJson } from '@/lib/api'

/** Staff add an outside record as text; the extract model reads it with the quote check (SPEC-010). */
export function AddRecordForm({ caseId, onDone }: { caseId: string; onDone: () => void }) {
  const [title, setTitle] = useState('')
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<string | null>(null)

  const loadFile = async (f: File | undefined) => {
    if (!f) return
    setText(await f.text())
    if (!title) setTitle(f.name.replace(/\.[^.]+$/, ''))
  }

  const submit = async () => {
    setBusy(true)
    setMsg(null)
    try {
      const r = await postJson<{ note_facts: number; dropped: number; moved_to: string | null }>(`/cases/${caseId}/documents`, { title, text })
      setMsg(`${r.note_facts} facts extracted, ${r.dropped} dropped.${r.moved_to ? ` Case reopened at ${r.moved_to.replace('_', ' ')}: press Run agents.` : ''}`)
      setTitle('')
      setText('')
      onDone()
    } catch (e) {
      setMsg(`Failed: ${e}`)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="flex flex-col gap-2 px-3.5 py-3">
      <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Title, e.g. Outside PT progress note"
        className="h-8 rounded-md border border-line px-2.5 text-[13px]" />
      <textarea value={text} onChange={(e) => setText(e.target.value)} rows={4} placeholder="Paste the record text, or load a .txt file"
        className="rounded-md border border-line px-2.5 py-2 text-[13px]" />
      <div className="flex items-center gap-2">
        <input type="file" accept=".txt,text/plain" onChange={(e) => loadFile(e.target.files?.[0])} className="min-w-0 flex-1 text-xs" />
        <Button size="sm" className="shrink-0" onClick={submit} disabled={busy || !title || text.length < 20}>
          {busy ? <Loader2 className="animate-spin" /> : <FilePlus2 />} Add record
        </Button>
      </div>
      {msg && <p className="text-xs text-ink-3">{msg}</p>}
      <p className="text-[11px] text-ink-4">Scanned PDFs: paste the text for now (vision model not chosen, D-023).</p>
    </div>
  )
}
