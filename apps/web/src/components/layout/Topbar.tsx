import { Bell, Building2, ChevronRight, Search } from 'lucide-react'
import { useLocation } from 'react-router-dom'

import { NAV } from '@/lib/nav'

function useTitle() {
  const { pathname } = useLocation()
  if (pathname.startsWith('/cases/')) return pathname.split('/')[2]
  return NAV.find((n) => n.to === pathname)?.label ?? ''
}

export function Topbar() {
  const title = useTitle()
  return (
    <header className="flex h-13.5 shrink-0 items-center gap-3 border-b border-line bg-white px-5.5 text-[13px]">
      <div className="flex items-center gap-1.5 font-medium text-ink-3">
        <Building2 className="size-[15px]" />
        Riverside Spine &amp; Orthopedics
        <ChevronRight className="size-[15px]" />
        <span className="font-semibold text-neutral-900">{title}</span>
      </div>
      <div className="ml-auto flex w-75 items-center gap-2 rounded-lg border border-line bg-[#fbfbfa] px-2.5 py-1.5 text-ink-4">
        <Search className="size-[15px]" />
        Search cases, patients, payers
        <kbd className="ml-auto rounded border border-line bg-white px-1.5 font-mono text-[10.5px] text-ink-3">⌘K</kbd>
      </div>
      <div className="flex items-center gap-1.5 rounded-full bg-st-amber-bg px-2.5 py-1 text-[11.5px] font-semibold text-st-amber">
        <span className="size-1.5 rounded-full bg-amber-500" />
        Sandbox · synthetic data
      </div>
      <Bell className="size-[15px] text-ink-3" />
    </header>
  )
}
