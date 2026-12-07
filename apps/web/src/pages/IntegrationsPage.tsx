import { useEffect, useState } from 'react'
import { RefreshCw } from 'lucide-react'

import { Page, PageHeader } from '@/components/PageHeader'
import { StatusPill } from '@/components/StatusPill'
import { Button } from '@/components/ui/button'
import { api, type IntegrationCheck, type IntegrationsHealth } from '@/lib/api'
import { Skeleton } from '@/components/Skeleton'

const META: Record<IntegrationCheck['name'], { title: string; sub: string; logo: string; color: string; env: string }> = {
  epic: { title: 'Epic on FHIR', sub: 'EHR · FHIR R4 · backend app', logo: 'E', color: '#c8102e', env: 'Sandbox' },
  stedi: { title: 'Stedi', sub: 'Clearinghouse · X12 270/271', logo: 'S', color: '#111', env: 'Test mode' },
  llm: { title: 'LiteLLM router', sub: 'OpenCode Go · model roles', logo: 'L', color: '#6366f1', env: 'Subscription' },
  database: { title: 'Neon Postgres', sub: 'Cases · audit · LangGraph state', logo: 'N', color: '#00b37a', env: 'Cloud' },
}

export function IntegrationsPage() {
  const [data, setData] = useState<IntegrationsHealth | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      setData(await api<IntegrationsHealth>('/health/integrations'))
    } catch (e) {
      setError(String(e))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load()
  }, [])

  return (
    <Page>
      <PageHeader
        title="Integrations"
        subtitle="Live checks against each service. Every connection is labelled sandbox, test or mock."
        actions={
          <Button variant="outline" size="sm" onClick={load} disabled={loading}>
            <RefreshCw className={loading ? 'animate-spin' : ''} /> Re-check
          </Button>
        }
      />
      {error && <p className="mb-4 text-st-red">API not reachable: {error}. Start it with <code>pnpm dev:api</code>.</p>}
      <div className="grid grid-cols-1 gap-3.5 md:grid-cols-2 xl:grid-cols-4">
        {(data?.integrations ?? (Object.keys(META) as IntegrationCheck['name'][]).map((name) => ({ name, status: undefined, detail: 'checking…', latency_ms: 0 }))).map((c) => {
          const m = META[c.name]
          return (
            <div key={c.name} className="rounded-[10px] border border-line bg-white p-3.5 shadow-sm">
              <div className="flex items-center gap-2.5">
                <div className="grid size-8.5 place-items-center rounded-lg text-[13px] font-bold text-white" style={{ background: m.color }}>{m.logo}</div>
                <div className="leading-tight">
                  <div className="font-semibold">{m.title}</div>
                  <div className="text-[11.5px] text-ink-3">{m.sub}</div>
                </div>
                <div className="ml-auto">
                  {c.status === 'ok' ? <StatusPill tone="green">Connected</StatusPill> : c.status === 'error' ? <StatusPill tone="red">Error</StatusPill> : <StatusPill tone="gray">Checking</StatusPill>}
                </div>
              </div>
              <dl className="mt-3 grid grid-cols-[90px_minmax(0,1fr)] gap-x-2 gap-y-1 text-xs">
                <dt className="text-ink-3">Environment</dt><dd>{m.env}</dd>
                <dt className="text-ink-3">Result</dt><dd className="break-words">{c.status ? c.detail : <Skeleton className="mt-1 h-2.5 w-28" />}</dd>
                <dt className="text-ink-3">Latency</dt><dd>{c.status ? (c.latency_ms ? `${c.latency_ms} ms` : '-') : <Skeleton className="mt-1 h-2.5 w-12" />}</dd>
              </dl>
            </div>
          )
        })}
      </div>
    </Page>
  )
}
