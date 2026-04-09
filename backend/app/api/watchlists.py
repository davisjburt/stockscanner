from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.app import db
from backend.app.models.watchlist import Watchlist, WatchlistSymbol
from backend.app.models.symbol import Symbol

watchlists_bp = Blueprint('watchlists', __name__)

@watchlists_bp.route('', methods=['GET'])
@jwt_required()
def get_watchlists():
    user_id = get_jwt_identity()
    watchlists = Watchlist.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        'watchlists': [watchlist.to_dict() for watchlist in watchlists]
    })

@watchlists_bp.route('', methods=['POST'])
@jwt_required()
def create_watchlist():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Watchlist name is required'}), 400
    
    watchlist = Watchlist(
        user_id=user_id,
        name=data['name'],
        description=data.get('description'),
        is_public=data.get('is_public', False)
    )
    
    db.session.add(watchlist)
    db.session.commit()
    
    return jsonify(watchlist.to_dict()), 201

@watchlists_bp.route('/<int:watchlist_id>', methods=['GET'])
@jwt_required()
def get_watchlist(watchlist_id):
    user_id = get_jwt_identity()
    watchlist = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    
    if not watchlist:
        return jsonify({'error': 'Watchlist not found'}), 404
    
    include_symbols = request.args.get('include_symbols', 'false').lower() == 'true'
    
    return jsonify(watchlist.to_dict(include_symbols=include_symbols))

@watchlists_bp.route('/<int:watchlist_id>', methods=['PUT'])
@jwt_required()
def update_watchlist(watchlist_id):
    user_id = get_jwt_identity()
    watchlist = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    
    if not watchlist:
        return jsonify({'error': 'Watchlist not found'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        watchlist.name = data['name']
    
    if 'description' in data:
        watchlist.description = data['description']
    
    if 'is_public' in data:
        watchlist.is_public = data['is_public']
    
    db.session.commit()
    
    return jsonify(watchlist.to_dict())

@watchlists_bp.route('/<int:watchlist_id>', methods=['DELETE'])
@jwt_required()
def delete_watchlist(watchlist_id):
    user_id = get_jwt_identity()
    watchlist = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    
    if not watchlist:
        return jsonify({'error': 'Watchlist not found'}), 404
    
    db.session.delete(watchlist)
    db.session.commit()
    
    return jsonify({'message': 'Watchlist deleted successfully'})

@watchlists_bp.route('/<int:watchlist_id>/symbols', methods=['POST'])
@jwt_required()
def add_symbol_to_watchlist(watchlist_id):
    user_id = get_jwt_identity()
    watchlist = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    
    if not watchlist:
        return jsonify({'error': 'Watchlist not found'}), 404
    
    data = request.get_json()
    
    if not data or not data.get('symbol_id'):
        return jsonify({'error': 'Symbol ID is required'}), 400
    
    symbol = Symbol.query.get(data['symbol_id'])
    if not symbol:
        return jsonify({'error': 'Symbol not found'}), 404
    
    # Check if symbol already exists in watchlist
    existing = WatchlistSymbol.query.filter_by(
        watchlist_id=watchlist_id,
        symbol_id=data['symbol_id']
    ).first()
    
    if existing:
        return jsonify({'error': 'Symbol already in watchlist'}), 409
    
    watchlist_symbol = WatchlistSymbol(
        watchlist_id=watchlist_id,
        symbol_id=data['symbol_id']
    )
    
    db.session.add(watchlist_symbol)
    db.session.commit()
    
    return jsonify(watchlist_symbol.to_dict()), 201

@watchlists_bp.route('/<int:watchlist_id>/symbols/<int:symbol_id>', methods=['DELETE'])
@jwt_required()
def remove_symbol_from_watchlist(watchlist_id, symbol_id):
    user_id = get_jwt_identity()
    
    # Verify watchlist belongs to user
    watchlist = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    if not watchlist:
        return jsonify({'error': 'Watchlist not found'}), 404
    
    watchlist_symbol = WatchlistSymbol.query.filter_by(
        watchlist_id=watchlist_id,
        symbol_id=symbol_id
    ).first()
    
    if not watchlist_symbol:
        return jsonify({'error': 'Symbol not found in watchlist'}), 404
    
    db.session.delete(watchlist_symbol)
    db.session.commit()
    
    return jsonify({'message': 'Symbol removed from watchlist successfully'})

@watchlists_bp.route('/<int:watchlist_id>/symbols', methods=['GET'])
@jwt_required()
def get_watchlist_symbols(watchlist_id):
    user_id = get_jwt_identity()
    watchlist = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    
    if not watchlist:
        return jsonify({'error': 'Watchlist not found'}), 404
    
    symbols = [ws.symbol.to_dict() for ws in watchlist.symbols]
    
    return jsonify({
        'symbols': symbols,
        'watchlist_id': watchlist_id,
        'watchlist_name': watchlist.name
    })
