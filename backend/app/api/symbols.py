from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from backend.app import db
from backend.app.models.symbol import Symbol
from backend.app.models.market_data import Bar1d, Bar5m, Bar1m
from backend.app.models.indicators import IndicatorSnapshot

symbols_bp = Blueprint('symbols', __name__)

@symbols_bp.route('', methods=['GET'])
def get_symbols():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    search = request.args.get('search', '')
    sector = request.args.get('sector')
    is_active = request.args.get('is_active', type=bool)
    
    query = Symbol.query
    
    if search:
        query = query.filter(
            Symbol.ticker.ilike(f'%{search}%') | 
            Symbol.name.ilike(f'%{search}%')
        )
    
    if sector:
        query = query.filter(Symbol.sector == sector)
    
    if is_active is not None:
        query = query.filter(Symbol.is_active == is_active)
    
    symbols = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    return jsonify({
        'symbols': [symbol.to_dict() for symbol in symbols.items],
        'pagination': {
            'page': symbols.page,
            'pages': symbols.pages,
            'per_page': symbols.per_page,
            'total': symbols.total,
            'has_next': symbols.has_next,
            'has_prev': symbols.has_prev
        }
    })

@symbols_bp.route('/<ticker>', methods=['GET'])
def get_symbol(ticker):
    symbol = Symbol.query.filter_by(ticker=ticker.upper()).first()
    
    if not symbol:
        return jsonify({'error': 'Symbol not found'}), 404
    
    return jsonify(symbol.to_dict())

@symbols_bp.route('/<ticker>/summary', methods=['GET'])
def get_symbol_summary(ticker):
    symbol = Symbol.query.filter_by(ticker=ticker.upper()).first()
    
    if not symbol:
        return jsonify({'error': 'Symbol not found'}), 404
    
    # Get latest indicators
    latest_indicators = IndicatorSnapshot.query.filter_by(
        symbol_id=symbol.id,
        timeframe='1d'
    ).order_by(IndicatorSnapshot.timestamp.desc()).first()
    
    # Get latest daily bar
    latest_bar = Bar1d.query.filter_by(
        symbol_id=symbol.id
    ).order_by(Bar1d.timestamp.desc()).first()
    
    summary = symbol.to_dict()
    summary['latest_bar'] = latest_bar.to_dict() if latest_bar else None
    summary['latest_indicators'] = latest_indicators.to_dict() if latest_indicators else None
    
    return jsonify(summary)

@symbols_bp.route('/<ticker>/bars', methods=['GET'])
def get_symbol_bars(ticker):
    symbol = Symbol.query.filter_by(ticker=ticker.upper()).first()
    
    if not symbol:
        return jsonify({'error': 'Symbol not found'}), 404
    
    timeframe = request.args.get('timeframe', '1d')
    limit = request.args.get('limit', 100, type=int)
    
    # Select the appropriate bar table based on timeframe
    bar_model = {'1m': Bar1m, '5m': Bar5m, '1d': Bar1d}.get(timeframe)
    
    if not bar_model:
        return jsonify({'error': 'Invalid timeframe. Use 1m, 5m, or 1d'}), 400
    
    bars = bar_model.query.filter_by(symbol_id=symbol.id).order_by(
        bar_model.timestamp.desc()
    ).limit(limit).all()
    
    return jsonify({
        'bars': [bar.to_dict() for bar in reversed(bars)],  # Return in chronological order
        'timeframe': timeframe,
        'symbol': symbol.ticker
    })

@symbols_bp.route('/<ticker>/indicators', methods=['GET'])
def get_symbol_indicators(ticker):
    symbol = Symbol.query.filter_by(ticker=ticker.upper()).first()
    
    if not symbol:
        return jsonify({'error': 'Symbol not found'}), 404
    
    timeframe = request.args.get('timeframe', '1d')
    limit = request.args.get('limit', 50, type=int)
    
    indicators = IndicatorSnapshot.query.filter_by(
        symbol_id=symbol.id,
        timeframe=timeframe
    ).order_by(IndicatorSnapshot.timestamp.desc()).limit(limit).all()
    
    return jsonify({
        'indicators': [indicator.to_dict() for indicator in reversed(indicators)],
        'timeframe': timeframe,
        'symbol': symbol.ticker
    })

@symbols_bp.route('/<ticker>/alerts', methods=['GET'])
@jwt_required()
def get_symbol_alerts(ticker):
    symbol = Symbol.query.filter_by(ticker=ticker.upper()).first()
    
    if not symbol:
        return jsonify({'error': 'Symbol not found'}), 404
    
    from backend.app.models.alert import Alert
    from flask_jwt_extended import get_jwt_identity
    
    user_id = get_jwt_identity()
    
    alerts = Alert.query.filter_by(
        symbol_id=symbol.id,
        user_id=user_id
    ).order_by(Alert.created_at.desc()).limit(50).all()
    
    return jsonify({
        'alerts': [alert.to_dict() for alert in alerts],
        'symbol': symbol.ticker
    })
