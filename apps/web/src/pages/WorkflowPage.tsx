import { Page, PageHeader } from '@/components/PageHeader'
import { useApi } from '@/lib/useApi'

type Graph = { nodes: string[]; edges: { source: string; target: string; conditional: boolean }[] }

const LABEL: Record<string, string> = {
  __start__: 'Start', load: 'Load case', coverage: 'Coverage agent', evidence: 'Evidence agent', __end__: 'End',
}
const NOTE: Record<string, string> = {
  __end__: 'Human gate or next step', load: 'Read stage and status', coverage: 'Stedi 270/271 + payer rules', evidence: 'FHIR facts + LLM note facts',
}
const W = 170, H = 58, GAP = 70, Y = 90

/** The compiled LangGraph graph, drawn from GET /api/workflow/graph. */
export function WorkflowPage() {
  const { data, error } = useApi<Graph>('/workflow/graph')
  const nodes = data?.nodes ?? []
  const x = (n: string) => 20 + nodes.indexOf(n) * (W + GAP)
  const width = 40 + nodes.length * (W + GAP) - GAP

  return (
    <Page>
      <PageHeader title="Workflow graph" subtitle="The LangGraph state machine every case runs through. Solid: always. Dashed: chosen by the router from the case stage and status." />
      {error && <p className="text-st-red">{error}</p>}
      <div className="overflow-x-auto rounded-[10px] border border-line bg-white p-4 shadow-sm">
        <svg width={width} height={260} className="block">
          <defs>
            <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
              <path d="M0,0 L10,5 L0,10 z" fill="#9a9890" />
            </marker>
          </defs>
          {data?.edges.map((e) => {
            const a = x(e.source), b = x(e.target)
            const hops = Math.round((b - a) / (W + GAP))
            const depth = 30 + hops * 22 // longer jumps curve lower, so arcs do not overlap
            const d = hops === 1
              ? `M${a + W},${Y + H / 2} L${b},${Y + H / 2}`
              : `M${a + W / 2 + 12},${Y + H} C${a + W / 2 + 12},${Y + H + depth} ${b + W / 2 - 12},${Y + H + depth} ${b + W / 2 - 12},${Y + H + 4}`
            return <path key={`${e.source}-${e.target}`} d={d} fill="none" stroke="#9a9890" strokeWidth={1.4}
              strokeDasharray={e.conditional ? '5 4' : undefined} markerEnd="url(#arrow)" />
          })}
          {nodes.map((n) => {
            const agent = ['coverage', 'evidence'].includes(n)
            return (
              <g key={n} transform={`translate(${x(n)},${Y})`}>
                <rect width={W} height={H} rx={10} fill={agent ? '#eef6f4' : '#fbfbfa'} stroke={agent ? '#0f766e' : '#e6e4de'} />
                <text x={W / 2} y={NOTE[n] ? 25 : 34} textAnchor="middle" className="fill-neutral-900 text-[13px] font-semibold">{LABEL[n] ?? n}</text>
                {NOTE[n] && <text x={W / 2} y={43} textAnchor="middle" className="fill-neutral-500 text-[11px]">{NOTE[n]}</text>}
              </g>
            )
          })}
        </svg>
      </div>
      <p className="mt-3 text-xs text-ink-3">Policy match (SPEC-007) and human approval interrupts (SPEC-008) join this graph next.</p>
    </Page>
  )
}
