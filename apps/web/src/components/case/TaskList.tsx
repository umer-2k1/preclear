import { ClipboardList } from 'lucide-react'

import type { CaseTask } from '@/lib/api'
import { plainTask } from '@/lib/plain'

/** Open tasks for people, such as documentation gaps for the clinic. */
export function TaskList({ tasks }: { tasks: CaseTask[] }) {
  return (
    <ul>
      {tasks.map((t) => (
        <li key={t.id} className="flex items-start gap-2 border-b border-[#efeeea] px-3.5 py-2.5 text-[12.5px] last:border-0">
          <ClipboardList className="mt-0.5 size-3.5 shrink-0 text-st-amber" />
          <span className="flex-1">{plainTask(t.title)}</span>
          <span className="shrink-0 text-[11px] text-ink-4">{t.status === 'open' ? 'To do' : 'Done'}</span>
        </li>
      ))}
    </ul>
  )
}
