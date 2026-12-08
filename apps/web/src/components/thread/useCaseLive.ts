import { useCallback, useEffect, useRef, useState } from 'react'

import { apiUrl, postJson, type BrowserStep } from '@/lib/api'
import { WORKING } from '@/lib/plain'

/** The browser agent as the live channel reports it (SPEC-015). */
export type LiveBrowser = {
  session_id: number
  portal: string
  url: string
  status: 'running' | 'done' | 'error'
  steps: BrowserStep[]
  result?: { ref: string; display: string }
  error?: string
}

/**
 * Listens to the case's live channel: runs started by a click or by a human step, and the browser agent.
 * `run()` only starts a run; the progress comes from the channel.
 */
export function useCaseLive(caseId: string, onChange: () => void) {
  const [running, setRunning] = useState(false)
  const [line, setLine] = useState<string | null>(null)
  const [browser, setBrowser] = useState<LiveBrowser | null>(null)
  const [frame, setFrame] = useState<string | null>(null)
  const changed = useRef(onChange)
  changed.current = onChange

  useEffect(() => {
    const es = new EventSource(apiUrl(`/api/cases/${caseId}/live`))
    let failed = false
    const on = <T,>(name: string, fn: (d: T) => void) =>
      es.addEventListener(name, (e) => fn(JSON.parse((e as MessageEvent<string>).data) as T))

    on<{ running: boolean; node: string | null; browser: LiveBrowser | null; frame: string | null }>('state', (d) => {
      setRunning(d.running)
      setLine(d.running ? (d.node ? WORKING[d.node] ?? 'Working…' : 'Starting the agents…') : null)
      setBrowser(d.browser)
      setFrame(d.frame)
    })
    on('run_started', () => {
      failed = false
      setRunning(true)
      setLine('Starting the agents…')
    })
    on<{ node: string }>('node_started', (d) => setLine(WORKING[d.node] ?? 'Working…'))
    on('node_finished', () => changed.current())
    on<{ message: string }>('error', (d) => {
      failed = true
      setLine(`Stopped: ${d.message}`)
    })
    on<{ steps: string[] }>('run_finished', (d) => {
      setRunning(false)
      if (!failed) setLine(d.steps.length ? null : 'Nothing to do right now. The case is waiting for a person.')
      changed.current()
    })
    on<Omit<LiveBrowser, 'status' | 'steps'>>('browser_started', (d) => {
      setBrowser({ ...d, status: 'running', steps: [] })
      setFrame(null)
    })
    on<{ data: string }>('browser_frame', (d) => setFrame(d.data))
    on<{ url: string }>('browser_url', (d) => setBrowser((b) => (b ? { ...b, url: d.url } : b)))
    on<BrowserStep>('browser_step', (d) => setBrowser((b) => (b ? { ...b, steps: [...b.steps, d] } : b)))
    on<{ status: 'done' | 'error'; result?: LiveBrowser['result']; error?: string }>('browser_finished', (d) =>
      setBrowser((b) => (b ? { ...b, ...d } : b)))
    return () => es.close()
  }, [caseId])

  const run = useCallback(async () => {
    setLine('Starting the agents…')
    try {
      const r = await postJson<{ started: boolean; message?: string }>(`/cases/${caseId}/run`, {})
      if (!r.started) setLine(r.message ?? 'Agents are already working on this case.')
    } catch (err) {
      setLine(`Stopped: ${err}`)
    }
  }, [caseId])

  return { run, running, line, browser, frame }
}
