/** Summary cards, cost by day bar chart, cost by model pie. Fetches summary, cost-by-day, cost-by-model. */
import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { PieChart, Pie, Cell, Legend, ResponsiveContainer as RC2 } from 'recharts'
import { createApi } from '../api'

const COLORS = ['#22d3ee', '#34d399', '#a78bfa']

export default function Dashboard({ apiBase }) {
  const [summary, setSummary] = useState(null)
  const [costByDay, setCostByDay] = useState([])
  const [costByModel, setCostByModel] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const api = createApi(apiBase)

  useEffect(() => {
    const base = apiBase
    const a = createApi(base)
    Promise.all([a.getSummary(), a.getCostByDay(30), a.getCostByModel()])
      .then(([s, d, m]) => {
        setSummary(s.data)
        setCostByDay(d.data || [])
        setCostByModel((m.data || []).map((x) => ({ name: x.model, value: x.total_cost_usd })))
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [apiBase])

  if (loading) return <div className="text-slate-400">Loading...</div>
  if (error) return <div className="text-red-400">Error: {error}</div>
  if (!summary) return null

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Dashboard</h1>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <p className="text-sm text-slate-400">Total cost (all time)</p>
          <p className="text-2xl font-semibold text-cyan-400">${summary.total_cost_usd?.toFixed(4) ?? '0'}</p>
        </div>
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <p className="text-sm text-slate-400">Total tokens</p>
          <p className="text-2xl font-semibold text-slate-100">{summary.total_tokens?.toLocaleString() ?? 0}</p>
        </div>
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <p className="text-sm text-slate-400">Requests today</p>
          <p className="text-2xl font-semibold text-slate-100">{summary.requests_today ?? 0}</p>
        </div>
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <p className="text-sm text-slate-400">Cost today</p>
          <p className="text-2xl font-semibold text-cyan-400">${summary.cost_today_usd?.toFixed(4) ?? '0'}</p>
        </div>
      </div>
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <h2 className="mb-4 text-lg font-semibold text-slate-200">Cost by day (last 30 days)</h2>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={costByDay.map((d) => ({ ...d, day: d.day?.slice(0, 10) }))}>
              <XAxis dataKey="day" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }} labelStyle={{ color: '#e2e8f0' }} />
              <Bar dataKey="total_cost_usd" fill="#22d3ee" name="Cost ($)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <h2 className="mb-4 text-lg font-semibold text-slate-200">Cost by model</h2>
          <RC2 width="100%" height={280}>
            <PieChart>
              <Pie
                data={costByModel}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={80}
                label={(e) => `${e.name}: $${e.value?.toFixed(4)}`}
              >
                {costByModel.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }} />
              <Legend wrapperStyle={{ color: '#94a3b8' }} />
            </PieChart>
          </RC2>
        </div>
      </div>
      <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
        <h2 className="mb-4 text-lg font-semibold text-slate-200">Running totals</h2>
        <div className="grid grid-cols-3 gap-4">
          <div>
            <p className="text-sm text-slate-400">This week</p>
            <p className="text-xl font-semibold text-slate-100">${summary.cost_this_week_usd?.toFixed(4) ?? '0'}</p>
          </div>
          <div>
            <p className="text-sm text-slate-400">This month</p>
            <p className="text-xl font-semibold text-slate-100">${summary.cost_this_month_usd?.toFixed(4) ?? '0'}</p>
          </div>
          <div>
            <p className="text-sm text-slate-400">All time</p>
            <p className="text-xl font-semibold text-cyan-400">${summary.total_cost_usd?.toFixed(4) ?? '0'}</p>
          </div>
        </div>
      </div>
    </div>
  )
}
