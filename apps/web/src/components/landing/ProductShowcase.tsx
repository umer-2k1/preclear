import { useEffect, useState } from 'react'

import { SCREENS } from './content'

const ROTATE_MS = 6500

/** Real app screens as tabs. Rotates by itself until the visitor picks one. */
export function ProductShowcase() {
  const [active, setActive] = useState(0)
  const [auto, setAuto] = useState(true)

  useEffect(() => {
    if (!auto || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const t = window.setInterval(() => setActive((a) => (a + 1) % SCREENS.length), ROTATE_MS)
    return () => window.clearInterval(t)
  }, [auto])

  return (
    <div className="grid gap-8 lg:grid-cols-[minmax(0,4fr)_minmax(0,7fr)] lg:items-center">
      <div role="tablist" aria-label="Product screens" aria-orientation="vertical" className="order-2 grid gap-2 lg:order-1">
        {SCREENS.map((s, i) => {
          const on = i === active
          return (
            <button
              key={s.id}
              role="tab"
              id={`tab-${s.id}`}
              aria-selected={on}
              aria-controls={`panel-${s.id}`}
              onClick={() => { setActive(i); setAuto(false) }}
              className={`relative overflow-hidden rounded-2xl border p-5 text-left transition ${on ? 'border-[#e7e3d9] bg-white shadow-[0_10px_30px_-12px_rgba(0,0,0,.15)]' : 'border-transparent hover:bg-white/60'}`}
            >
              <span className={`text-xs font-semibold tracking-wide uppercase ${on ? 'text-brand' : 'text-neutral-400'}`}>{s.tab}</span>
              <span className={`mt-1 block font-semibold ${on ? 'text-neutral-900' : 'text-neutral-600'}`}>{s.title}</span>
              <span className={`mt-1 block text-sm leading-relaxed ${on ? 'text-neutral-600' : 'text-neutral-500'}`}>{s.body}</span>
              {on && auto && <span key={active} aria-hidden className="absolute bottom-0 left-0 h-0.5 animate-[grow_6.5s_linear] bg-brand" />}
            </button>
          )
        })}
      </div>
      <div className="order-1 lg:order-2">
        <div className="rounded-[18px] bg-white p-1.5 shadow-[0_30px_80px_-20px_rgba(11,23,20,.35)] ring-1 ring-black/5 sm:rounded-[22px] sm:p-2">
          <div className="flex items-center gap-1.5 px-2.5 pt-1 pb-2" aria-hidden>
            <i className="size-2.5 rounded-full bg-neutral-200" /><i className="size-2.5 rounded-full bg-neutral-200" /><i className="size-2.5 rounded-full bg-neutral-200" />
            <span className="mx-auto truncate rounded-md bg-neutral-100 px-3 py-0.5 text-[11px] text-neutral-500">Preclear AI · {SCREENS[active].tab}</span>
          </div>
          <div className="relative aspect-[2414/1800] overflow-hidden rounded-xl bg-[#f6f6f4]">
            {SCREENS.map((s, i) => (
              <img
                key={s.id}
                id={`panel-${s.id}`}
                role="tabpanel"
                aria-labelledby={`tab-${s.id}`}
                aria-hidden={i !== active}
                src={s.img}
                alt={s.alt}
                width={1800}
                height={1342}
                loading={i === 0 ? 'eager' : 'lazy'}
                className={`absolute inset-0 size-full object-cover object-top transition-opacity duration-500 ${i === active ? 'opacity-100' : 'opacity-0'}`}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
