import { CheckCircle2, Eye, Globe, Loader2, Lock, MousePointerClick, Type, X, XCircle } from 'lucide-react'
import { useEffect, useRef } from 'react'

import type { BrowserStep } from '@/lib/api'
import type { LiveBrowser } from '@/components/thread/useCaseLive'

const ICON = { open: Globe, type: Type, click: MousePointerClick, read: Eye } as const
const VERB: Record<string, string> = { open: 'Opened', type: 'Typed in', click: 'Clicked', read: 'Read' }
const PORTAL: Record<string, string> = { northwind: 'Northwind Health provider website' }

function Step({ s, current }: { s: BrowserStep; current: boolean }) {
  const Icon = ICON[s.action as keyof typeof ICON] ?? Globe
  return (
    <li className={`flex gap-2.5 rounded-md px-2.5 py-1.5 text-[12.5px] ${current ? 'bg-brand-bg' : ''}`}>
      <span className="mt-0.5 grid size-5 shrink-0 place-items-center rounded bg-white text-ink-3 ring-1 ring-line">
        {current ? <Loader2 className="size-3 animate-spin text-brand" /> : <Icon className="size-3" />}
      </span>
      <span className="min-w-0">
        <span className="font-semibold">{VERB[s.action] ?? s.action}</span> {s.target}
        {s.value && <span className="block truncate text-ink-3">{s.value}</span>}
      </span>
    </li>
  )
}

/** The browser agent's screen, live, in a panel that slides in from the left (SPEC-015).
 *  Screen left, steps right, so the step list never covers the screen. */
export function LivePreview({ open, onClose, browser, frame }: {
  open: boolean
  onClose: () => void
  browser: LiveBrowser | null
  frame: string | null
}) {
  const list = useRef<HTMLOListElement>(null)
  const live = browser?.status === 'running'
  const steps = browser?.steps ?? []

  useEffect(() => {
    if (!open) return
    const key = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [open, onClose])
  useEffect(() => {
    list.current?.scrollTo({ top: list.current.scrollHeight, behavior: 'smooth' })
  }, [steps.length])

  return (
    <aside aria-hidden={!open} aria-label="Live preview of the browser agent"
      className={`fixed inset-y-0 left-0 z-50 flex w-[min(1180px,96vw)] flex-col border-r border-line bg-[#fbfbfa] shadow-2xl transition-transform duration-300 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
      <header className="flex items-center gap-2.5 border-b border-line bg-white px-4 py-3">
        {live
          ? <span className="flex items-center gap-1.5 rounded-full bg-red-50 px-2 py-0.5 text-[11px] font-bold tracking-wide text-red-600"><span className="size-2 animate-pulse rounded-full bg-red-600" />LIVE</span>
          : browser?.status === 'done' ? <CheckCircle2 className="size-4 text-st-green" />
          : browser?.status === 'error' ? <XCircle className="size-4 text-st-red" /> : null}
        <div className="leading-tight">
          <div className="font-semibold">Live preview</div>
          <div className="text-xs text-ink-3">
            {browser ? `Browser agent on the ${PORTAL[browser.portal] ?? `${browser.portal} website`}` : 'The browser agent\'s screen shows here while it works'}
          </div>
        </div>
        <button onClick={onClose} aria-label="Close live preview" className="ml-auto rounded-md p-1.5 text-ink-3 hover:bg-[#f4f4f2]"><X className="size-4" /></button>
      </header>

      <div className="grid min-h-0 flex-1 grid-cols-1 gap-3 overflow-y-auto p-4 md:grid-cols-[minmax(0,1fr)_280px] md:overflow-hidden">
        <div className="flex min-h-0 flex-col gap-3 md:overflow-y-auto">
        <div className="shrink-0 overflow-hidden rounded-lg border border-line bg-white shadow-sm">
          <div className="flex items-center gap-2 border-b border-line bg-[#f4f4f2] px-3 py-2">
            <span className="flex gap-1.5"><i className="size-2.5 rounded-full bg-[#ff5f57]" /><i className="size-2.5 rounded-full bg-[#febc2e]" /><i className="size-2.5 rounded-full bg-[#28c840]" /></span>
            <div className="flex min-w-0 flex-1 items-center gap-1.5 rounded-md bg-white px-2.5 py-1 font-mono text-[11.5px] text-ink-3 ring-1 ring-line">
              <Lock className="size-3 shrink-0" /><span className="truncate">{browser?.url ?? 'about:blank'}</span>
            </div>
          </div>
          <div className="grid aspect-[1100/820] place-items-center bg-[#f7f7f5]">
            {frame
              ? <img src={`data:image/jpeg;base64,${frame}`} alt="The browser agent's screen" className="block size-full object-contain" />
              : (
                <div className="max-w-sm px-6 text-center text-[13px] text-ink-3">
                  {live ? <><Loader2 className="mx-auto mb-2 size-5 animate-spin" />Opening the browser…</>
                    : <>Nothing live right now. Some insurers take requests only on their website. When the agents send such a request, you watch the browser agent fill the form here, live.</>}
                </div>
              )}
          </div>
        </div>

        {browser?.status === 'done' && browser.result && (
          <div className="flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2.5 text-[13px] text-emerald-900">
            <CheckCircle2 className="size-4" /> The insurer website answered: <b>{browser.result.display}</b>
            <span className="ml-auto font-mono text-xs">{browser.result.ref}</span>
          </div>
        )}
        {browser?.status === 'error' && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2.5 text-[13px] text-red-900">The browser agent stopped: {browser.error}</div>
        )}
        </div>

        {steps.length > 0 && (
          <div className="flex min-h-0 flex-col rounded-lg border border-line bg-white p-2 shadow-sm">
            <div className="px-2.5 pt-1 pb-1.5 text-[11px] font-semibold tracking-wide text-ink-4 uppercase">What the agent did · {steps.length} steps</div>
            <ol ref={list} className="flex max-h-72 min-h-0 flex-1 flex-col gap-0.5 overflow-y-auto md:max-h-none">
              {steps.map((s, i) => <Step key={s.n} s={s} current={live && i === steps.length - 1} />)}
            </ol>
          </div>
        )}
      </div>
    </aside>
  )
}
