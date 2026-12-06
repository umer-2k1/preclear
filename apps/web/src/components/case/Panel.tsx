import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

/** White card with a titled header, as used across the case page. */
export function Panel({ icon: Icon, title, meta, children }: { icon: LucideIcon; title: string; meta?: ReactNode; children: ReactNode }) {
  return (
    <section className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
      <header className="flex items-center gap-2 border-b border-[#efeeea] px-3.5 py-3 font-semibold">
        <Icon className="size-[15px]" /> {title}
        {meta && <span className="ml-auto text-xs font-normal text-ink-3">{meta}</span>}
      </header>
      {children}
    </section>
  )
}
