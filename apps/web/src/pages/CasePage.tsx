import { ArrowLeft, MonitorPlay, ClipboardList, FilePlus2, FileSearch, FileText, Loader2, Play, ShieldCheck, Workflow } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { AddRecordForm } from '@/components/case/AddRecordForm'
import { AppointmentCard } from '@/components/case/AppointmentCard'
import { ApprovalBar } from '@/components/case/ApprovalBar'
import { CoverageCard } from '@/components/case/CoverageCard'
import { EvidenceList } from '@/components/case/EvidenceList'
import { Panel } from '@/components/case/Panel'
import { CaseProgress } from '@/components/case/CaseProgress'
import { CaseTimeline } from '@/components/case/CaseTimeline'
import { CodeChip } from '@/components/case/CodeChip'
import { RequestPanel } from '@/components/case/RequestPanel'
import { TaskList } from '@/components/case/TaskList'
import { Page } from '@/components/PageHeader'
import { StatusPill } from '@/components/StatusPill'
import { LivePreview } from '@/components/browser/LivePreview'
import { useCaseLive } from '@/components/thread/useCaseLive'
import { Button } from '@/components/ui/button'
import type { BrowserSession, CaseDetail } from '@/lib/api'
import { STATUS, sourceOf } from '@/lib/caseStatus'
import { CODE_KIND, diagnosisText, plainNext, PLAIN_STATUS, procedureText } from '@/lib/plain'
import type { ThreadMsg } from '@/lib/thread'
import { useApi } from '@/lib/useApi'
import { CaseSkeleton } from '@/components/case/CaseSkeleton'
import { RowsSkeleton } from '@/components/Skeleton'

