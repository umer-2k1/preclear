import { cn } from '@/lib/utils'

/** A grey bar that pulses while data loads. */
export function Skeleton({ className }: { className?: string }) {
  return <div aria-hidden className={cn('animate-pulse rounded bg-[#efeeea]', className)} />
}

/** List rows in the shape of the real rows: a round avatar and two lines of text. */
export function RowsSkeleton({ rows = 4, avatar = true }: { rows?: number; avatar?: boolean }) {
  return (
    <div role="status" aria-label="Loading">
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="flex items-center gap-2.5 border-b border-[#efeeea] px-3.5 py-3 last:border-0">
          {avatar && <Skeleton className="size-6.5 shrink-0 rounded-full" />}
          <div className="flex min-w-0 flex-1 flex-col gap-1.5">
            <Skeleton className="h-3 w-2/5" />
            <Skeleton className="h-2.5 w-3/5" />
          </div>
        </div>
      ))}
    </div>
  )
}

/** Number cards in the shape of the KPI row. */
export function KpiSkeleton({ count = 4 }: { count?: number }) {
  return (
    <div role="status" aria-label="Loading" className="mb-4 grid grid-cols-2 gap-3 md:grid-cols-4">
      {Array.from({ length: count }, (_, i) => (
        <div key={i} className="rounded-[10px] border border-line bg-white px-3.5 py-3 shadow-sm">
          <Skeleton className="h-3 w-1/2" />
          <Skeleton className="mt-3 h-6 w-10" />
          <Skeleton className="mt-2 h-2.5 w-3/4" />
        </div>
      ))}
    </div>
  )
}

/** A white card with a title bar and body lines, for a panel that loads. */
export function PanelSkeleton({ lines = 4, className }: { lines?: number; className?: string }) {
  return (
    <div role="status" aria-label="Loading" className={cn('overflow-hidden rounded-[10px] border border-line bg-white shadow-sm', className)}>
      <div className="border-b border-[#efeeea] px-3.5 py-3"><Skeleton className="h-3.5 w-[160px]" /></div>
      <div className="flex flex-col gap-2.5 p-4">
        {Array.from({ length: lines }, (_, i) => <Skeleton key={i} className={cn('h-3', i % 3 === 2 ? 'w-1/2' : 'w-full')} />)}
      </div>
    </div>
  )
}
