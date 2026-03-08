/** Tabs: Dashboard, Requests, Models, Projects, Cost Savings. API base from env or same origin. */
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import Dashboard from './components/Dashboard'
import RequestsTable from './components/RequestsTable'
import RequestDetail from './components/RequestDetail'
import ModelStats from './components/ModelStats'
import ProjectStats from './components/ProjectStats'
import CostSavings from './components/CostSavings'

const API_BASE = import.meta.env.VITE_API_URL || ''

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-[#0b0e14]">
        <nav className="bg-slate-900/90 border-b border-slate-700/50 backdrop-blur-sm sticky top-0 z-10">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="flex h-14 items-center space-x-8">
              <span className="text-lg font-semibold text-slate-100 tracking-tight">LLM Router</span>
              <NavLink
                to="/"
                className={({ isActive }) =>
                  isActive ? 'border-b-2 border-cyan-400 text-cyan-400 px-1 font-medium' : 'px-1 text-slate-400 hover:text-slate-200 rounded transition-colors'
                }
              >
                Dashboard
              </NavLink>
              <NavLink
                to="/requests"
                className={({ isActive }) =>
                  isActive ? 'border-b-2 border-cyan-400 text-cyan-400 px-1 font-medium' : 'px-1 text-slate-400 hover:text-slate-200 rounded transition-colors'
                }
              >
                Requests
              </NavLink>
              <NavLink
                to="/models"
                className={({ isActive }) =>
                  isActive ? 'border-b-2 border-cyan-400 text-cyan-400 px-1 font-medium' : 'px-1 text-slate-400 hover:text-slate-200 rounded transition-colors'
                }
              >
                Models
              </NavLink>
              <NavLink
                to="/projects"
                className={({ isActive }) =>
                  isActive ? 'border-b-2 border-cyan-400 text-cyan-400 px-1 font-medium' : 'px-1 text-slate-400 hover:text-slate-200 rounded transition-colors'
                }
              >
                Projects
              </NavLink>
              <NavLink
                to="/savings"
                className={({ isActive }) =>
                  isActive ? 'border-b-2 border-cyan-400 text-cyan-400 px-1 font-medium' : 'px-1 text-slate-400 hover:text-slate-200 rounded transition-colors'
                }
              >
                Cost Savings
              </NavLink>
            </div>
          </div>
        </nav>
        <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
          <Routes>
            <Route path="/" element={<Dashboard apiBase={API_BASE} />} />
            <Route path="/requests" element={<RequestsTable apiBase={API_BASE} />} />
            <Route path="/requests/:requestId" element={<RequestDetail apiBase={API_BASE} />} />
            <Route path="/models" element={<ModelStats apiBase={API_BASE} />} />
            <Route path="/projects" element={<ProjectStats apiBase={API_BASE} />} />
            <Route path="/savings" element={<CostSavings apiBase={API_BASE} />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

export default App
