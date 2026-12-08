import { Check, MousePointer2 } from 'lucide-react'
import { useEffect, useState } from 'react'

// Hero visual: the browser agent filling a fictional insurer website (SPEC-016).
const FIELDS = [
  ['Member ID', 'NWH-448120'],
  ['Date of birth', '03/14/1978'],
  ['Patient', 'Maria Alvarez'],
  ['Test', 'MRI, lower back'],
  ['Diagnosis', 'Leg pain, lower back'],
  ['Clinic', 'Cedar Grove Clinic'],
] as const
const STEPS = ['Opened the insurance portal', 'Signed in', 'Filled 6 fields', 'Attached 3 records', 'Submitted', 'Approved']
const TOTAL = 12 // ticks per loop

function stepsDone(t: number) {
  if (t >= 11) return 6
  if (t >= 10) return 5
  if (t >= 9) return 4
  if (t >= 8) return 3
  if (t >= 2) return 2
  return Math.min(t + 1, 2)
}

export function AgentDemo() {
  // Start at the finished frame, so the server-rendered HTML shows a full form.
  const [t, setT] = useState(TOTAL - 1)
  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    setT(0)
    const id = window.setInterval(() => setT((v) => (v + 1) % TOTAL), 900)
    return () => window.clearInterval(id)
  }, [])
  const filled = Math.max(0, Math.min(6, t - 1))
  const active = t >= 2 && t < 8 ? t - 2 : -1
  const done = stepsDone(t)
  const approved = t >= 11

  return (
    <div className="relative grid gap-4 lg:grid-cols-[minmax(0,1fr)_260px]" aria-label="The Preclear AI browser agent filling an insurance portal form">
      <div className="overflow-hidden rounded-2xl border border-[#e7e3d9] bg-white shadow-[0_30px_80px_rgba(24,24,27,.12)]">
        <div className="flex items-center gap-2 border-b border-[#eeebe3] bg-[#f4f2ed] px-4 py-2.5">
          <span className="size-2.5 rounded-full bg-[#d9d6cd]" /><span className="size-2.5 rounded-full bg-[#d9d6cd]" /><span className="size-2.5 rounded-full bg-[#d9d6cd]" />
          <span className="ml-2 min-w-0 flex-1 truncate rounded-md border border-[#e7e3d9] bg-white px-3 py-1 text-xs text-neutral-500">provider.northwind-health.example</span>
          <span className="flex items-center gap-1.5 rounded-full bg-red-50 px-2 py-0.5 text-[11px] font-semibold text-red-600"><span className="size-1.5 animate-pulse rounded-full bg-red-500" />Live</span>
        </div>
        <div className="relative p-5 sm:p-6">
          <div className="mb-1 flex items-center gap-2 text-sm font-bold text-[#1e3a8a]">
            <span className="grid size-6 place-items-center rounded-md bg-[#1e3a8a] text-xs text-white">N</span>Northwind Health · Insurance portal
          </div>
          <div className="mb-4 text-lg font-semibold tracking-tight text-neutral-900">New prior authorization request</div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {FIELDS.map(([label, value], i) => (
              <div key={label} className="relative">
                <div className="mb-1 text-xs font-medium text-neutral-500">{label}</div>
                <div className={`h-10 truncate rounded-lg border-2 px-3 text-sm leading-9 font-medium transition-colors ${i === active ? 'border-[#14b8a6] ring-4 ring-[#14b8a6]/15' : 'border-[#ebe8e1]'}`}>
                  {i < filled || t === TOTAL - 1 || approved ? value : ''}
                </div>
                {i === active && (
                  <div className="pointer-events-none absolute top-9 right-6 z-10 flex items-start gap-1" aria-hidden>
                    <MousePointer2 className="size-5 fill-[#0f766e] text-white drop-shadow" />
                    <span className="mt-3 rounded-full bg-[#0f766e] px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-white shadow">Preclear AI</span>
                  </div>
                )}
              </div>
            ))}
          </div>
          <div className="mt-4 flex flex-wrap items-center gap-2">
            {['Visit note', 'PT note', 'MRI order'].map((d) => (
              <span key={d} className={`rounded-md border border-[#ebe8e1] px-2 py-1 text-xs font-medium transition-opacity ${t >= 8 ? 'opacity-100' : 'opacity-30'}`}>PDF · {d}</span>
            ))}
            <span className={`ml-auto rounded-lg px-4 py-2 text-sm font-semibold text-white transition-colors ${t >= 10 ? 'bg-green-600' : 'bg-[#1e3a8a]'}`}>{t >= 10 ? 'Submitted' : 'Submit'}</span>
          </div>
          {approved && (
            <div className="absolute inset-x-5 bottom-5 flex items-center gap-3 rounded-xl border-2 border-green-600 bg-green-50 px-4 py-3 sm:inset-x-6">
              <span className="grid size-8 place-items-center rounded-full bg-green-600"><Check className="size-5 text-white" /></span>
              <div><div className="font-semibold text-green-700">Approved</div><div className="text-xs text-neutral-600">Reference NWH-7A152161</div></div>
            </div>
          )}
        </div>
      </div>
      <div className="rounded-2xl border border-[#e7e3d9] bg-white p-4 shadow-[0_20px_60px_rgba(24,24,27,.08)]">
        <div className="mb-2 text-sm font-semibold">Agent at work</div>
        <ol className="space-y-1">
          {STEPS.map((s, i) => (
            <li key={s} className={`flex items-center gap-2.5 border-t border-[#f1efe9] py-2 text-sm font-medium transition-opacity ${i < done ? 'opacity-100' : 'opacity-35'}`}>
              <span className={`grid size-5 shrink-0 place-items-center rounded-full ${i < done ? 'bg-green-600' : 'border-2 border-neutral-300'}`}>{i < done && <Check className="size-3.5 text-white" />}</span>
              {s}
            </li>
          ))}
        </ol>
      </div>
    </div>
  )
}
