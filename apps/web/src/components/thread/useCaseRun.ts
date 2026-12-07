import { useCallback, useState } from 'react'

import { streamRun } from '@/lib/thread'

const NODE_LABEL: Record<string, string> = {
  coverage: 'Coverage agent is checking eligibility with Stedi…',
  evidence: 'Evidence agent is reading the chart and notes…',
  policy_match: 'Policy agent is checking payer criteria…',
  prepare: 'Prepare agent is building the PAS request and letter…',
  submit: 'Submit agent is sending to the payer…',
  follow_up: 'Follow-up agent is reading the payer answer…',
  schedule: 'Scheduling agent is booking the procedure…',
}

/** Runs the LangGraph workflow on a case and reports live progress. */
export function useCaseRun(caseId: string, onChange: () => void) {
  const [running, setRunning] = useState(false)
  const [line, setLine] = useState<string | null>(null)

  const run = useCallback(async () => {
    setRunning(true)
    setLine('Starting workflow…')
    let failed = false
    try {
      await streamRun(caseId, (e) => {
        if (e.event === 'node_started') setLine(NODE_LABEL[e.data.node] ?? `${e.data.node} running…`)
        if (e.event === 'node_finished') onChange()
        if (e.event === 'error') {
          failed = true
          setLine(`Run failed: ${e.data.message}`)
        }
        if (e.event === 'run_finished' && !failed)
          setLine(e.data.steps.length ? `Done: ${e.data.steps.join(' → ')}. Stopped at ${e.data.stage.replace('_', ' ')}.` : 'Nothing to run: the case waits on a person or a later step.')
      })
    } catch (err) {
      setLine(`Run failed: ${err}`)
    } finally {
      setRunning(false)
      onChange()
    }
  }, [caseId, onChange])

  return { run, running, line }
}
