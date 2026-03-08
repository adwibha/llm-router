/** Paginated request list. Columns: timestamp, model, tier, tokens, cost, latency, status. Links to detail. */
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { createApi } from '../api'

export default function RequestsTable({ apiBase }) {
  const [rows, setRows] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [page, setPage] = useState(0)
  const limit = 20
  const api = createApi(apiBase)

  useEffect(() => {
    api
      .getRequests(limit, page * limit)
      .then((r) => setRows(r.data || []))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [apiBase, page])

  if (loading) return <div className="text-slate-400">Loading...</div>
  if (error) return <div className="text-red-400">Error: {error}</div>

  const formatDate = (d) => (d ? new Date(d).toLocaleString() : '-')
  const formatCost = (c) => (c != null ? `$${Number(c).toFixed(4)}` : '-')
  const formatMs = (ms) => (ms != null ? `${Number(ms).toFixed(0)} ms` : '-')

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Requests</h1>
      <div className="overflow-hidden rounded-xl border border-slate-700/50 bg-slate-800/80 shadow-lg">
        <table className="min-w-full divide-y divide-slate-700">
          <thead className="bg-slate-800">
            <tr>
              <th className="px-4 py-2 text-left text-xs font-medium text-slate-400">Timestamp</th>
              <th className="px-4 py-2 text-left text-xs font-medium text-slate-400">Model</th>
              <th className="px-4 py-2 text-left text-xs font-medium text-slate-400">Tier</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Tokens</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Cost</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Latency</th>
              <th className="px-4 py-2 text-left text-xs font-medium text-slate-400">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700">
            {rows.map((r) => (
              <tr key={r.request_id} className="hover:bg-slate-700/50 transition-colors">
                <td className="whitespace-nowrap px-4 py-2 text-sm text-slate-300">
                  {formatDate(r.timestamp)}
                </td>
                <td className="px-4 py-2 text-sm text-slate-300">{r.model_used}</td>
                <td className="px-4 py-2 text-sm text-slate-300">{r.routing_tier}</td>
                <td className="px-4 py-2 text-right text-sm text-slate-300">{r.total_tokens}</td>
                <td className="px-4 py-2 text-right text-sm text-cyan-400">{formatCost(r.total_cost_usd)}</td>
                <td className="px-4 py-2 text-right text-sm text-slate-300">{formatMs(r.latency_ms)}</td>
                <td className="px-4 py-2">
                  <span
                    className={
                      r.status === 'success'
                        ? 'rounded bg-emerald-500/20 px-2 py-0.5 text-xs text-emerald-400'
                        : 'rounded bg-red-500/20 px-2 py-0.5 text-xs text-red-400'
                    }
                  >
                    {r.status}
                  </span>
                </td>
                <td className="px-4 py-2 text-sm">
                  <Link
                    to={`/requests/${r.request_id}`}
                    className="text-cyan-400 hover:text-cyan-300 hover:underline transition-colors"
                  >
                    Detail
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex justify-between items-center">
        <button
          type="button"
          onClick={() => setPage((p) => Math.max(0, p - 1))}
          disabled={page === 0}
          className="rounded-lg bg-slate-700 border border-slate-600 px-3 py-1.5 text-sm text-slate-200 hover:bg-slate-600 disabled:opacity-50 transition-colors"
        >
          Previous
        </button>
        <span className="text-sm text-slate-400">Page {page + 1}</span>
        <button
          type="button"
          onClick={() => setPage((p) => p + 1)}
          disabled={rows.length < limit}
          className="rounded-lg bg-slate-700 border border-slate-600 px-3 py-1.5 text-sm text-slate-200 hover:bg-slate-600 disabled:opacity-50 transition-colors"
        >
          Next
        </button>
      </div>
    </div>
  )
}
