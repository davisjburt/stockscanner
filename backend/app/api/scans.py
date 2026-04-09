from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.app import db
from backend.app.models.scanner import ScanDefinition, ScanRun, ScanHit

scans_bp = Blueprint('scans', __name__)

@scans_bp.route('', methods=['GET'])
@jwt_required()
def get_scans():
    user_id = get_jwt_identity()
    include_public = request.args.get('include_public', 'true').lower() == 'true'
    
    query = ScanDefinition.query.filter_by(user_id=user_id)
    
    if include_public:
        # Include public scans from other users
        public_scans = ScanDefinition.query.filter_by(is_public=True).filter(
            ScanDefinition.user_id != user_id
        )
        query = query.union(public_scans)
    
    scans = query.order_by(ScanDefinition.updated_at.desc()).all()
    
    return jsonify({
        'scans': [scan.to_dict() for scan in scans]
    })

@scans_bp.route('', methods=['POST'])
@jwt_required()
def create_scan():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Scan name is required'}), 400
    
    if not data.get('rules'):
        return jsonify({'error': 'Scan rules are required'}), 400
    
    scan = ScanDefinition(
        user_id=user_id,
        name=data['name'],
        description=data.get('description'),
        is_public=data.get('is_public', False),
        is_active=data.get('is_active', True)
    )
    
    scan.set_rules(data['rules'])
    
    if data.get('scoring_weights'):
        scan.set_scoring_weights(data['scoring_weights'])
    
    db.session.add(scan)
    db.session.commit()
    
    return jsonify(scan.to_dict()), 201

@scans_bp.route('/<int:scan_id>', methods=['GET'])
@jwt_required()
def get_scan(scan_id):
    user_id = get_jwt_identity()
    scan = ScanDefinition.query.filter(
        (ScanDefinition.id == scan_id) & 
        ((ScanDefinition.user_id == user_id) | (ScanDefinition.is_public == True))
    ).first()
    
    if not scan:
        return jsonify({'error': 'Scan not found'}), 404
    
    return jsonify(scan.to_dict())

@scans_bp.route('/<int:scan_id>', methods=['PUT'])
@jwt_required()
def update_scan(scan_id):
    user_id = get_jwt_identity()
    scan = ScanDefinition.query.filter_by(id=scan_id, user_id=user_id).first()
    
    if not scan:
        return jsonify({'error': 'Scan not found or you do not have permission to edit it'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        scan.name = data['name']
    
    if 'description' in data:
        scan.description = data['description']
    
    if 'is_public' in data:
        scan.is_public = data['is_public']
    
    if 'is_active' in data:
        scan.is_active = data['is_active']
    
    if data.get('rules'):
        scan.set_rules(data['rules'])
    
    if data.get('scoring_weights'):
        scan.set_scoring_weights(data['scoring_weights'])
    
    db.session.commit()
    
    return jsonify(scan.to_dict())

@scans_bp.route('/<int:scan_id>', methods=['DELETE'])
@jwt_required()
def delete_scan(scan_id):
    user_id = get_jwt_identity()
    scan = ScanDefinition.query.filter_by(id=scan_id, user_id=user_id).first()
    
    if not scan:
        return jsonify({'error': 'Scan not found or you do not have permission to delete it'}), 404
    
    db.session.delete(scan)
    db.session.commit()
    
    return jsonify({'message': 'Scan deleted successfully'})

@scans_bp.route('/<int:scan_id>/run', methods=['POST'])
@jwt_required()
def run_scan(scan_id):
    user_id = get_jwt_identity()
    scan = ScanDefinition.query.filter(
        (ScanDefinition.id == scan_id) & 
        ((ScanDefinition.user_id == user_id) | (ScanDefinition.is_public == True))
    ).first()
    
    if not scan:
        return jsonify({'error': 'Scan not found'}), 404
    
    if not scan.is_active:
        return jsonify({'error': 'Scan is not active'}), 400
    
    # Create a new scan run
    scan_run = ScanRun(
        scan_definition_id=scan_id,
        status='running'
    )
    
    db.session.add(scan_run)
    db.session.commit()
    
    # TODO: Queue the scan job to run in the background
    # This would typically be handled by the worker service
    
    return jsonify(scan_run.to_dict()), 201

@scans_bp.route('/<int:scan_id>/results', methods=['GET'])
@jwt_required()
def get_scan_results(scan_id):
    user_id = get_jwt_identity()
    scan = ScanDefinition.query.filter(
        (ScanDefinition.id == scan_id) & 
        ((ScanDefinition.user_id == user_id) | (ScanDefinition.is_public == True))
    ).first()
    
    if not scan:
        return jsonify({'error': 'Scan not found'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    # Get the latest completed scan run
    latest_run = ScanRun.query.filter_by(
        scan_definition_id=scan_id,
        status='completed'
    ).order_by(ScanRun.completed_at.desc()).first()
    
    if not latest_run:
        return jsonify({
            'scan_id': scan_id,
            'message': 'No completed scan runs found',
            'results': []
        })
    
    scan_hits = ScanHit.query.filter_by(
        scan_run_id=latest_run.id
    ).order_by(ScanHit.score.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    return jsonify({
        'scan_id': scan_id,
        'scan_run': latest_run.to_dict(),
        'results': [hit.to_dict() for hit in scan_hits.items],
        'pagination': {
            'page': scan_hits.page,
            'pages': scan_hits.pages,
            'per_page': scan_hits.per_page,
            'total': scan_hits.total,
            'has_next': scan_hits.has_next,
            'has_prev': scan_hits.has_prev
        }
    })

@scans_bp.route('/latest', methods=['GET'])
@jwt_required()
def get_latest_scan_results():
    """Get the latest results from all active scans for the current user"""
    user_id = get_jwt_identity()
    limit = request.args.get('limit', 100, type=int)
    
    # Get latest completed runs for user's active scans
    latest_runs = db.session.query(ScanRun).join(ScanDefinition).filter(
        ScanDefinition.user_id == user_id,
        ScanDefinition.is_active == True,
        ScanRun.status == 'completed'
    ).distinct(ScanRun.scan_definition_id).order_by(
        ScanRun.scan_definition_id,
        ScanRun.completed_at.desc()
    ).all()
    
    all_hits = []
    for run in latest_runs:
        hits = ScanHit.query.filter_by(scan_run_id=run.id).order_by(
            ScanHit.score.desc()
        ).limit(20).all()  # Limit hits per scan
        all_hits.extend(hits)
    
    # Sort all hits by score and limit total results
    all_hits.sort(key=lambda x: x.score, reverse=True)
    all_hits = all_hits[:limit]
    
    return jsonify({
        'results': [hit.to_dict() for hit in all_hits],
        'total_hits': len(all_hits)
    })
