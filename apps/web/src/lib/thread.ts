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
  card?: StepCardData
}

/** Plain-language summary of one step, built by the API (SPEC-014). */
export type StepCardData = {
  kind: 'intake' | 'coverage' | 'evidence' | 'policy' | 'prepare' | 'review' | 'submit' | 'portal' | 'followup' | 'schedule' | 'document' | 'other'
  agent: string
  title: string
  summary: string
  tone: 'ok' | 'warn' | 'bad' | 'info'
  document_id?: number | null
  browser_session_id?: number | null
  policy_title?: string | null
  results?: RuleResult[] | null
}

/** One insurer rule and what this run found for it. */
export type RuleResult = { text: string; result: 'met' | 'not_met' | 'unknown'; evidence_ids: number[]; rationale: string | null }
