import type { NodeCost } from '@/lib/api'

export const usd = (n: number) => (n < 0.01 ? `$${n.toFixed(4)}` : `$${n.toFixed(3)}`)
export const tok = (n: number) => (n >= 1000 ? `${(n / 1000).toFixed(1)}k` : String(n))

/** Tokens, estimated cost and time for each graph node (D-024 prices are estimates). */
export function CostTable({ rows }: { rows: NodeCost[] }) {
  return (
    <table className="w-full text-xs">
      <thead className="text-left text-ink-4">
        <tr>
          <th className="py-1.5 font-medium">Agent</th>
          <th className="font-medium">Runs</th>
          <th className="font-medium">Tokens in / out</th>
          <th className="font-medium">Time</th>
          <th className="text-right font-medium">Est. cost</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.node} className="border-t border-[#efeeea]">
            <td className="py-1.5 font-medium capitalize">{r.node.replace('_', ' ')}</td>
            <td>{r.runs}</td>
            <td className="font-mono">{tok(r.tokens_in)} / {tok(r.tokens_out)}</td>
            <td className="font-mono">{(r.latency_ms / 1000).toFixed(1)}s</td>
            <td className="text-right font-mono">{usd(r.cost)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
