/** Axios client for analytics endpoints. baseURL is backend (env or current origin). */
import axios from 'axios'

export function createApi(baseURL = '') {
  const client = axios.create({
    baseURL: baseURL || (typeof window !== 'undefined' && `${window.location.origin}`),
    headers: { 'Content-Type': 'application/json' },
  })
  return {
    getSummary: () => client.get('/analytics/summary'),
    getCostByModel: () => client.get('/analytics/cost-by-model'),
    getCostByDay: (days = 30) => client.get('/analytics/cost-by-day', { params: { days } }),
    getCostByProject: () => client.get('/analytics/cost-by-project'),
    getCostSavings: () => client.get('/analytics/cost-savings'),
    getRequests: (limit = 100, offset = 0) =>
      client.get('/analytics/requests', { params: { limit, offset } }),
    getRequest: (requestId) => client.get(`/analytics/requests/${requestId}`),
  }
}
