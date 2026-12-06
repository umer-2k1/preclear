export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`/api${path}`, init)
  if (!r.ok) throw new Error(`${r.status} ${r.statusText} on ${path}`)
  return r.json() as Promise<T>
}

export type IntegrationCheck = {
  name: 'epic' | 'stedi' | 'llm' | 'database'
  status: 'ok' | 'error'
  detail: string
  latency_ms: number
}

export type IntegrationsHealth = { status: 'ok' | 'degraded'; integrations: IntegrationCheck[] }
