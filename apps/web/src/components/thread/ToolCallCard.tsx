import { BookOpen, Bot, CalendarCheck, ChevronRight, Database, FileText, Globe, Network, Send, Wrench } from 'lucide-react'

const TOOL: Record<string, { label: string; Icon: typeof Wrench; cls: string }> = {
  'fhir.read': { label: 'FHIR read', Icon: Database, cls: 'text-sky-600 bg-sky-50' },
  'stedi.eligibility': { label: 'Stedi 270/271', Icon: Network, cls: 'text-emerald-700 bg-emerald-50' },
  'policy.rule_lookup': { label: 'Payer rule lookup', Icon: BookOpen, cls: 'text-amber-700 bg-amber-50' },
  'llm.extract': { label: 'LLM extract', Icon: Bot, cls: 'text-violet-700 bg-violet-50' },
  'policy.load': { label: 'Load payer policy', Icon: BookOpen, cls: 'text-amber-700 bg-amber-50' },
  'llm.match': { label: 'LLM criteria match', Icon: Bot, cls: 'text-violet-700 bg-violet-50' },
  'llm.letter': { label: 'LLM letter', Icon: Bot, cls: 'text-violet-700 bg-violet-50' },
  'request.build_pas': { label: 'Build PAS bundle', Icon: FileText, cls: 'text-sky-700 bg-sky-50' },
  'pas.submit': { label: 'PAS Claim/$submit', Icon: Send, cls: 'text-emerald-700 bg-emerald-50' },
  'portal.submit': { label: 'Browser agent · payer portal', Icon: Globe, cls: 'text-teal-700 bg-teal-50' },
  'llm.followup': { label: 'LLM reply / appeal', Icon: Bot, cls: 'text-violet-700 bg-violet-50' },
  'ehr.book_appointment': { label: 'EHR · book appointment', Icon: CalendarCheck, cls: 'text-emerald-700 bg-emerald-50' },
}

function toolInfo(name: string) {
  const base = name.split(':')[0]
  const t = TOOL[base] ?? { label: base, Icon: Wrench, cls: 'text-neutral-600 bg-neutral-100' }
  const sub = name.includes(':') ? name.split(':')[1] : null
  return { ...t, label: sub ? `${t.label} · ${sub}` : t.label }
}

function oneLine(v: unknown): string {
  if (!v || typeof v !== 'object') return String(v ?? '')
  return Object.entries(v as Record<string, unknown>)
    .filter(([, x]) => x !== null && x !== undefined && !(Array.isArray(x) && !x.length) && typeof x !== 'object')
    .slice(0, 4)
    .map(([k, x]) => `${k}: ${String(x)}`)
    .join(' · ')
}

/** One tool call: name, short result, and full args/result on expand. */
export function ToolCallCard({ toolName, args, result }: { toolName: string; args: unknown; result: unknown }) {
  const t = toolInfo(toolName)
  const failed = !!result && typeof result === 'object' && ('error' in result ? !!(result as { error?: unknown }).error : false)
  return (
    <details className="group rounded-md border border-line bg-white">
      <summary className="flex cursor-pointer list-none items-center gap-2 px-2.5 py-1.5 text-[12.5px]">
        <span className={`grid size-5 place-items-center rounded ${t.cls}`}><t.Icon className="size-3" /></span>
        <span className="shrink-0 font-medium whitespace-nowrap">{t.label}</span>
        <span className={`truncate text-ink-3 ${failed ? 'text-st-red' : ''}`}>{oneLine(result)}</span>
        <ChevronRight className="ml-auto size-3 shrink-0 text-ink-4 transition group-open:rotate-90" />
      </summary>
      <div className="grid gap-2 border-t border-[#efeeea] px-2.5 py-2 md:grid-cols-2">
        {[['Input', args], ['Result', result]].map(([k, v]) => (
          <div key={k as string} className="min-w-0">
            <div className="mb-1 text-[10.5px] font-medium tracking-wide text-ink-4 uppercase">{k as string}</div>
            <pre className="max-h-60 overflow-auto rounded bg-[#fbfbfa] p-2 font-mono text-[11px] leading-snug">{JSON.stringify(v, null, 2)}</pre>
          </div>
        ))}
      </div>
    </details>
  )
}
