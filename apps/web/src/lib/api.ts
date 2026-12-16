/** Owner's Mac through ngrok: the real, live agent. Empty in local dev (the Vite proxy serves /api). */
const PRIMARY_BASE = (import.meta.env.VITE_API_BASE ?? '').replace(/\/$/, '')
/** Render free deploy: always on, read-only demo data, used only when PRIMARY_BASE doesn't answer (SPEC-017). */
const FALLBACK_BASE = (import.meta.env.VITE_API_BASE_FALLBACK ?? '').replace(/\/$/, '')

/** Where the API lives right now. Starts as PRIMARY_BASE; resolveApiBase() may switch it to FALLBACK_BASE. */
export let API_BASE = PRIMARY_BASE
/** 'live' = owner's Mac, real agent runs. 'demo' = Render, read-only finished cases. 'local' = dev proxy. */
export let backendMode: 'live' | 'demo' | 'local' = PRIMARY_BASE ? 'live' : 'local'

/** Probe PRIMARY_BASE with a short timeout; fall back to FALLBACK_BASE if it doesn't answer in time.
 *  Call once at app start, before any other API call, and await it. */
export async function resolveApiBase(timeoutMs = 2500): Promise<void> {
  if (!PRIMARY_BASE || !FALLBACK_BASE) return // nothing to probe: local dev, or no fallback configured
  try {
    const ctrl = new AbortController()
    const t = setTimeout(() => ctrl.abort(), timeoutMs)
    const r = await fetch(`${PRIMARY_BASE}/api/health`, { signal: ctrl.signal, headers: { 'ngrok-skip-browser-warning': '1' } })
    clearTimeout(t)
    if (r.ok) return // PRIMARY_BASE answered in time; keep it
  } catch {
    // PRIMARY_BASE is offline or too slow; fall through to FALLBACK_BASE
  }
  API_BASE = FALLBACK_BASE
  backendMode = 'demo'
  // Silent: no visitor-facing message. Fires GA event 'backend_fallback' so we know, not them.
  ;(window as unknown as { gtag?: (...a: unknown[]) => void }).gtag?.('event', 'backend_fallback')
}

/** Full URL for an API path ("/api/..."), for fetch, EventSource and screenshot images. */
export const apiUrl = (path: string) => (path.startsWith('/api') ? `${API_BASE}${path}` : path)

const KEY = 'preclear-demo-key'

async function send(path: string, init?: RequestInit) {
  const headers = new Headers(init?.headers)
  const key = localStorage.getItem(KEY)
  if (key) headers.set('X-Demo-Key', key)
  if (API_BASE) headers.set('ngrok-skip-browser-warning', '1') // free ngrok warning page (SPEC-017)
  return fetch(apiUrl(`/api${path}`), { ...init, headers })
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  // The public deploy guards write actions with a demo key (SPEC-017). No visitor-facing prompt for
  // it: `send` already attaches one from localStorage if the owner set it there themselves (for a
  // live call); a stranger with no key just sees this message, through the normal error UI.
  const r = await send(path, init)
  if (r.status === 401) throw new Error('This is a live demo. Book a call to see it run live.')
  if (!r.ok) throw new Error(`${r.status} ${r.statusText} on ${path}`)
  return r.json() as Promise<T>
}

export type IntegrationCheck = {
  name: 'epic' | 'stedi' | 'llm' | 'database'
  status: 'ok' | 'error'
  detail: string
  latency_ms: number
}

export type IntegrationsHealth = { status: 'ok' | 'degraded'; integrations: IntegrationCheck[] }

export type CaseStatus =
  | 'agent_working' | 'needs_review' | 'missing_records' | 'submitted' | 'payer_pended'
  | 'approved' | 'denied' | 'no_auth_needed' | 'closed'

export type CaseStage =
  | 'intake' | 'coverage' | 'evidence' | 'policy_match' | 'prepare' | 'human_review' | 'submit' | 'follow_up' | 'schedule' | 'closed'

export type Case = {
  id: string
  source_order_ref: string
  patient_ref: string
  patient_name: string | null
  service_code: string
  service_display: string | null
  diagnosis_codes: string[]
  payer: string | null
  stage: CaseStage
  status: CaseStatus
  next_action: string | null
  coverage: Coverage | null
  request: CaseRequest | null
  created_at: string
  updated_at: string
}

