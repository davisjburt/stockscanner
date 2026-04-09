import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { api, ScanHit, Alert } from '../lib/api'
import { TrendingUp, Bell, Eye, ArrowUp, ArrowDown } from 'lucide-react'

export function DashboardPage() {
  const { data: latestScanResults } = useQuery({
    queryKey: ['scans', 'latest'],
    queryFn: async () => {
      const response = await api.get('/api/scans/latest')
      return response.data as { results: ScanHit[]; total_hits: number }
    },
    refetchInterval: 5 * 60 * 1000, // Refresh every 5 minutes
  })

  const { data: alerts } = useQuery({
    queryKey: ['alerts', 'unread'],
    queryFn: async () => {
      const response = await api.get('/api/alerts?is_read=false&per_page=10')
      return response.data as { alerts: Alert[]; pagination: any }
    },
    refetchInterval: 2 * 60 * 1000, // Refresh every 2 minutes
  })

  const { data: unreadCount } = useQuery({
    queryKey: ['alerts', 'unread-count'],
    queryFn: async () => {
      const response = await api.get('/api/alerts/unread-count')
      return response.data as { unread_count: number }
    },
    refetchInterval: 2 * 60 * 1000,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Your stock scanning overview</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-primary-100 rounded-lg">
              <TrendingUp className="h-6 w-6 text-primary-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Latest Scan Hits</p>
              <p className="text-2xl font-bold text-gray-900">
                {latestScanResults?.total_hits || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-red-100 rounded-lg">
              <Bell className="h-6 w-6 text-red-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Unread Alerts</p>
              <p className="text-2xl font-bold text-gray-900">
                {unreadCount?.unread_count || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <ArrowUp className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Active Scans</p>
              <p className="text-2xl font-bold text-gray-900">3</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Eye className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Watchlists</p>
              <p className="text-2xl font-bold text-gray-900">2</p>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Latest Scan Results */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Latest Scan Results</h2>
            <Link
              to="/scanner"
              className="text-primary-600 hover:text-primary-700 text-sm font-medium"
            >
              View All
            </Link>
          </div>
          
          <div className="space-y-3">
            {latestScanResults?.results?.slice(0, 5).map((hit) => (
              <div key={hit.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <Link
                    to={`/symbol/${hit.symbol.ticker}`}
                    className="font-medium text-gray-900 hover:text-primary-600"
                  >
                    {hit.symbol.ticker}
                  </Link>
                  <p className="text-sm text-gray-600">{hit.symbol.name}</p>
                </div>
                <div className="text-right">
                  <div className="flex items-center">
                    <span className="text-lg font-bold text-primary-600">{hit.score}</span>
                    <ArrowUp className="h-4 w-4 text-green-500 ml-1" />
                  </div>
                  <p className="text-xs text-gray-500 max-w-xs truncate">{hit.explanation}</p>
                </div>
              </div>
            ))}
            
            {(!latestScanResults?.results || latestScanResults.results.length === 0) && (
              <div className="text-center py-8 text-gray-500">
                <TrendingUp className="h-12 w-12 mx-auto mb-2 text-gray-300" />
                <p>No scan results yet</p>
                <p className="text-sm">Run a scan to see results here</p>
              </div>
            )}
          </div>
        </div>

        {/* Recent Alerts */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Recent Alerts</h2>
            <Link
              to="/alerts"
              className="text-primary-600 hover:text-primary-700 text-sm font-medium"
            >
              View All
            </Link>
          </div>
          
          <div className="space-y-3">
            {alerts?.alerts?.slice(0, 5).map((alert) => (
              <div key={alert.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center">
                  <div className={`w-2 h-2 rounded-full mr-3 ${
                    alert.severity === 'high' ? 'bg-red-500' :
                    alert.severity === 'medium' ? 'bg-yellow-500' : 'bg-blue-500'
                  }`} />
                  <div>
                    <p className="font-medium text-gray-900">{alert.title}</p>
                    <p className="text-sm text-gray-600">{alert.symbol.ticker}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-xs text-gray-500">
                    {new Date(alert.created_at).toLocaleTimeString()}
                  </p>
                  <span className={`inline-block px-2 py-1 text-xs rounded-full ${
                    alert.severity === 'high' ? 'bg-red-100 text-red-800' :
                    alert.severity === 'medium' ? 'bg-yellow-100 text-yellow-800' : 
                    'bg-blue-100 text-blue-800'
                  }`}>
                    {alert.severity}
                  </span>
                </div>
              </div>
            ))}
            
            {(!alerts?.alerts || alerts.alerts.length === 0) && (
              <div className="text-center py-8 text-gray-500">
                <Bell className="h-12 w-12 mx-auto mb-2 text-gray-300" />
                <p>No new alerts</p>
                <p className="text-sm">Alerts will appear here when triggered</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
