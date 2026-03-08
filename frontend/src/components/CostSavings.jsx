/** Actual cost vs if all requests used sonar-pro. Shows savings amount and percent. */
import { useEffect, useState } from 'react'
import { createApi } from '../api'

export default function CostSavings({ apiBase }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const api = createApi(apiBase)

  useEffect(() => {
    api
      .getCostSavings()
      .then((r) => setData(r.data))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [apiBase])

  if (loading) return <div className="text-slate-400">Loading...</div>
  if (error) return <div className="text-red-400">Error: {error}</div>
  if (!data) return null

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Cost savings</h1>
      <p className="text-slate-400">
        Estimated savings from routing to the most cost-effective model vs. sending every request to sonar-pro.
      </p>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <p className="text-sm text-slate-400">Actual total cost</p>
          <p className="text-2xl font-semibold text-slate-100">${data.actual_total_usd?.toFixed(4) ?? '0'}</p>
        </div>
        <div className="rounded-xl bg-slate-800/80 border border-slate-700/50 p-4 shadow-lg">
          <p className="text-sm text-slate-400">If all sonar-pro</p>
          <p className="text-2xl font-semibold text-slate-100">${data.if_all_sonar_pro_usd?.toFixed(4) ?? '0'}</p>
        </div>
        <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/30 p-4 shadow-lg">
          <p className="text-sm text-emerald-400">Savings ($)</p>
          <p className="text-2xl font-semibold text-emerald-400">${data.savings_usd?.toFixed(4) ?? '0'}</p>
        </div>
        <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/30 p-4 shadow-lg">
          <p className="text-sm text-emerald-400">Savings (%)</p>
          <p className="text-2xl font-semibold text-emerald-400">{data.savings_percent?.toFixed(1) ?? 0}%</p>
        </div>
      </div>
    </div>
  )
}
