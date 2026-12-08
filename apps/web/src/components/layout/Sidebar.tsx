import { ChevronsUpDown, ShieldCheck } from 'lucide-react'
import { Link, NavLink } from 'react-router-dom'

import { NAV } from '@/lib/nav'
import { cn } from '@/lib/utils'

const groups = [...new Set(NAV.map((n) => n.group))]

export function Sidebar() {
  return (
    <aside className="flex w-58 shrink-0 flex-col border-r border-line bg-[#fcfcfb] px-2.5 py-3.5">
      <Link to="/" title="Preclear AI home page" className="flex items-center gap-2.5 px-2 pb-4">
        <div className="grid size-7 place-items-center rounded-lg bg-gradient-to-br from-brand to-brand-2 text-white">
          <ShieldCheck className="size-4" />
        </div>
        <div className="leading-tight">
          <div className="text-[15px] font-semibold tracking-tight">Preclear <span className="text-brand">AI</span></div>
          <div className="text-[11px] font-medium text-ink-3">Prior auth operations</div>
        </div>
      </Link>

      <nav className="flex flex-col gap-0.5 text-[13px]">
        {groups.map((g) => (
          <div key={g || 'top'} className="flex flex-col gap-0.5">
            {g && <div className="px-2.5 pt-3.5 pb-1.5 text-[11px] font-semibold uppercase tracking-wide text-ink-4">{g}</div>}
            {NAV.filter((n) => n.group === g).map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/dashboard'}
                className={({ isActive }) =>
                  cn(
                    'flex items-center gap-2.5 rounded-md border border-transparent px-2.5 py-1.5 font-medium text-neutral-600 hover:bg-st-gray-bg',
                    isActive && 'border-line bg-white text-neutral-900 shadow-sm',
                  )
                }
              >
                <Icon className="size-[15px]" />
                {label}
              </NavLink>
            ))}
          </div>
        ))}
      </nav>

      <div className="mt-auto border-t border-line pt-3">
        <div className="flex items-center gap-2.5 px-2 py-1.5">
          <div className="grid size-6.5 place-items-center rounded-full bg-violet-600 text-[11px] font-semibold text-white">SK</div>
          <div className="leading-tight">
            <div className="text-[13px] font-semibold">Sara Khan</div>
            <div className="text-[11.5px] text-ink-3">Auth specialist</div>
          </div>
          <ChevronsUpDown className="ml-auto size-4 text-ink-4" />
        </div>
      </div>
    </aside>
  )
}
