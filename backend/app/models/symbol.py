from backend.app import db
from datetime import datetime

class Symbol(db.Model):
    __tablename__ = 'symbols'
    
    id = db.Column(db.Integer, primary_key=True)
    ticker = db.Column(db.String(10), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100))
    exchange = db.Column(db.String(20))
    sector = db.Column(db.String(50))
    industry = db.Column(db.String(100))
    market_cap = db.Column(db.BigInteger)
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    watchlist_symbols = db.relationship('WatchlistSymbol', backref='symbol', lazy=True, cascade='all, delete-orphan')
    bars_1m = db.relationship('Bar1m', backref='symbol', lazy=True, cascade='all, delete-orphan')
    bars_5m = db.relationship('Bar5m', backref='symbol', lazy=True, cascade='all, delete-orphan')
    bars_1d = db.relationship('Bar1d', backref='symbol', lazy=True, cascade='all, delete-orphan')
    indicator_snapshots = db.relationship('IndicatorSnapshot', backref='symbol', lazy=True, cascade='all, delete-orphan')
    scan_hits = db.relationship('ScanHit', backref='symbol', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'ticker': self.ticker,
            'name': self.name,
            'exchange': self.exchange,
            'sector': self.sector,
            'industry': self.industry,
            'market_cap': self.market_cap,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
