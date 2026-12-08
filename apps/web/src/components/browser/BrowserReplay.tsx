import { ChevronLeft, ChevronRight, MousePointerClick, Pause, Play, Type, Eye, Globe } from 'lucide-react'
import { useEffect, useState } from 'react'

import type { BrowserSession } from '@/lib/api'
import { useApiImage } from '@/lib/live'

const STEP_MS = 900
const ICON = { open: Globe, type: Type, click: MousePointerClick, read: Eye } as const

/** Step through a browser agent run: screenshot with the agent cursor, plus the step list. */
export function BrowserReplay({ session }: { session: BrowserSession }) {
  const steps = session.steps
  const [i, setI] = useState(steps.length - 1)
  const [playing, setPlaying] = useState(false)

  useEffect(() => {
    if (!playing) return
    if (i >= steps.length - 1) {
      setPlaying(false)
      return
    }
    const id = setTimeout(() => setI(i + 1), STEP_MS)
    return () => clearTimeout(id)
  }, [playing, i, steps.length])

  if (!steps.length) return <div className="px-3.5 py-6 text-center text-ink-3">No steps recorded ({session.status}).</div>
  const step = steps[Math.max(0, i)]
  return <ReplayView steps={steps} step={step} i={i} setI={setI} playing={playing} setPlaying={setPlaying} play={() => { if (i >= steps.length - 1) setI(0); setPlaying(true) }} />
}

function ReplayView({ steps, step, i, setI, playing, setPlaying, play }: {
  steps: BrowserSession['steps']; step: BrowserSession['steps'][number]; i: number; setI: (n: number) => void
  playing: boolean; setPlaying: (p: boolean) => void; play: () => void
}) {
  const src = useApiImage(step.screenshot)
  return (
    <div className="grid gap-3 p-3 lg:grid-cols-[minmax(0,1fr)_260px]">
      <div>
        <div className="overflow-hidden rounded-lg border border-line bg-[#f3f5f8]">
          <div className="flex items-center gap-2 border-b border-line bg-white px-3 py-1.5 font-mono text-[11px] text-ink-3">
            <span className="flex gap-1"><i className="size-2 rounded-full bg-[#e8e7e3]" /><i className="size-2 rounded-full bg-[#e8e7e3]" /><i className="size-2 rounded-full bg-[#e8e7e3]" /></span>
            <span className="truncate">{step.url}</span>
          </div>
          <img src={src} alt={`Step ${step.n}: ${step.action} ${step.target}`} className="block w-full" />
        </div>
        <div className="mt-2 flex items-center gap-2">
          <button onClick={() => setI(Math.max(0, i - 1))} className="rounded-md border border-line p-1" aria-label="Previous step"><ChevronLeft className="size-4" /></button>
          <button onClick={playing ? () => setPlaying(false) : play} className="flex items-center gap-1.5 rounded-md bg-brand px-2.5 py-1 text-xs font-semibold text-white">
            {playing ? <Pause className="size-3.5" /> : <Play className="size-3.5" />} {playing ? 'Pause' : 'Replay'}
          </button>
          <button onClick={() => setI(Math.min(steps.length - 1, i + 1))} className="rounded-md border border-line p-1" aria-label="Next step"><ChevronRight className="size-4" /></button>
          <span className="ml-auto font-mono text-[11px] text-ink-3">step {step.n} / {steps.length}</span>
        </div>
      </div>
      <ol className="max-h-[520px] space-y-0.5 overflow-y-auto text-xs">
        {steps.map((s, k) => {
          const Icon = ICON[s.action as keyof typeof ICON] ?? Globe
          return (
            <li key={s.n}>
              <button
                onClick={() => { setPlaying(false); setI(k) }}
                className={`flex w-full items-start gap-2 rounded-md px-2 py-1.5 text-left ${k === i ? 'bg-brand-bg' : 'hover:bg-[#fcfcfa]'}`}
              >
                <Icon className="mt-0.5 size-3.5 shrink-0 text-brand" />
                <span className="min-w-0">
                  <span className="font-semibold capitalize">{s.action}</span> {s.target}
                  {s.value && <span className="block truncate font-mono text-[10.5px] text-ink-3">{s.value}</span>}
                </span>
              </button>
            </li>
          )
        })}
      </ol>
    </div>
  )
}
