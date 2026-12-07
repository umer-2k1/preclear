/** Plain words for codes, statuses and steps (SPEC-014, D-027). */

import type { Case, CaseStatus } from './api'
import { STATUS } from './caseStatus'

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

/** Status in words a front-desk person would use. One source: STATUS labels. */
export const PLAIN_STATUS = Object.fromEntries(Object.entries(STATUS).map(([k, v]) => [k, v.label])) as Record<CaseStatus, string>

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

/** The next step saved on a case, in plain words. Saved texts stay as they are; this only changes what people read. */
const NEXT: Record<string, string> = {
  'Check eligibility': 'The agents check the insurance',
  'Gather clinical evidence': 'The agents read the patient chart',
  'Get clinical notes': 'Get the doctor notes into the chart',
  'Match payer policy': 'The agents compare the chart with the insurer rules',
  'Re-check payer policy': 'The agents check the insurer rules again',
  'Close documentation gaps': 'Get the missing record from the clinic',
  'Prepare request': 'The agents write the request',
  'Approve submission': 'Read the request and approve it',
  'Edit request': 'Change the request, then approve it',
  'Submit to payer': 'The agents send the request to the insurer',
  'Submission failed: retry or check the payer': 'Sending failed. Try again, or check the insurer',
  'Draft payer follow-up': 'The agents write the reply to the insurer',
  'Approve reply to payer': 'Read the reply to the insurer and approve it',
  'Approve appeal': 'Read the appeal and approve it',
  'Edit the reply or add records': 'Change the reply, or add a record',
  'Add records the payer asked for': 'Add the record the insurer asked for',
  'Review denial and draft appeal': 'The agents write an appeal',
  'No policy on file: review manually': 'No insurer rules on file. A person must check this case',
  'Book the procedure': 'The agents book the test',
  'Book the slot in Epic': 'Book the slot in the clinic system',
  'Confirm coverage': 'Confirm the insurance',
}

export function plainNext(text: string | null): string | null {
  if (!text) return null
  if (NEXT[text]) return NEXT[text]
  if (text.startsWith('Get records for payer: ')) return `Get the record the insurer asked for: ${text.slice(23)}`
  if (text.startsWith('Payer unknown')) return 'Find the patient\'s insurer'
  return text
}

/** Task titles: the policy agent saves "Find documentation: <rule>". */
export function plainTask(title: string): string {
  return title.startsWith('Find documentation: ') ? `Get the missing record. The insurer rule: ${title.slice(20)}` : title
}
