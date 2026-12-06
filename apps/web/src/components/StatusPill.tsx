import { cn } from '@/lib/utils'

export type Tone = 'blue' | 'amber' | 'red' | 'green' | 'violet' | 'gray' | 'teal'

const TONES: Record<Tone, string> = {
  blue: 'text-st-blue bg-st-blue-bg',
  amber: 'text-st-amber bg-st-amber-bg',
  red: 'text-st-red bg-st-red-bg',
  green: 'text-st-green bg-st-green-bg',
  violet: 'text-st-violet bg-st-violet-bg',
  gray: 'text-st-gray bg-st-gray-bg',
  teal: 'text-brand bg-brand-bg',
}

export function StatusPill({ tone, children, dot = true }: { tone: Tone; children: React.ReactNode; dot?: boolean }) {
  return (
    <span className={cn('inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-[11.5px] font-semibold whitespace-nowrap', TONES[tone])}>
      {dot && <span className="size-1.5 rounded-full bg-current opacity-85" />}
      {children}
    </span>
  )
}
