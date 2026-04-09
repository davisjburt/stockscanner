from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.app import db
from backend.app.models.alert import Alert

alerts_bp = Blueprint('alerts', __name__)

@alerts_bp.route('', methods=['GET'])
@jwt_required()
def get_alerts():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    is_read = request.args.get('is_read', type=bool)
    alert_type = request.args.get('alert_type')
    severity = request.args.get('severity')
    
    query = Alert.query.filter_by(user_id=user_id)
    
    if is_read is not None:
        query = query.filter(Alert.is_read == is_read)
    
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    alerts = query.order_by(Alert.created_at.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    return jsonify({
        'alerts': [alert.to_dict() for alert in alerts.items],
        'pagination': {
            'page': alerts.page,
            'pages': alerts.pages,
            'per_page': alerts.per_page,
            'total': alerts.total,
            'has_next': alerts.has_next,
            'has_prev': alerts.has_prev
        }
    })

@alerts_bp.route('/<int:alert_id>/read', methods=['PATCH'])
@jwt_required()
def mark_alert_as_read(alert_id):
    user_id = get_jwt_identity()
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()
    
    if not alert:
        return jsonify({'error': 'Alert not found'}), 404
    
    alert.mark_as_read()
    db.session.commit()
    
    return jsonify(alert.to_dict())

@alerts_bp.route('/<int:alert_id>/resolve', methods=['PATCH'])
@jwt_required()
def resolve_alert(alert_id):
    user_id = get_jwt_identity()
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()
    
    if not alert:
        return jsonify({'error': 'Alert not found'}), 404
    
    alert.mark_as_resolved()
    db.session.commit()
    
    return jsonify(alert.to_dict())

@alerts_bp.route('/mark-all-read', methods=['POST'])
@jwt_required()
def mark_all_alerts_as_read():
    user_id = get_jwt_identity()
    
    unread_alerts = Alert.query.filter_by(user_id=user_id, is_read=False).all()
    
    for alert in unread_alerts:
        alert.mark_as_read()
    
    db.session.commit()
    
    return jsonify({
        'message': f'Marked {len(unread_alerts)} alerts as read'
    })

@alerts_bp.route('/unread-count', methods=['GET'])
@jwt_required()
def get_unread_alerts_count():
    user_id = get_jwt_identity()
    
    unread_count = Alert.query.filter_by(user_id=user_id, is_read=False).count()
    
    return jsonify({
        'unread_count': unread_count
    })
