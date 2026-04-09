from backend.app import db
from datetime import datetime

class Alert(db.Model):
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False, index=True)
    scan_hit_id = db.Column(db.Integer, db.ForeignKey('scan_hits.id'), nullable=True)
    
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    alert_type = db.Column(db.String(20), default='scan_hit')  # 'scan_hit', 'price_alert', 'volume_alert'
    severity = db.Column(db.String(10), default='medium')  # 'low', 'medium', 'high'
    
    is_read = db.Column(db.Boolean, default=False, index=True)
    is_resolved = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    read_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)
    
    # Relationships
    symbol = db.relationship('Symbol', backref='alerts')
    scan_hit = db.relationship('ScanHit', backref='alerts')
    
    __table_args__ = (db.Index('idx_user_created', 'user_id', 'created_at'),)
    
    def mark_as_read(self):
        self.is_read = True
        self.read_at = datetime.utcnow()
    
    def mark_as_resolved(self):
        self.is_resolved = True
        self.resolved_at = datetime.utcnow()
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'symbol_id': self.symbol_id,
            'symbol': self.symbol.to_dict() if self.symbol else None,
            'scan_hit_id': self.scan_hit_id,
            'title': self.title,
            'message': self.message,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'is_read': self.is_read,
            'is_resolved': self.is_resolved,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }
