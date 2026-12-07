/** Plain words for codes, statuses and steps (SPEC-014, D-027). */

import type { Case, CaseStatus } from './api'

/** Diagnosis codes (ICD-10) in the demo, in words a patient would use. */
const DIAGNOSIS: Record<string, string> = {
  'M54.16': 'Back pain that spreads down the leg',
  'M54.50': 'Lower back pain',
  'R10.31': 'Pain in the lower right belly',
  'M23.211': 'Torn cartilage in the right knee',
}

/** Procedure codes (CPT) in the demo, in plain words. */
const PROCEDURE: Record<string, string> = {
  '72148': 'MRI of the lower back, no dye',
  '74160': 'CT scan of the belly, with dye',
  '97110': 'Physical therapy, 12 visits',
  '73721': 'MRI of the knee, no dye',
  '62323': 'Steroid injection in the lower back',
  '72100': 'X-ray of the lower back',
}

export const CODE_KIND = {
  diagnosis: 'Diagnosis code (ICD-10). It tells the insurer what the patient has.',
  procedure: 'Procedure code (CPT). It tells the insurer which test or treatment is ordered.',
}

export const diagnosisText = (code: string) => DIAGNOSIS[code] ?? null

export function procedureText(c: Pick<Case, 'service_code' | 'service_display'>) {
  return PROCEDURE[c.service_code] ?? c.service_display ?? c.service_code
}

/** Status in words a front-desk person would use. */
export const PLAIN_STATUS: Record<CaseStatus, string> = {
  agent_working: 'Agents working',
  needs_review: 'Waiting for your approval',
  missing_records: 'Missing records',
  submitted: 'Sent to insurer',
  payer_pended: 'Insurer asked for more info',
  approved: 'Approved by insurer',
  denied: 'Denied by insurer',
  no_auth_needed: 'No approval needed',
  closed: 'Closed',
}

/** The nine steps on the case page, in order. */
export const STEPS = ['Order', 'Insurance', 'Chart', 'Rules', 'Request', 'You', 'Sent', 'Decision', 'Booked'] as const

/** Index of the current step (all done = STEPS.length). */
export function currentStep(c: Pick<Case, 'stage' | 'status'>): number {
  if (c.status === 'no_auth_needed') return STEPS.length
  if (c.stage === 'closed') return c.status === 'approved' ? STEPS.length : 7
  return {
    intake: 0, coverage: 1, evidence: 2, policy_match: 3, prepare: 4, human_review: 5,
    submit: 6, follow_up: c.status === 'needs_review' ? 5 : 7, schedule: 8,
  }[c.stage] ?? 0
}

/** What the agent is doing right now, for the live line while a run streams. */
export const WORKING: Record<string, string> = {
  coverage: 'Checking the insurance plan…',
  evidence: "Reading the patient's chart and doctor notes…",
  policy_match: "Comparing the chart with the insurer's rules…",
  prepare: 'Writing the approval request and letter…',
  submit: 'Sending the request to the insurer…',
  follow_up: "Reading the insurer's answer…",
  schedule: 'Booking the appointment…',
}
