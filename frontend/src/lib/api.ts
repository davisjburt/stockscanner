import axios from 'axios'

// Empty base URL = same origin; Vite dev server proxies /api → backend (required for Docker UI).
const envApi = import.meta.env.VITE_API_URL
const API_BASE_URL =
  envApi != null && String(envApi).length > 0 ? String(envApi) : ''

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export interface User {
  id: number
  email: string
  first_name?: string
  last_name?: string
  created_at: string
}

export interface Symbol {
  id: number
  ticker: string
  name?: string
  exchange?: string
  sector?: string
  industry?: string
  market_cap?: number
  is_active: boolean
  created_at: string
}

export interface Bar {
  id: number
  symbol_id: number
  timestamp: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface IndicatorSnapshot {
  id: number
  symbol_id: number
  timeframe: string
  timestamp: string
  sma_20?: number
  sma_50?: number
  sma_200?: number
  ema_12?: number
  ema_26?: number
  rsi?: number
  macd?: number
  macd_signal?: number
  macd_histogram?: number
  atr?: number
  bollinger_upper?: number
  bollinger_middle?: number
  bollinger_lower?: number
  volume_sma?: number
  volume_ratio?: number
  price_change_1d?: number
  price_change_5d?: number
  price_change_20d?: number
  created_at: string
}

export interface Watchlist {
  id: number
  user_id: number
  name: string
  description?: string
  is_public: boolean
  created_at: string
  updated_at: string
  symbols?: Symbol[]
}

export interface ScanDefinition {
  id: number
  user_id: number
  name: string
  description?: string
  is_public: boolean
  is_active: boolean
  rules: Record<string, any>
  scoring_weights: Record<string, any>
  created_at: string
  updated_at: string
}

export interface ScanHit {
  id: number
  scan_run_id: number
  symbol_id: number
  symbol: Symbol
  score: number
  explanation: string
  trigger_data: Record<string, any>
  created_at: string
}

export interface Alert {
  id: number
  user_id: number
  symbol_id: number
  symbol: Symbol
  scan_hit_id?: number
  title: string
  message: string
  alert_type: string
  severity: string
  is_read: boolean
  is_resolved: boolean
  created_at: string
  read_at?: string
  resolved_at?: string
}
