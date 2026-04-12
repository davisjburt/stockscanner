from backend.app import db
from datetime import datetime

class Bar1m(db.Model):
    __tablename__ = 'bars_1m'
    
    id = db.Column(db.Integer, primary_key=True)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False, index=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    open = db.Column(db.Numeric(10, 2), nullable=False)
    high = db.Column(db.Numeric(10, 2), nullable=False)
    low = db.Column(db.Numeric(10, 2), nullable=False)
    close = db.Column(db.Numeric(10, 2), nullable=False)
    volume = db.Column(db.BigInteger, nullable=False)
    
    # Composite index for efficient time-series queries
    __table_args__ = (db.Index('idx_bars_1m_symbol_timestamp', 'symbol_id', 'timestamp'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'symbol_id': self.symbol_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'open': float(self.open),
            'high': float(self.high),
            'low': float(self.low),
            'close': float(self.close),
            'volume': int(self.volume)
        }

class Bar5m(db.Model):
    __tablename__ = 'bars_5m'
    
    id = db.Column(db.Integer, primary_key=True)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False, index=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    open = db.Column(db.Numeric(10, 2), nullable=False)
    high = db.Column(db.Numeric(10, 2), nullable=False)
    low = db.Column(db.Numeric(10, 2), nullable=False)
    close = db.Column(db.Numeric(10, 2), nullable=False)
    volume = db.Column(db.BigInteger, nullable=False)
    
    __table_args__ = (db.Index('idx_bars_5m_symbol_timestamp', 'symbol_id', 'timestamp'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'symbol_id': self.symbol_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'open': float(self.open),
            'high': float(self.high),
            'low': float(self.low),
            'close': float(self.close),
            'volume': int(self.volume)
        }

class Bar1d(db.Model):
    __tablename__ = 'bars_1d'
    
    id = db.Column(db.Integer, primary_key=True)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False, index=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    open = db.Column(db.Numeric(10, 2), nullable=False)
    high = db.Column(db.Numeric(10, 2), nullable=False)
    low = db.Column(db.Numeric(10, 2), nullable=False)
    close = db.Column(db.Numeric(10, 2), nullable=False)
    volume = db.Column(db.BigInteger, nullable=False)
    
    __table_args__ = (db.Index('idx_bars_1d_symbol_timestamp', 'symbol_id', 'timestamp'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'symbol_id': self.symbol_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'open': float(self.open),
            'high': float(self.high),
            'low': float(self.low),
            'close': float(self.close),
            'volume': int(self.volume)
        }
