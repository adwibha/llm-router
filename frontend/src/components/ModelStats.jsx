/** Cost and request count per model from cost-by-model. */
import { useEffect, useState } from 'react'
import { createApi } from '../api'

export default function ModelStats({ apiBase }) {
  const [rows, setRows] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const api = createApi(apiBase)

  useEffect(() => {
    api
      .getCostByModel()
      .then((r) => setRows(r.data || []))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [apiBase])

  if (loading) return <div className="text-slate-400">Loading...</div>
  if (error) return <div className="text-red-400">Error: {error}</div>

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Model stats</h1>
      <p className="text-slate-400">Per-model requests, tokens, total cost. Avg latency would require a separate endpoint; showing request count and total cost.</p>
      <div className="overflow-hidden rounded-xl border border-slate-700/50 bg-slate-800/80 shadow-lg">
        <table className="min-w-full divide-y divide-slate-700">
          <thead className="bg-slate-800">
            <tr>
              <th className="px-4 py-2 text-left text-xs font-medium text-slate-400">Model</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Requests</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Total tokens</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Total cost ($)</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Cost per 1k tokens</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700">
            {rows.map((r) => (
              <tr key={r.model} className="hover:bg-slate-700/50 transition-colors">
                <td className="px-4 py-2 font-medium text-slate-200">{r.model}</td>
                <td className="px-4 py-2 text-right text-slate-300">{r.request_count}</td>
                <td className="px-4 py-2 text-right text-slate-300">{r.total_tokens?.toLocaleString() ?? 0}</td>
                <td className="px-4 py-2 text-right text-cyan-400">{r.total_cost_usd?.toFixed(4) ?? '0'}</td>
                <td className="px-4 py-2 text-right text-slate-300">
                  {r.total_tokens
                    ? `$${((r.total_cost_usd / r.total_tokens) * 1000).toFixed(4)}`
                    : '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