/** Coverage agent summary (SPEC-004). */
export type Coverage = {
  decision: 'required' | 'not_required' | 'unknown'
  reason: string
  rule_source: string | null
  active: boolean | null
  plan: string | null
  payer_name: string | null
  member_id: string | null
  pa_hints: string[]
  stedi_control_number: string | null
  test_member: boolean
  checked_at: string
}

/** Prepared prior auth request (SPEC-008). */
export type CaseRequest = {
  pas_bundle: Record<string, unknown>
  x12_278: Record<string, unknown>
  letter: string | null
  payload_hash: string
  supports: number
  prepared_at: string
  followup?: { kind: 'info_reply' | 'appeal'; reason: string; letter: string; evidence_ids: number[]; sent: boolean }
  appointment?: Appointment
}

/** Booked by the scheduling agent after an approval (SPEC-013). */
export type Appointment = {
  status: 'booked' | 'proposed'
  start: string
  end: string
  service: string
  auth: string | null
  ehr_ref: string | null
  note?: string
}

export type ReviewItem = {
  id: number
  gate: 'submit' | 'appeal' | 'info_reply' | 'conflict' | 'coverage_unknown'
  decision: string
  comment: string | null
  reviewer: string | null
  created_at: string
  case: Case
}

export type AuditEvent = {
  id: number
  case_id: string
  actor: string
  action: string
  detail: Record<string, unknown>
  created_at: string
}

/** A chart fact with its source (SPEC-005). */
export type Evidence = {
  id: number
  label: string
  value: string
  source_type: 'fhir' | 'document' | 'human'
  source_ref: string
  quote: string | null
}

/** One payer criterion result (SPEC-007). */
export type Requirement = {
  id: number
  policy_id: string
  criterion_id: string | null
  text: string
  result: 'met' | 'not_met' | 'unknown'
  evidence_ids: number[]
  rationale: string | null
}

export type CaseTask = { id: number; kind: string; title: string; owner: string | null; status: string }

export type CaseDetail = Case & { evidence: Evidence[]; audit: AuditEvent[]; requirements: Requirement[]; tasks: CaseTask[] }

export type ScanResult = {
  source: 'epic' | 'hapi'
  created: number
  duplicate: number
  skipped: number
  error: number
}

export const postJson = <T,>(path: string, body: unknown) =>
  api<T>(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

export type AgentRunStep = {
  kind: 'agent_run'
  id: number
  node: string
  model: string | null
  tokens_in: number
  tokens_out: number
  cost: number
  latency_ms: number | null
  tool_calls: { id: number; tool: string; input: unknown; output: unknown; status: string; latency_ms: number | null }[]
}
export type EventStep = { kind: 'event'; id: number; actor: string; action: string; detail: Record<string, unknown> }
export type ReplayStep = (AgentRunStep | EventStep) & { step: number; t: number; at: string }

export type CostTotals = {
  runs: number
  tokens_in: number
  tokens_out: number
  cost: number
  latency_ms: number
}
export type NodeCost = CostTotals & { node: string }
export type Replay = { case: Case; steps: ReplayStep[]; totals: CostTotals & { by_node: NodeCost[] } }
export type Costs = CostTotals & { by_node: NodeCost[]; cases: (CostTotals & { case_id: string })[] }

export type BrowserStep = { n: number; action: string; target: string; value: string | null; url: string; screenshot: string }
export type BrowserSession = {
  id: number
  case_id: string
  portal: string
  status: 'running' | 'done' | 'error' | string
  steps: BrowserStep[]
  created_at: string
  patient_name: string | null
  service_display: string | null
}

/** Demo EHR order entry (SPEC-013). */
export type EhrPatient = {
  mrn: string
  name: string
  gender: string
  birth: string
  payer: string
  plan: string
  member: string
  icd: string
  dx: string
  requester: string
  cpt: string
}

export type EhrDirectory = { patients: EhrPatient[]; procedures: { cpt: string; display: string }[] }

export type SignedOrder = { order_ref: string; case_id: string | null; intake: string; reason: string | null; agents_started?: boolean }
