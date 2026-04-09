from backend.app import db
from datetime import datetime
import json

class ScanDefinition(db.Model):
    __tablename__ = 'scan_definitions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_public = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True, index=True)
    
    # JSON configuration for scan rules
    rules = db.Column(db.Text, nullable=False)  # JSON string of scan conditions
    
    # Scoring configuration
    scoring_weights = db.Column(db.Text)  # JSON string of scoring weights
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    scan_runs = db.relationship('ScanRun', backref='scan_definition', lazy=True, cascade='all, delete-orphan')
    
    def get_rules(self):
        return json.loads(self.rules) if self.rules else {}
    
    def set_rules(self, rules_dict):
        self.rules = json.dumps(rules_dict)
    
    def get_scoring_weights(self):
        return json.loads(self.scoring_weights) if self.scoring_weights else {}
    
    def set_scoring_weights(self, weights_dict):
        self.scoring_weights = json.dumps(weights_dict)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'description': self.description,
            'is_public': self.is_public,
            'is_active': self.is_active,
            'rules': self.get_rules(),
            'scoring_weights': self.get_scoring_weights(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ScanRun(db.Model):
    __tablename__ = 'scan_runs'
    
    id = db.Column(db.Integer, primary_key=True)
    scan_definition_id = db.Column(db.Integer, db.ForeignKey('scan_definitions.id'), nullable=False, index=True)
    status = db.Column(db.String(20), default='running')  # 'running', 'completed', 'failed'
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    symbols_scanned = db.Column(db.Integer, default=0)
    hits_found = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)
    
    # Relationships
    scan_hits = db.relationship('ScanHit', backref='scan_run', lazy=True, cascade='all, delete-orphan')
    
    __table_args__ = (db.Index('idx_scan_definition_created', 'scan_definition_id', 'started_at'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'scan_definition_id': self.scan_definition_id,
            'status': self.status,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'symbols_scanned': self.symbols_scanned,
            'hits_found': self.hits_found,
            'error_message': self.error_message
        }

class ScanHit(db.Model):
    __tablename__ = 'scan_hits'
    
    id = db.Column(db.Integer, primary_key=True)
    scan_run_id = db.Column(db.Integer, db.ForeignKey('scan_runs.id'), nullable=False, index=True)
    symbol_id = db.Column(db.Integer, db.ForeignKey('symbols.id'), nullable=False, index=True)
    score = db.Column(db.Numeric(5, 2), nullable=False)
    explanation = db.Column(db.Text, nullable=False)  # Plain English explanation
    trigger_data = db.Column(db.Text)  # JSON string of detailed trigger data
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def get_trigger_data(self):
        return json.loads(self.trigger_data) if self.trigger_data else {}
    
    def set_trigger_data(self, data_dict):
        self.trigger_data = json.dumps(data_dict)
    
    def to_dict(self):
        return {
            'id': self.id,
            'scan_run_id': self.scan_run_id,
            'symbol_id': self.symbol_id,
            'symbol': self.symbol.to_dict() if self.symbol else None,
            'score': float(self.score),
            'explanation': self.explanation,
            'trigger_data': self.get_trigger_data(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
