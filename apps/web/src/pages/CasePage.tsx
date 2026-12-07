import { Activity, ArrowLeft, ClipboardList, FilePlus2, FileSearch, FileText, Globe, ListChecks, Loader2, Play, ShieldCheck, Workflow } from 'lucide-react'
import { useCallback } from 'react'
import { Link, useParams } from 'react-router-dom'

import { ActivityFeed } from '@/components/ActivityFeed'
import { AddRecordForm } from '@/components/case/AddRecordForm'
import { AppointmentCard } from '@/components/case/AppointmentCard'
import { ApprovalBar } from '@/components/case/ApprovalBar'
import { BrowserReplay } from '@/components/browser/BrowserReplay'
import { CoverageCard } from '@/components/case/CoverageCard'
import { CriteriaChecklist } from '@/components/case/CriteriaChecklist'
import { EvidenceList } from '@/components/case/EvidenceList'
import { Panel } from '@/components/case/Panel'
import { PayerResponseCard } from '@/components/case/PayerResponseCard'
import { RequestPanel } from '@/components/case/RequestPanel'
import { TaskList } from '@/components/case/TaskList'
import { Page } from '@/components/PageHeader'
import { StageBar } from '@/components/StageBar'
import { StatusPill } from '@/components/StatusPill'
import { AgentThread } from '@/components/thread/AgentThread'
import { useCaseRun } from '@/components/thread/useCaseRun'
import { Button } from '@/components/ui/button'
import type { BrowserSession, CaseDetail } from '@/lib/api'
import { STATUS, sourceOf } from '@/lib/caseStatus'
import type { ThreadMsg } from '@/lib/thread'
import { useApi } from '@/lib/useApi'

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
  const { run, running, line } = useCaseRun(id, refresh)

  if (error) return <Page><p className="text-st-red">Could not load {id}: {error}</p></Page>
  if (!c) return <Page><p className="text-ink-3">Loading {id}…</p></Page>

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
          <div className="font-mono text-xs text-ink-3">{c.id} · {sourceOf(c.source_order_ref).toUpperCase()}</div>
          <h1 className="text-xl font-semibold tracking-tight">{c.patient_name ?? 'Unknown patient'}</h1>
          <p className="mt-0.5 text-ink-3">
            {c.service_display ?? c.service_code}
            {/^\d{5}$/.test(c.service_code) && <span className="ml-1.5 font-mono text-xs">CPT {c.service_code}</span>}
            {c.diagnosis_codes.length > 0 && <span className="ml-1.5 font-mono text-xs">· {c.diagnosis_codes.join(', ')}</span>}
          </p>
        </div>
        <div className="ml-auto flex items-center gap-3">
          <StageBar c={c} />
          <StatusPill tone={STATUS[c.status].tone}>{STATUS[c.status].label}</StatusPill>
          <Button size="sm" onClick={run} disabled={running || !canRun} className="bg-neutral-900 text-white hover:bg-neutral-800"
            title={canRun ? 'Run the LangGraph workflow' : 'No agent step is waiting on this case'}>
            {running ? <Loader2 className="animate-spin" /> : <Play />} {running ? 'Agents working…' : 'Run agents'}
          </Button>
        </div>
      </div>
      <PayerResponseCard audit={c.audit} />
      {c.request?.appointment && <AppointmentCard a={c.request.appointment} />}
      {c.status === 'needs_review' && c.request && (c.stage === 'human_review' || c.stage === 'follow_up') && (
        <ApprovalBar caseId={c.id} onDone={refresh}
          label={c.stage === 'follow_up' ? (c.request.followup?.kind === 'appeal' ? 'Send appeal to payer' : 'Send reply to payer') : 'Submit request to payer'} />
      )}
      {c.next_action && (
        <div className="mb-4 rounded-lg border border-line bg-white px-3.5 py-2.5 text-[13px]">
          <span className="text-ink-3">Next action:</span> <b className="font-semibold">{c.next_action}</b>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_340px]">
        <div className="flex flex-col gap-4">
          <Panel icon={Workflow} title="Agent thread" meta={`${thread.data?.length ?? 0} steps · LangGraph`}>
            {line && (
              <div className="flex items-center gap-2 border-b border-[#efeeea] bg-brand-bg px-3.5 py-2 text-[12.5px] text-brand">
                {running && <Loader2 className="size-3.5 animate-spin" />} {line}
              </div>
            )}
            {thread.data?.length ? <AgentThread messages={thread.data} isRunning={running} /> : <div className="px-4 py-8 text-center text-ink-3">{thread.loading ? 'Loading agent steps…' : thread.error ? `Could not load the thread: ${thread.error}` : 'No agent steps yet.'}</div>}
          </Panel>
          {portal.data?.[0] && (
            <Panel icon={Globe} title="Payer portal session" meta={`browser agent · ${portal.data[0].portal} · ${portal.data[0].steps.length} steps`}>
              <BrowserReplay key={portal.data[0].id} session={portal.data[0]} />
            </Panel>
          )}
          {c.request && (
            <Panel icon={FileText} title="Prior auth request" meta="Da Vinci PAS · X12 278 · letter">
              <RequestPanel request={c.request} />
            </Panel>
          )}
          {(c.requirements.length > 0 || ['policy_match', 'prepare'].includes(c.stage)) && (
            <Panel icon={ListChecks} title="Payer criteria"
              meta={c.requirements.length ? `${c.requirements[0].policy_id} · demo policy · ${c.requirements.filter((r) => r.result === 'met').length}/${c.requirements.length} met` : undefined}>
              <CriteriaChecklist items={c.requirements} evidence={c.evidence} />
            </Panel>
          )}
          <Panel icon={FileSearch} title="Evidence" meta={`${c.evidence.length} facts · ${noteFacts} quoted from notes`}>
            <EvidenceList items={c.evidence} />
          </Panel>
        </div>
        <div className="flex flex-col gap-4">
          {openTasks.length > 0 && (
            <Panel icon={ClipboardList} title="Open tasks" meta={`${openTasks.length}`}>
              <TaskList tasks={openTasks} />
            </Panel>
          )}
          {c.stage !== 'closed' && (
            <Panel icon={FilePlus2} title="Add outside record">
              <AddRecordForm caseId={c.id} onDone={refresh} />
            </Panel>
          )}
          <Panel icon={ShieldCheck} title="Coverage">
            <CoverageCard payer={c.payer} coverage={c.coverage} />
          </Panel>
          <Panel icon={Activity} title="Audit trail" meta={`${c.audit.length} events`}>
            <ActivityFeed events={[...c.audit].reverse()} />
          </Panel>
        </div>
      </div>
    </Page>
  )
}
