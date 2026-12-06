import {
  AssistantRuntimeProvider,
  MessagePrimitive,
  ThreadPrimitive,
  useExternalStoreRuntime,
  type ThreadMessageLike,
} from '@assistant-ui/react'
import { Bot, FilePlus2, FileSearch, FileText, ListChecks, MailQuestion, Send, ShieldCheck, UserCheck } from 'lucide-react'

import type { ThreadMsg } from '@/lib/thread'

import { ReasoningBlock } from './ReasoningBlock'
import { ToolCallCard } from './ToolCallCard'

const AGENT_ICON: Record<string, typeof Bot> = {
  'Intake agent': FilePlus2,
  'Coverage agent': ShieldCheck,
  'Evidence agent': FileSearch,
  'Policy agent': ListChecks,
  'Prepare agent': FileText,
  'Submit agent': Send,
  'Follow-up agent': MailQuestion,
}

const convert = (m: ThreadMsg): ThreadMessageLike => ({
  id: m.id,
  role: m.role ?? 'assistant',
  createdAt: new Date(m.created_at),
  content: m.parts as ThreadMessageLike['content'],
  ...(m.role === 'user' ? {} : { status: { type: 'complete', reason: 'stop' } as const }),
  metadata: { custom: { agent: m.agent, ...m.meta } },
})

function AgentMessage() {
  return (
    <MessagePrimitive.Root className="relative pb-4 pl-9">
      <MessagePrimitive.Parts>
        {({ part }) => {
          if (part.type === 'text') return <p className="mt-1.5 text-[13px] font-medium">{part.text}</p>
          if (part.type === 'reasoning') return <div className="mt-1.5"><ReasoningBlock text={part.text} /></div>
          if (part.type === 'tool-call')
            return <div className="mt-1.5"><ToolCallCard toolName={part.toolName} args={part.args} result={part.result} /></div>
          return null
        }}
      </MessagePrimitive.Parts>
    </MessagePrimitive.Root>
  )
}

function Header({ agent, created, meta, human }: { agent: string; created: Date; meta: Record<string, unknown>; human: boolean }) {
  const Icon = human ? UserCheck : AGENT_ICON[agent] ?? Bot
  return (
    <div className="flex items-center gap-2">
      <span className={`grid size-6.5 place-items-center rounded-md ${human ? 'bg-amber-100 text-amber-800' : 'bg-brand-bg text-brand'}`}><Icon className="size-3.5" /></span>
      <b className="text-[13px] font-semibold">{agent}</b>
      {human && <span className="rounded bg-amber-100 px-1.5 text-[10.5px] font-medium text-amber-800">Human decision</span>}
      <span className="text-[11px] text-ink-4">{created.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
      {typeof meta.model === 'string' && (
        <span className="ml-auto rounded bg-violet-50 px-1.5 font-mono text-[10.5px] text-violet-700">
          {meta.model} · {String(meta.tokens_in)}→{String(meta.tokens_out)} tok
        </span>
      )}
    </div>
  )
}

/** Read-only assistant-ui thread of everything the agents did on a case. */
export function AgentThread({ messages, isRunning }: { messages: ThreadMsg[]; isRunning: boolean }) {
  const runtime = useExternalStoreRuntime({ messages, convertMessage: convert, isRunning, isDisabled: true, onNew: async () => {} })
  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <ThreadPrimitive.Root className="px-3.5 pt-3.5">
        <ThreadPrimitive.Viewport className="relative">
          <div className="absolute top-2 bottom-4 left-[12px] w-px bg-line" />
          <ThreadPrimitive.Messages>
            {({ message }) => {
              const meta = (message.metadata?.custom ?? {}) as Record<string, unknown>
              return (
                <div className="relative">
                  <Header agent={String(meta.agent ?? 'Agent')} created={message.createdAt} meta={meta} human={message.role === 'user'} />
                  <AgentMessage />
                </div>
              )
            }}
          </ThreadPrimitive.Messages>
        </ThreadPrimitive.Viewport>
      </ThreadPrimitive.Root>
    </AssistantRuntimeProvider>
  )
}
