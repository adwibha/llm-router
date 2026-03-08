/** Cost by project_tag from cost-by-project. */
import { useEffect, useState } from 'react'
import { createApi } from '../api'

export default function ProjectStats({ apiBase }) {
  const [rows, setRows] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const api = createApi(apiBase)

  useEffect(() => {
    api
      .getCostByProject()
      .then((r) => setRows(r.data || []))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [apiBase])

  if (loading) return <div className="text-slate-400">Loading...</div>
  if (error) return <div className="text-red-400">Error: {error}</div>

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Cost by project</h1>
      <p className="text-slate-400">Breakdown by project_tag (optional per-request tag).</p>
      <div className="overflow-hidden rounded-xl border border-slate-700/50 bg-slate-800/80 shadow-lg">
        <table className="min-w-full divide-y divide-slate-700">
          <thead className="bg-slate-800">
            <tr>
              <th className="px-4 py-2 text-left text-xs font-medium text-slate-400">Project tag</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Requests</th>
              <th className="px-4 py-2 text-right text-xs font-medium text-slate-400">Total cost ($)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700">
            {rows.map((r, i) => (
              <tr key={r.project_tag ?? `null-${i}`} className="hover:bg-slate-700/50 transition-colors">
                <td className="px-4 py-2 font-medium text-slate-200">{r.project_tag ?? '(untagged)'}</td>
                <td className="px-4 py-2 text-right text-slate-300">{r.request_count}</td>
                <td className="px-4 py-2 text-right text-cyan-400">{r.total_cost_usd?.toFixed(4) ?? '0'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
