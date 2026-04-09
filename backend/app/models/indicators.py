from backend.app import db
from datetime import datetime

class IndicatorSnapshot(db.Model):
    __tablename__ = 'indicator_snapshots'
    
    id = db.Column(db.Integer, primary_key=True)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False, index=True)
    timeframe = db.Column(db.String(10), nullable=False)  # '1m', '5m', '1d'
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    
    # Trend indicators
    sma_20 = db.Column(db.Numeric(10, 2))
    sma_50 = db.Column(db.Numeric(10, 2))
    sma_200 = db.Column(db.Numeric(10, 2))
    ema_12 = db.Column(db.Numeric(10, 2))
    ema_26 = db.Column(db.Numeric(10, 2))
    
    # Momentum indicators
    rsi = db.Column(db.Numeric(5, 2))
    macd = db.Column(db.Numeric(10, 4))
    macd_signal = db.Column(db.Numeric(10, 4))
    macd_histogram = db.Column(db.Numeric(10, 4))
    
    # Volatility indicators
    atr = db.Column(db.Numeric(10, 2))
    bollinger_upper = db.Column(db.Numeric(10, 2))
    bollinger_middle = db.Column(db.Numeric(10, 2))
    bollinger_lower = db.Column(db.Numeric(10, 2))
    
    # Volume indicators
    volume_sma = db.Column(db.Numeric(12, 2))
    volume_ratio = db.Column(db.Numeric(5, 2))
    
    # Price-based indicators
    price_change_1d = db.Column(db.Numeric(5, 2))
    price_change_5d = db.Column(db.Numeric(5, 2))
    price_change_20d = db.Column(db.Numeric(5, 2))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.Index('idx_symbol_timeframe_timestamp', 'symbol_id', 'timeframe', 'timestamp'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'symbol_id': self.symbol_id,
            'timeframe': self.timeframe,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'sma_20': float(self.sma_20) if self.sma_20 else None,
            'sma_50': float(self.sma_50) if self.sma_50 else None,
            'sma_200': float(self.sma_200) if self.sma_200 else None,
            'ema_12': float(self.ema_12) if self.ema_12 else None,
            'ema_26': float(self.ema_26) if self.ema_26 else None,
            'rsi': float(self.rsi) if self.rsi else None,
            'macd': float(self.macd) if self.macd else None,
            'macd_signal': float(self.macd_signal) if self.macd_signal else None,
            'macd_histogram': float(self.macd_histogram) if self.macd_histogram else None,
            'atr': float(self.atr) if self.atr else None,
            'bollinger_upper': float(self.bollinger_upper) if self.bollinger_upper else None,
            'bollinger_middle': float(self.bollinger_middle) if self.bollinger_middle else None,
            'bollinger_lower': float(self.bollinger_lower) if self.bollinger_lower else None,
            'volume_sma': float(self.volume_sma) if self.volume_sma else None,
            'volume_ratio': float(self.volume_ratio) if self.volume_ratio else None,
            'price_change_1d': float(self.price_change_1d) if self.price_change_1d else None,
            'price_change_5d': float(self.price_change_5d) if self.price_change_5d else None,
            'price_change_20d': float(self.price_change_20d) if self.price_change_20d else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
