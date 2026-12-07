import { PanelSkeleton, Skeleton } from '@/components/Skeleton'

/** The case page in outline while the case loads: header, nine steps, then the two columns. */
export function CaseSkeleton() {
  return (
    <div role="status" aria-label="Loading case">
      <Skeleton className="mb-4 h-3 w-14" />
      <Skeleton className="h-3 w-[224px]" />
      <Skeleton className="mt-2 h-6 w-[192px]" />
      <Skeleton className="mt-2.5 mb-5 h-3.5 w-[320px]" />
      <div className="mb-4 rounded-[10px] border border-line bg-white p-4 shadow-sm">
        <div className="flex items-center gap-2">
          {Array.from({ length: 9 }, (_, i) => (
            <div key={i} className="flex flex-1 flex-col items-center gap-2">
              <Skeleton className="size-6 rounded-full" />
              <Skeleton className="h-2.5 w-10" />
            </div>
          ))}
        </div>
      </div>
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_340px]">
        <PanelSkeleton lines={9} />
        <div className="flex flex-col gap-4"><PanelSkeleton lines={4} /><PanelSkeleton lines={3} /></div>
      </div>
    </div>
  )
}