export function CasePage() {
  const { id = '' } = useParams()
  const { data: c, error, reload } = useApi<CaseDetail>(`/cases/${id}`)
  const thread = useApi<ThreadMsg[]>(`/cases/${id}/thread`)
  const portal = useApi<BrowserSession[]>(`/browser-sessions?case_id=${id}`)
  const reloadThread = thread.reload
  const reloadPortal = portal.reload
  const refresh = useCallback(() => {
    void reload()
    void reloadThread()
    void reloadPortal()
  }, [reload, reloadThread, reloadPortal])
  const { run, running, line, browser, frame } = useCaseLive(id, refresh)
  const [preview, setPreview] = useState(false)
  const closePreview = useCallback(() => setPreview(false), [])
  // Open the preview by itself when the browser agent starts; the user can still close it.
  const browserRunning = browser?.status === 'running'
  useEffect(() => { if (browserRunning) setPreview(true) }, [browserRunning])

  if (error) return <Page><p className="text-st-red">Could not load {id}: {error}</p></Page>
  if (!c) return <Page><CaseSkeleton /></Page>

  const openTasks = c.tasks.filter((t) => t.status === 'open')
  const noteFacts = c.evidence.filter((e) => e.source_type === 'document').length
  // Mirrors the graph router: agent stages, plus payer answers waiting for the follow-up agent.
  const canRun = (c.status === 'agent_working' && ['coverage', 'evidence', 'policy_match', 'prepare', 'submit', 'follow_up', 'schedule'].includes(c.stage))
    || (c.stage === 'follow_up' && ['payer_pended', 'denied'].includes(c.status))
  return (
    <Page>
      <Link to="/cases" className="mb-3 inline-flex items-center gap-1 text-xs text-ink-3 hover:text-neutral-900">
        <ArrowLeft className="size-3.5" /> Cases
      </Link>
      <div className="mb-4.5 flex flex-wrap items-end gap-3">
        <div>
          <div className="text-xs text-ink-3">Case {c.id} · order from the {sourceOf(c.source_order_ref) === 'epic' ? 'Epic' : 'clinic'} EHR</div>
          <h1 className="text-xl font-semibold tracking-tight">{c.patient_name ?? 'Unknown patient'}</h1>
          <p className="mt-1 text-[13.5px]">
            <span className="text-ink-3">Test:</span> {procedureText(c)}
            {/^\d{5}$/.test(c.service_code) && <CodeChip code={c.service_code} title={CODE_KIND.procedure} />}
          </p>
          {c.diagnosis_codes.length > 0 && (
            <p className="mt-0.5 text-[13.5px]">
              <span className="text-ink-3">Reason:</span> {c.diagnosis_codes.map((d) => diagnosisText(d)).filter(Boolean).join(', ') || 'See the chart'}
              {c.diagnosis_codes.map((d) => <CodeChip key={d} code={d} title={CODE_KIND.diagnosis} />)}
            </p>
          )}
        </div>
        <div className="ml-auto flex items-center gap-3">
          <Button size="sm" variant="outline" onClick={() => setPreview(true)} title="Watch the browser agent's screen live">
            {browser?.status === 'running'
              ? <span className="relative flex size-2"><span className="absolute inline-flex size-full animate-ping rounded-full bg-red-500 opacity-75" /><span className="relative inline-flex size-2 rounded-full bg-red-600" /></span>
              : <MonitorPlay />}
            Live preview
          </Button>
          <StatusPill tone={STATUS[c.status].tone}>{PLAIN_STATUS[c.status]}</StatusPill>
          <Button size="sm" onClick={run} disabled={running || !canRun} className="bg-neutral-900 text-white hover:bg-neutral-800"
            title={canRun ? 'Run the LangGraph workflow' : 'No agent step is waiting on this case'}>
            {running ? <Loader2 className="animate-spin" /> : <Play />} {running ? 'Agents working…' : 'Run agents'}
          </Button>
        </div>
      </div>
      <div className="mb-4 rounded-[10px] border border-line bg-white px-4 pt-3.5 pb-3 shadow-sm">
        <CaseProgress c={c} live={running} />
      </div>
      {c.request?.appointment && <AppointmentCard a={c.request.appointment} />}
      {c.status === 'needs_review' && c.request && (c.stage === 'human_review' || c.stage === 'follow_up') && (
        <ApprovalBar caseId={c.id} onDone={refresh}
          label={c.stage === 'follow_up' ? (c.request.followup?.kind === 'appeal' ? 'Send the appeal to the insurer' : 'Send the reply to the insurer') : 'Send the request to the insurer'} />
      )}
      {c.next_action && (
        <div className="mb-4 rounded-lg border border-line bg-white px-3.5 py-2.5 text-[13px]">
          <span className="text-ink-3">Next step:</span> <b className="font-semibold">{plainNext(c.next_action)}</b>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_340px]">
        <div className="flex flex-col gap-4">
          <Panel icon={Workflow} title="What the agents did" meta={`${thread.data?.length ?? 0} steps`}>
            {thread.data?.length || running
              ? <CaseTimeline messages={thread.data ?? []} c={c} sessions={portal.data ?? []} running={running} line={line} />
              : thread.loading && !thread.data ? <RowsSkeleton rows={5} />
              : <div className="px-4 py-8 text-center text-ink-3">{thread.error ? `Could not load the steps: ${thread.error}` : running ? 'The agents are starting…' : 'No agent steps yet. Press Run agents.'}</div>}
          </Panel>
          {c.request && (
            <Panel icon={FileText} title="The request for the insurer" meta="letter and data">
              <RequestPanel request={c.request} />
            </Panel>
          )}
          <Panel icon={FileSearch} title="All facts found in the chart" meta={`${c.evidence.length} facts · ${noteFacts} with a quote`}>
            <EvidenceList items={c.evidence} />
          </Panel>
        </div>
        <div className="flex flex-col gap-4">
          {openTasks.length > 0 && (
            <Panel icon={ClipboardList} title="To do for the clinic" meta={`${openTasks.length}`}>
              <TaskList tasks={openTasks} />
            </Panel>
          )}
          {c.stage !== 'closed' && (
            <Panel icon={FilePlus2} title="Add outside record">
              <AddRecordForm caseId={c.id} onDone={refresh} />
            </Panel>
          )}
          <Panel icon={ShieldCheck} title="Insurance">
            <CoverageCard payer={c.payer} coverage={c.coverage} />
          </Panel>
        </div>
      </div>
      <LivePreview open={preview} onClose={closePreview} browser={browser} frame={frame} />
    </Page>
  )
}
