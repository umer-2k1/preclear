import {
  Bot, CalendarCheck, ChevronRight, Code2, FilePlus2, FileSearch, FileText, Globe, Inbox, ListChecks,
  MailQuestion, Send, ShieldCheck, UserCheck,
} from 'lucide-react'
import { useState } from 'react'

import { BrowserReplay } from '@/components/browser/BrowserReplay'
import { RuleCompare } from '@/components/case/RuleCompare'
import { ReasoningBlock } from '@/components/thread/ReasoningBlock'
import { ToolCallCard } from '@/components/thread/ToolCallCard'
import type { BrowserSession, CaseDetail, Evidence } from '@/lib/api'
import type { StepCardData, ThreadMsg } from '@/lib/thread'
import { diagnosisText, procedureText } from '@/lib/plain'
import { cn } from '@/lib/utils'

const ICON: Record<StepCardData['kind'], typeof Bot> = {
  intake: Inbox, coverage: ShieldCheck, evidence: FileSearch, policy: ListChecks, prepare: FileText,
  review: UserCheck, submit: Send, portal: Globe, followup: MailQuestion, schedule: CalendarCheck,
  document: FilePlus2, other: Bot,
}

const TONE: Record<StepCardData['tone'], { icon: string; mark: string }> = {
  ok: { icon: 'bg-emerald-50 text-emerald-700', mark: 'text-emerald-700' },
  warn: { icon: 'bg-amber-50 text-amber-700', mark: 'text-amber-800' },
  bad: { icon: 'bg-red-50 text-red-700', mark: 'text-red-700' },
  info: { icon: 'bg-sky-50 text-sky-700', mark: 'text-sky-700' },
}

const time = (iso: string) => new Date(iso).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })

/** Up to 3 quotes, best first: what the agent actually found in the notes. */
function Quotes({ items }: { items: Evidence[] }) {
  const ORDER = ['Conservative therapy', 'Exam finding', 'Symptom duration', 'Red flags']
  const rank = (e: Evidence) => (ORDER.indexOf(e.label) + 1 || 9)
  const top = items.filter((e) => e.quote).sort((a, b) => rank(a) - rank(b)).slice(0, 3)
  if (!top.length) return null
  return (
    <div className="mt-2.5 flex flex-col gap-1.5">
      {top.map((e) => (
        <figure key={e.id} className="border-l-[3px] border-sky-300 bg-[#f7f9fb] px-3 py-1.5">
          <blockquote className="font-serif text-[13.5px] leading-snug text-neutral-800">“{e.quote}”</blockquote>
          <figcaption className="mt-0.5 text-[11px] text-ink-4">{e.label} · {e.source_ref.includes('CaseDocument') ? 'outside record' : 'doctor note'}</figcaption>
        </figure>
      ))}
    </div>
  )
}

/** A row of small labelled facts, for steps whose result is a few values. */
function Facts({ items }: { items: [string, string | null | undefined][] }) {
  const shown = items.filter(([, v]) => v)
  if (!shown.length) return null
  return (
    <dl className="mt-2.5 grid grid-cols-[repeat(auto-fit,minmax(150px,1fr))] gap-2">
      {shown.map(([k, v]) => (
        <div key={k} className="rounded-lg bg-[#f7f6f3] px-3 py-2">
          <dt className="text-[10.5px] font-semibold tracking-wide text-ink-4 uppercase">{k}</dt>
          <dd className="mt-0.5 text-[13px] font-medium">{v}</dd>
        </div>
      ))}
    </dl>
  )
}

