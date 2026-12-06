import { Brain, ChevronRight } from 'lucide-react'

/** Agent reasoning, collapsed when long. */
export function ReasoningBlock({ text }: { text: string }) {
  const long = text.length > 220
  const body = <p className="text-[12.5px] leading-relaxed whitespace-pre-wrap text-neutral-600">{text}</p>
  if (!long) {
    return (
      <div className="flex gap-2 rounded-md bg-[#f7f6f3] px-2.5 py-2">
        <Brain className="mt-0.5 size-3.5 shrink-0 text-violet-500" />
        {body}
      </div>
    )
  }
  return (
    <details className="group rounded-md bg-[#f7f6f3] px-2.5 py-2">
      <summary className="flex cursor-pointer list-none items-center gap-2 text-[12.5px] text-neutral-600">
        <Brain className="size-3.5 shrink-0 text-violet-500" />
        <ChevronRight className="size-3 transition group-open:rotate-90" />
        <span className="truncate">{text.slice(0, 120)}…</span>
      </summary>
      <div className="mt-1.5 pl-5.5">{body}</div>
    </details>
  )
}
