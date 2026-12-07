import type { Tone } from '@/components/StatusPill'

import type { CaseStage, CaseStatus } from './api'

export const STATUS: Record<CaseStatus, { label: string; tone: Tone }> = {
  agent_working: { label: 'Agents working', tone: 'teal' },
  needs_review: { label: 'Waiting for your approval', tone: 'amber' },
  missing_records: { label: 'Missing records', tone: 'red' },
  submitted: { label: 'Sent to insurer', tone: 'blue' },
  payer_pended: { label: 'Insurer asked for more info', tone: 'violet' },
  approved: { label: 'Approved by insurer', tone: 'green' },
  denied: { label: 'Denied by insurer', tone: 'red' },
  no_auth_needed: { label: 'No approval needed', tone: 'gray' },
  closed: { label: 'Closed', tone: 'gray' },
}

/** The eight visible workflow steps. Each stage maps to how many are done. */
export const STEPS = ['Order', 'Eligibility', 'Evidence', 'Policy', 'Review', 'Submit', 'Decision', 'Booked'] as const

export const STAGE_DONE: Record<CaseStage, number> = {
  intake: 0,
  coverage: 1,
  evidence: 2,
  policy_match: 3,
  prepare: 4,
  human_review: 4,
  submit: 5,
  follow_up: 6,
  schedule: 7,
  closed: 8,
}

export function initials(name: string | null) {
  if (!name) return '?'
  const p = name.split(' ').filter(Boolean)
  return ((p[0]?.[0] ?? '') + (p.length > 1 ? p[p.length - 1][0] : '')).toUpperCase()
}

const AVATAR_COLORS = ['#0ea5e9', '#f97316', '#10b981', '#8b5cf6', '#ec4899', '#64748b', '#0d9488', '#ca8a04']

export function avatarColor(seed: string) {
  let h = 0
  for (const ch of seed) h = (h * 31 + ch.charCodeAt(0)) >>> 0
  return AVATAR_COLORS[h % AVATAR_COLORS.length]
}

export function sourceOf(orderRef: string) {
  return orderRef.split(':')[0] as 'epic' | 'hapi'
}