/** One agent step in plain words. The raw reasoning and tool calls sit behind "Technical details". */
export function StepCard({ m, c, sessions, latestPolicy }: {
  m: ThreadMsg; c: CaseDetail; sessions: BrowserSession[]; latestPolicy: boolean
}) {
  const [open, setOpen] = useState(false)
  const card = m.card ?? { kind: 'other', agent: m.agent, title: m.agent, summary: '', tone: 'info' as const }
  const Icon = ICON[card.kind]
  const tone = TONE[card.tone]
  const technical = m.parts.some((p) => p.type !== 'text') || !!m.meta.model
  const session = card.browser_session_id ? sessions.find((s) => s.id === card.browser_session_id) : undefined
  const evidence = card.kind === 'evidence'
    ? c.evidence.filter((e) => (card.document_id ? e.source_ref.endsWith(`CaseDocument/${card.document_id}`) : e.source_ref.includes('DocumentReference')))
    : []

  return (
    <article className="relative flex gap-3 pb-5 last:pb-1">
      <div className={cn('z-10 grid size-8 shrink-0 place-items-center rounded-full ring-4 ring-white', tone.icon)}>
        <Icon className="size-4" />
      </div>
      <div className="min-w-0 flex-1 pt-0.5">
        <div className="flex items-baseline gap-2">
          <h3 className="text-[14px] font-semibold">{card.title}</h3>
          <span className="ml-auto shrink-0 text-[11px] text-ink-4">{card.agent} · {time(m.created_at)}</span>
        </div>
        {card.summary && <p className="mt-0.5 text-[13px] leading-relaxed text-neutral-600">{card.summary}</p>}

        {card.kind === 'intake' && (
          <Facts items={[['Patient', c.patient_name], ['Test ordered', procedureText(c)],
            ['Reason', c.diagnosis_codes.map((d) => diagnosisText(d)).filter(Boolean).join(', ') || null], ['Insurance', c.payer]]} />
        )}
        {card.kind === 'coverage' && c.coverage && (
          <Facts items={[['Insurer', c.payer], ['Plan active', c.coverage.active ? 'Yes' : c.coverage.active === false ? 'No' : 'Not confirmed'],
            ['Needs approval', { required: 'Yes', not_required: 'No', unknown: 'Not clear' }[c.coverage.decision]]]} />
        )}
        {card.kind === 'evidence' && <Quotes items={evidence} />}
        {card.kind === 'prepare' && c.request?.letter && (
          <details className="mt-2.5 rounded-lg border border-line bg-white">
            <summary className="cursor-pointer px-3 py-2 text-[12.5px] font-medium">Read the letter to the insurer</summary>
            <p className="border-t border-[#efeeea] px-3 py-2.5 text-[13px] leading-relaxed whitespace-pre-wrap">{c.request.letter}</p>
          </details>
        )}
        {card.kind === 'submit' && card.tone !== 'info' && (
          <div className={cn('mt-2.5 inline-flex items-center gap-2 rounded-full px-3 py-1 text-[13px] font-semibold',
            card.tone === 'ok' ? 'bg-emerald-100 text-emerald-800' : card.tone === 'bad' ? 'bg-red-100 text-red-800' : 'bg-amber-100 text-amber-900')}>
            {card.tone === 'ok' ? 'Approved' : card.tone === 'bad' ? (card.title.includes('send') ? 'Not sent' : 'Denied') : 'More information requested'}
          </div>
        )}
        {card.kind === 'policy' && (card.results?.length || latestPolicy) && (
          <RuleCompare title={card.policy_title} evidence={c.evidence}
            results={card.results?.length ? card.results : c.requirements.map((r) => ({ text: r.text, result: r.result, evidence_ids: r.evidence_ids, rationale: r.rationale }))} />
        )}
        {card.kind === 'portal' && session && (
          <div className="mt-2.5 overflow-hidden rounded-lg border border-line"><BrowserReplay session={session} /></div>
        )}
        {card.kind === 'schedule' && c.request?.appointment && (
          <div className="mt-2.5 inline-flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-[13px] text-emerald-900">
            <CalendarCheck className="size-4" />
            {new Date(c.request.appointment.start).toLocaleString('en-US', { weekday: 'long', month: 'long', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZone: 'America/Chicago' })}
          </div>
        )}

        {technical && (
          <button onClick={() => setOpen(!open)} className="mt-2 inline-flex items-center gap-1 text-[11.5px] text-ink-4 hover:text-neutral-700">
            <Code2 className="size-3.5" /> Technical details
            <ChevronRight className={cn('size-3 transition', open && 'rotate-90')} />
          </button>
        )}
        {open && (
          <div className="mt-1.5 flex flex-col gap-1.5 rounded-lg bg-[#fafaf8] p-2">
            {m.meta.model && (
              <div className="font-mono text-[10.5px] text-violet-700">{m.meta.model} · {m.meta.tokens_in}→{m.meta.tokens_out} tokens</div>
            )}
            {m.parts.map((p, i) =>
              p.type === 'reasoning' ? <ReasoningBlock key={i} text={p.text} />
                : p.type === 'tool-call' ? <ToolCallCard key={i} toolName={p.toolName} args={p.args} result={p.result} />
                  : <p key={i} className="text-[12px] text-neutral-600">{p.text}</p>)}
          </div>
        )}
      </div>
    </article>
  )
}
