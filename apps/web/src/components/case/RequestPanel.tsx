import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import type { CaseRequest } from '@/lib/api'

function Json({ value }: { value: unknown }) {
  return <pre className="max-h-96 overflow-auto rounded bg-[#fbfbfa] p-3 font-mono text-[11px] leading-snug">{JSON.stringify(value, null, 2)}</pre>
}

/** The prepared request: letter, X12 278 view and the Da Vinci PAS bundle. */
export function RequestPanel({ request }: { request: CaseRequest }) {
  return (
    <Tabs defaultValue={request.followup ? 'followup' : 'letter'} className="px-3.5 py-3">
      <TabsList>
        {request.followup && <TabsTrigger value="followup">{request.followup.kind === 'appeal' ? 'Appeal' : 'Reply to insurer'}</TabsTrigger>}
        <TabsTrigger value="letter">Letter to insurer</TabsTrigger>
        <TabsTrigger value="x12" title="X12 278: the standard electronic prior auth form">Electronic form</TabsTrigger>
        <TabsTrigger value="pas" title="Da Vinci PAS bundle: the FHIR data package for the insurer">Data package</TabsTrigger>
      </TabsList>
      {request.followup && (
        <TabsContent value="followup">
          <p className="mt-2 rounded bg-amber-50 px-2 py-1 text-xs text-amber-900">Insurer asked: {request.followup.reason}</p>
          <p className="mt-2 text-[13px] leading-relaxed whitespace-pre-wrap">{request.followup.letter}</p>
          <p className="mt-1 text-[11px] text-ink-4">Backed by {request.followup.evidence_ids.length} facts from the chart · {request.followup.sent ? 'sent' : 'not sent yet'}</p>
        </TabsContent>
      )}
      <TabsContent value="letter">
        {request.letter
          ? <p className="mt-2 text-[13px] leading-relaxed whitespace-pre-wrap">{request.letter}</p>
          : <p className="mt-2 text-ink-3">No letter. The bundle still carries every cited fact.</p>}
      </TabsContent>
      <TabsContent value="x12"><div className="mt-2"><Json value={request.x12_278} /></div></TabsContent>
      <TabsContent value="pas"><div className="mt-2"><Json value={request.pas_bundle} /></div></TabsContent>
      <p className="mt-2 font-mono text-[10.5px] text-ink-4">
        {request.supports} supporting items · payload {request.payload_hash.slice(0, 12)} · prepared {new Date(request.prepared_at).toLocaleString()}
      </p>
    </Tabs>
  )
}
