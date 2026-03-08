/** Single request by id. Shows prompt, response, tokens, costs, reasoning if present. */
import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { createApi } from '../api'

export default function RequestDetail({ apiBase }) {
  const { requestId } = useParams()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const api = createApi(apiBase)

  useEffect(() => {
    if (!requestId) return
    api
      .getRequest(requestId)
      .then((r) => setData(r.data))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [requestId, apiBase])

  if (loading) return <div className="text-slate-400">Loading...</div>
  if (error) return <div className="text-red-400">Error: {error}</div>
  if (!data) return null

  const formatDate = (d) => (d ? new Date(d).toLocaleString() : '-')
  const formatCost = (c) => (c != null ? `$${Number(c).toFixed(6)}` : '-')

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link to="/requests" className="text-cyan-400 hover:text-cyan-300 hover:underline transition-colors">← Back to Requests</Link>
        <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Request detail</h1>
      </div>
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <h2 className="mb-2 font-semibold text-slate-200">Tracking</h2>
          <dl className="space-y-1 text-sm">
            <div className="flex justify-between"><dt className="text-slate-400">Request ID</dt><dd className="font-mono text-slate-300">{data.request_id}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Timestamp</dt><dd className="text-slate-300">{formatDate(data.timestamp)}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Model requested</dt><dd className="text-slate-300">{data.model_requested}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Model used</dt><dd className="text-slate-300">{data.model_used}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Routing tier</dt><dd className="text-slate-300">{data.routing_tier}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Routing reason</dt><dd className="text-slate-300">{data.routing_reason ?? '-'}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Status</dt><dd className="text-slate-300">{data.status}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Provider</dt><dd className="text-slate-300">{data.provider}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Project tag</dt><dd className="text-slate-300">{data.project_tag ?? '-'}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Cached</dt><dd className="text-slate-300">{data.cached ? 'Yes' : 'No'}</dd></div>
          </dl>
        </div>
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <h2 className="mb-2 font-semibold text-slate-200">Tokens & cost</h2>
          <dl className="space-y-1 text-sm">
            <div className="flex justify-between"><dt className="text-slate-400">Prompt tokens</dt><dd className="text-slate-300">{data.prompt_tokens}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Completion tokens</dt><dd className="text-slate-300">{data.completion_tokens}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Total tokens</dt><dd className="text-slate-300">{data.total_tokens}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Citation tokens</dt><dd className="text-slate-300">{data.citation_tokens}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Search queries</dt><dd className="text-slate-300">{data.search_queries_count}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Reasoning tokens</dt><dd className="text-slate-300">{data.reasoning_tokens ?? 0}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Prompt cost</dt><dd className="text-cyan-400">{formatCost(data.prompt_cost_usd)}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Completion cost</dt><dd className="text-cyan-400">{formatCost(data.completion_cost_usd)}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Citation cost</dt><dd className="text-cyan-400">{formatCost(data.citation_cost_usd)}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Search cost</dt><dd className="text-cyan-400">{formatCost(data.search_cost_usd)}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Reasoning cost</dt><dd className="text-cyan-400">{formatCost(data.reasoning_cost_usd)}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Total cost</dt><dd className="text-cyan-400">{formatCost(data.total_cost_usd)}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-400">Latency</dt><dd className="text-slate-300">{data.latency_ms != null ? `${Number(data.latency_ms).toFixed(0)} ms` : '-'}</dd></div>
          </dl>
        </div>
      </div>
      <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
        <h2 className="mb-2 font-semibold text-slate-200">Prompt</h2>
        <pre className="whitespace-pre-wrap rounded-lg bg-slate-900/80 border border-slate-700 p-3 text-sm text-slate-300">{data.prompt}</pre>
      </div>
      <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
        <h2 className="mb-2 font-semibold text-slate-200">Response</h2>
        <pre className="whitespace-pre-wrap rounded-lg bg-slate-900/80 border border-slate-700 p-3 text-sm text-slate-300">{data.response ?? '(none)'}</pre>
      </div>
      {data.error_message && (
        <div className="rounded-xl bg-red-500/10 border border-red-500/30 p-4 text-red-400">
          <strong>Error:</strong> {data.error_message}
        </div>
      )}
    </div>
  )
}
