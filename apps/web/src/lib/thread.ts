/** Agent thread data and the streamed run (SPEC-006). */

export type ThreadPart =
  | { type: 'text'; text: string }
  | { type: 'reasoning'; text: string }
  | { type: 'tool-call'; toolCallId: string; toolName: string; args: Record<string, unknown>; result?: unknown }

export type ThreadMsg = {
  id: string
  role: 'assistant' | 'user'
  agent: string
  created_at: string
  parts: ThreadPart[]
  meta: { model?: string | null; tokens_in?: number; tokens_out?: number; latency_ms?: number | null }
}

export type RunEvent =
  | { event: 'run_started'; data: { case_id: string } }
  | { event: 'node_started'; data: { node: string } }
  | { event: 'node_finished'; data: { node: string; summary: unknown } }
  | { event: 'run_finished'; data: { stage: string; status: string; steps: string[] } }
  | { event: 'error'; data: { message: string } }

/** POST /cases/{id}/run and call onEvent for each server-sent event. */
export async function streamRun(caseId: string, onEvent: (e: RunEvent) => void): Promise<void> {
  const r = await fetch(`/api/cases/${caseId}/run`, { method: 'POST' })
  if (!r.ok || !r.body) throw new Error(`${r.status} ${r.statusText}`)
  const reader = r.body.pipeThrough(new TextDecoderStream()).getReader()
  let buf = ''
  for (;;) {
    const { value, done } = await reader.read()
    if (done) break
    buf += value
    let i: number
    while ((i = buf.indexOf('\n\n')) >= 0) {
      const block = buf.slice(0, i)
      buf = buf.slice(i + 2)
      const event = /^event: (.*)$/m.exec(block)?.[1]
      const data = /^data: (.*)$/m.exec(block)?.[1]
      if (event && data) onEvent({ event, data: JSON.parse(data) } as RunEvent)
    }
  }
}
