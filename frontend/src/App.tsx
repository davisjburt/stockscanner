import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './lib/hooks/useAuth'
import { Layout } from './components/Layout'
import { LoginPage } from './pages/LoginPage'
import { DashboardPage } from './pages/DashboardPage'
import { ScannerPage } from './pages/ScannerPage'
import { SymbolDetailPage } from './pages/SymbolDetailPage'
import { WatchlistsPage } from './pages/WatchlistsPage'
import { SavedScansPage } from './pages/SavedScansPage'

function App() {
  const { user, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-lg">Loading...</div>
      </div>
    )
  }

  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    )
  }

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/scanner" element={<ScannerPage />} />
        <Route path="/symbol/:ticker" element={<SymbolDetailPage />} />
        <Route path="/watchlists" element={<WatchlistsPage />} />
        <Route path="/scans" element={<SavedScansPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  )
}

export default App
