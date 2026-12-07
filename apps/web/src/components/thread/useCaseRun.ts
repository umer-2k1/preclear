import { useCallback, useState } from 'react'

import { WORKING } from '@/lib/plain'
import { streamRun } from '@/lib/thread'


/** Runs the LangGraph workflow on a case and reports live progress. */
export function useCaseRun(caseId: string, onChange: () => void) {
  const [running, setRunning] = useState(false)
  const [line, setLine] = useState<string | null>(null)

  const run = useCallback(async () => {
    setRunning(true)
    setLine('Starting the agents…')
    let failed = false
    try {
      await streamRun(caseId, (e) => {
        if (e.event === 'node_started') setLine(WORKING[e.data.node] ?? 'Working…')
        if (e.event === 'node_finished') onChange()
        if (e.event === 'error') {
          failed = true
          setLine(`Stopped: ${e.data.message}`)
        }
        if (e.event === 'run_finished' && !failed)
          setLine(e.data.steps.length ? null : 'Nothing to do right now. The case is waiting for a person.')
      })
    } catch (err) {
      setLine(`Stopped: ${err}`)
    } finally {
      setRunning(false)
      onChange()
    }
  }, [caseId, onChange])

  return { run, running, line }
}
