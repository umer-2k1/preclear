import { useState } from 'react'

import { CaseTable } from '@/components/CaseTable'
import { ImportOrdersButton } from '@/components/ImportOrdersButton'
import { Page, PageHeader } from '@/components/PageHeader'
import type { Case } from '@/lib/api'
import { STATUS, sourceOf } from '@/lib/caseStatus'
import { useApi } from '@/lib/useApi'
import { cn } from '@/lib/utils'
import { RowsSkeleton } from '@/components/Skeleton'

type Filter = 'all' | 'epic' | 'hapi' | Case['status']

export function CasesPage() {
  const { data, loading, reload } = useApi<Case[]>('/cases')
  const [filter, setFilter] = useState<Filter>('all')
  const all = data ?? []
  const shown = all.filter((c) =>
    filter === 'all' ? true : filter === 'epic' || filter === 'hapi' ? sourceOf(c.source_order_ref) === filter : c.status === filter,
  )
  const statuses = [...new Set(all.map((c) => c.status))]
  const chips: { key: Filter; label: string; n: number }[] = [
    { key: 'all', label: 'All', n: all.length },
    { key: 'epic', label: 'Epic sandbox', n: all.filter((c) => sourceOf(c.source_order_ref) === 'epic').length },
    { key: 'hapi', label: 'Demo EHR', n: all.filter((c) => sourceOf(c.source_order_ref) === 'hapi').length },
    ...statuses.map((s) => ({ key: s as Filter, label: STATUS[s].label, n: all.filter((c) => c.status === s).length })),
  ]

  return (
    <Page>
      <PageHeader title="Cases" subtitle="One case for each doctor order the intake agent found." actions={<ImportOrdersButton onDone={reload} />} />
      <div className="mb-3 flex flex-wrap gap-1.5">
        {chips.map((c) => (
          <button
            key={c.key}
            onClick={() => setFilter(c.key)}
            className={cn(
              'rounded-full border border-line bg-white px-2.5 py-1 text-xs font-medium text-neutral-600',
              filter === c.key && 'border-neutral-900 bg-neutral-900 text-white',
            )}
          >
            {c.label} <span className="opacity-60">{c.n}</span>
          </button>
        ))}
      </div>
      <div className="overflow-hidden rounded-[10px] border border-line bg-white shadow-sm">
        {loading && !data ? <RowsSkeleton rows={6} /> : <CaseTable cases={shown} />}
      </div>
    </Page>
  )
}
