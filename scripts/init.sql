-- Create database extensions for enhanced functionality
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create indexes for better performance (these will be created by Flask-Migrate but included for reference)
-- These are already defined in the models but listed here for visibility

-- Indexes for market data tables
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_bars_1m_symbol_timestamp ON bars_1m(symbol_id, timestamp);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_bars_5m_symbol_timestamp ON bars_5m(symbol_id, timestamp);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_bars_1d_symbol_timestamp ON bars_1d(symbol_id, timestamp);

-- Indexes for scan results
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_scan_hits_score ON scan_hits(score DESC);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_scan_hits_created ON scan_hits(created_at DESC);

-- Indexes for alerts
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alerts_user_unread ON alerts(user_id, is_read, created_at DESC);

-- Set up database configuration for better performance
-- Note: pg_stat_statements needs to be loaded before these settings work
-- ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';
-- ALTER SYSTEM SET track_activity_query_size = 2048;
-- ALTER SYSTEM SET pg_stat_statements.track = 'all';

-- Configure timezone
SET timezone = 'UTC';
