from backend.app import db
from datetime import datetime

class Watchlist(db.Model):
    __tablename__ = 'watchlists'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_public = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    symbols = db.relationship('WatchlistSymbol', backref='watchlist', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_symbols=False):
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'description': self.description,
            'is_public': self.is_public,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_symbols:
            result['symbols'] = [ws.symbol.to_dict() for ws in self.symbols]
        
        return result

class WatchlistSymbol(db.Model):
    __tablename__ = 'watchlist_symbols'
    
    id = db.Column(db.Integer, primary_key=True)
    watchlist_id = db.Column(db.Integer, db.ForeignKey('watchlists.id'), nullable=False)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint to prevent duplicate symbols in a watchlist
    __table_args__ = (db.UniqueConstraint('watchlist_id', 'symbol_id'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'watchlist_id': self.watchlist_id,
            'symbol_id': self.symbol_id,
            'symbol': self.symbol.to_dict() if self.symbol else None,
            'added_at': self.added_at.isoformat() if self.added_at else None
        }
