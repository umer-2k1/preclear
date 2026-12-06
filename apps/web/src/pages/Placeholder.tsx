import { Construction } from 'lucide-react'

import { Page, PageHeader } from '@/components/PageHeader'

/** Temporary page for routes whose spec is not built yet. */
export function Placeholder({ title, spec, note }: { title: string; spec: string; note: string }) {
  return (
    <Page>
      <PageHeader title={title} subtitle={note} />
      <div className="grid place-items-center rounded-[10px] border border-dashed border-line bg-white py-20 text-ink-3">
        <Construction className="mb-2 size-6" />
        Built in {spec}. See <code className="mx-1">design/ui-mockup.html</code> for the target design.
      </div>
    </Page>
  )
}
