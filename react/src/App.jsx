import { useState, useEffect } from 'react'
import { AlertTriangle, CheckCircle, Activity, Clock, Loader2, Copy, Shield, Wifi } from 'lucide-react'
import { getStats, getIncidents, updateIncidentStatus } from './api'
import './App.css'

function App() {
  const [stats, setStats] = useState(null)
  const [incidents, setIncidents] = useState([])
  const [loading, setLoading] = useState(true)
  const [statusIndicator, setStatusIndicator] = useState('green')
  const [connectionError, setConnectionError] = useState(false)
  const [watcherActive, setWatcherActive] = useState(true)
  const [currentPage, setCurrentPage] = useState(1)

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 5000) // Refresh every 5 seconds
    return () => clearInterval(interval)
  }, [currentPage])

  const fetchData = async () => {
    try {
      const [statsData, incidentsData] = await Promise.all([
        getStats(),
        getIncidents(currentPage, 20)
      ])
      setStats(statsData)
      setIncidents(incidentsData)
      setConnectionError(false)
      
      // Update status indicator based on recent errors
      setStatusIndicator(statsData.recent_errors > 0 ? 'red' : 'green')
    } catch (error) {
      console.error('Error fetching data:', error)
      setConnectionError(true)
    } finally {
      setLoading(false)
    }
  }

  const markAsResolved = async (id) => {
    try {
      await updateIncidentStatus(id, 'Resolved')
      fetchData()
    } catch (error) {
      console.error('Error updating incident:', error)
    }
  }

  const getLogLevelColor = (level) => {
    switch (level) {
      case 'ERROR': return 'bg-red-500/20 text-red-400 border-red-500/30'
      case 'WARN': return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30'
      default: return 'bg-blue-500/20 text-blue-400 border-blue-500/30'
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'Open': return 'bg-red-500/20 text-red-400'
      case 'Resolved': return 'bg-green-500/20 text-green-400'
      default: return 'bg-gray-500/20 text-gray-400'
    }
  }

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text)
  }

  const calculateSystemHealth = () => {
    if (!stats || stats.total_errors === 0) return 100
    const health = ((stats.resolved_incidents / stats.total_errors) * 100).toFixed(1)
    return health
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-900">
        <div className="flex flex-col items-center gap-4">
          <Loader2 className="w-12 h-12 text-blue-400 animate-spin" />
          <div className="text-xl text-slate-300">Loading Sentinel Dashboard...</div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-900">
      {/* Connection Error Banner */}
      {connectionError && (
        <div className="bg-red-600 text-white px-6 py-3 text-center font-medium">
          ⚠️ Connection Lost - Unable to reach API server
        </div>
      )}

      {/* Header */}
      <header className="bg-slate-800 border-b border-slate-700 px-6 py-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Activity className="w-8 h-8 text-blue-400" />
            <h1 className="text-2xl font-bold text-white">Sentinel</h1>
            <span className="text-slate-400 text-sm">Real-Time Log Analysis</span>
          </div>
          <div className="flex items-center gap-2">
            <div className={`w-3 h-3 rounded-full ${statusIndicator === 'green' ? 'bg-green-500' : 'bg-red-500'} animate-pulse`}></div>
            <span className="text-sm text-slate-400">
              {statusIndicator === 'green' ? 'System Healthy' : 'Errors Detected'}
            </span>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <KPICard
            icon={<AlertTriangle className="w-6 h-6" />}
            title="Total Open Alerts"
            value={stats?.open_incidents || 0}
            color="red"
          />
          <KPICard
            icon={<Shield className="w-6 h-6" />}
            title="System Health %"
            value={`${calculateSystemHealth()}%`}
            color="green"
          />
          <KPICard
            icon={<Wifi className="w-6 h-6" />}
            title="Active Watcher"
            value={watcherActive ? 'Running' : 'Stopped'}
            color={watcherActive ? 'green' : 'red'}
          />
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <StatCard
            icon={<AlertTriangle className="w-6 h-6" />}
            title="Total Errors"
            value={stats?.total_errors || 0}
            color="blue"
          />
          <StatCard
            icon={<Clock className="w-6 h-6" />}
            title="Open Incidents"
            value={stats?.open_incidents || 0}
            color="red"
          />
          <StatCard
            icon={<CheckCircle className="w-6 h-6" />}
            title="Resolved"
            value={stats?.resolved_incidents || 0}
            color="green"
          />
          <StatCard
            icon={<Activity className="w-6 h-6" />}
            title="Recent (10m)"
            value={stats?.recent_errors || 0}
            color="yellow"
          />
        </div>

        {/* Incidents Table */}
        <div className="bg-slate-800 rounded-lg border border-slate-700 overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-700 flex justify-between items-center">
            <h2 className="text-lg font-semibold text-white">Recent Incidents</h2>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                disabled={currentPage === 1}
                className="px-3 py-1 bg-slate-700 hover:bg-slate-600 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded transition-colors"
              >
                Previous
              </button>
              <span className="text-slate-400">Page {currentPage}</span>
              <button
                onClick={() => setCurrentPage(currentPage + 1)}
                disabled={incidents.length < 20}
                className="px-3 py-1 bg-slate-700 hover:bg-slate-600 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded transition-colors"
              >
                Next
              </button>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-700/50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">Level</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">Timestamp</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">Message</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">Status</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-300 uppercase tracking-wider">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700">
                {incidents.length === 0 ? (
                  <tr>
                    <td colSpan="5" className="px-6 py-12 text-center text-slate-400">
                      No incidents recorded yet
                    </td>
                  </tr>
                ) : (
                  incidents.map((incident) => (
                    <tr 
                      key={incident.id} 
                      className={`hover:bg-slate-700/30 transition-colors ${
                        incident.log_level === 'ERROR' ? 'bg-red-500/10' :
                        incident.log_level === 'WARN' ? 'bg-yellow-500/10' : ''
                      }`}
                    >
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-3 py-1 rounded-full text-xs font-medium border ${getLogLevelColor(incident.log_level)}`}>
                          {incident.log_level}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-300">
                        {formatTimestamp(incident.timestamp)}
                      </td>
                      <td className="px-6 py-4 text-sm text-slate-300">
                        <div className="flex items-center gap-2">
                          <span className="max-w-md truncate">{incident.message}</span>
                          <button
                            onClick={() => copyToClipboard(incident.message)}
                            className="p-1 hover:bg-slate-600 rounded transition-colors"
                            title="Copy to clipboard"
                          >
                            <Copy className="w-4 h-4 text-slate-400" />
                          </button>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(incident.status)}`}>
                          {incident.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {incident.status === 'Open' && (
                          <button
                            onClick={() => markAsResolved(incident.id)}
                            className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white text-sm font-medium rounded transition-colors"
                          >
                            Mark Resolved
                          </button>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  )
}

function KPICard({ icon, title, value, color }) {
  const colorClasses = {
    red: 'bg-red-500/20 text-red-400 border-red-500/30',
    green: 'bg-green-500/20 text-green-400 border-green-500/30',
  }

  return (
    <div className={`bg-slate-800 rounded-lg border p-6 ${colorClasses[color].split(' ').slice(2).join(' ')}`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-slate-400 text-sm font-medium">{title}</p>
          <p className="text-4xl font-bold text-white mt-2">{value}</p>
        </div>
        <div className={`p-4 rounded-lg ${colorClasses[color]}`}>
          {icon}
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon, title, value, color }) {
  const colorClasses = {
    blue: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
    red: 'bg-red-500/20 text-red-400 border-red-500/30',
    green: 'bg-green-500/20 text-green-400 border-green-500/30',
    yellow: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
  }

  return (
    <div className={`bg-slate-800 rounded-lg border p-6 ${colorClasses[color].split(' ').slice(2).join(' ')}`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-slate-400 text-sm font-medium">{title}</p>
          <p className="text-3xl font-bold text-white mt-2">{value}</p>
        </div>
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          {icon}
        </div>
      </div>
    </div>
  )
}

export default App
