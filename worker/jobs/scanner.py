import logging
from datetime import datetime
from backend.app import db
from backend.app.models.scanner import ScanDefinition, ScanRun, ScanHit
from backend.app.models.symbol import Symbol
from backend.app.models.indicators import IndicatorSnapshot
from backend.app.models.alert import Alert

logger = logging.getLogger(__name__)

def run_scan_definitions():
    """Execute all active scan definitions"""
    logger.info("Starting scan execution...")
    
    try:
        active_scans = ScanDefinition.query.filter_by(is_active=True).all()
        
        for scan_definition in active_scans:
            try:
                execute_scan(scan_definition)
            except Exception as e:
                logger.error(f"Error executing scan {scan_definition.name}: {e}")
                continue
        
        logger.info(f"Successfully executed {len(active_scans)} scans")
        
    except Exception as e:
        logger.error(f"Error in scan execution: {e}")

def execute_scan(scan_definition):
    """Execute a single scan definition"""
    
    # Create a new scan run
    scan_run = ScanRun(
        scan_definition_id=scan_definition.id,
        status='running'
    )
    db.session.add(scan_run)
    db.session.commit()
    
    try:
        # Get scan rules
        rules = scan_definition.get_rules()
        scoring_weights = scan_definition.get_scoring_weights()
        
        # Get symbols to scan (limit to 100 for performance)
        active_symbols = Symbol.query.filter_by(is_active=True).limit(100).all()
        
        hits = []
        symbols_scanned = 0
        
        for symbol in active_symbols:
            try:
                # Get latest indicators for the symbol
                indicators = IndicatorSnapshot.query.filter_by(
                    symbol_id=symbol.id,
                    timeframe='1d'  # Use daily timeframe for scanning
                ).order_by(IndicatorSnapshot.timestamp.desc()).first()
                
                if not indicators:
                    continue
                
                # Evaluate scan rules
                score, explanation, trigger_data = evaluate_scan_rules(
                    symbol, indicators, rules, scoring_weights
                )
                
                if score > 0:  # Only save hits with positive scores
                    hit = ScanHit(
                        scan_run_id=scan_run.id,
                        symbol_id=symbol.id,
                        score=score,
                        explanation=explanation
                    )
                    hit.set_trigger_data(trigger_data)
                    hits.append(hit)
                
                symbols_scanned += 1
                
            except Exception as e:
                logger.error(f"Error scanning symbol {symbol.ticker}: {e}")
                continue
        
        # Save all hits
        for hit in hits:
            db.session.add(hit)
        
        # Update scan run
        scan_run.status = 'completed'
        scan_run.completed_at = datetime.utcnow()
        scan_run.symbols_scanned = symbols_scanned
        scan_run.hits_found = len(hits)
        
        db.session.commit()
        
        logger.info(f"Scan {scan_definition.name} completed: {len(hits)} hits from {symbols_scanned} symbols")
        
    except Exception as e:
        scan_run.status = 'failed'
        scan_run.completed_at = datetime.utcnow()
        scan_run.error_message = str(e)
        db.session.commit()
        raise e

def evaluate_scan_rules(symbol, indicators, rules, scoring_weights):
    """Evaluate scan rules for a symbol and return score, explanation, and trigger data"""
    
    score = 0
    explanations = []
    trigger_data = {}
    
    # Default scoring weights if not provided
    default_weights = {
        'trend': 0.4,
        'momentum': 0.3,
        'volume': 0.2,
        'volatility': 0.1
    }
    weights = scoring_weights if scoring_weights else default_weights
    
    # Trend analysis
    trend_score, trend_explanations = analyze_trend(indicators)
    if trend_score > 0:
        score += trend_score * weights['trend']
        explanations.extend(trend_explanations)
        trigger_data['trend'] = {
            'score': trend_score,
            'indicators': {
                'sma_20': indicators.sma_20,
                'sma_50': indicators.sma_50,
                'price_change_20d': indicators.price_change_20d
            }
        }
    
    # Momentum analysis
    momentum_score, momentum_explanations = analyze_momentum(indicators)
    if momentum_score > 0:
        score += momentum_score * weights['momentum']
        explanations.extend(momentum_explanations)
        trigger_data['momentum'] = {
            'score': momentum_score,
            'indicators': {
                'rsi': indicators.rsi,
                'macd': indicators.macd,
                'price_change_5d': indicators.price_change_5d
            }
        }
    
    # Volume analysis
    volume_score, volume_explanations = analyze_volume(indicators)
    if volume_score > 0:
        score += volume_score * weights['volume']
        explanations.extend(volume_explanations)
        trigger_data['volume'] = {
            'score': volume_score,
            'indicators': {
                'volume_ratio': indicators.volume_ratio,
                'volume_sma': indicators.volume_sma
            }
        }
    
    # Volatility analysis
    volatility_score, volatility_explanations = analyze_volatility(indicators)
    if volatility_score > 0:
        score += volatility_score * weights['volatility']
        explanations.extend(volatility_explanations)
        trigger_data['volatility'] = {
            'score': volatility_score,
            'indicators': {
                'atr': indicators.atr,
                'bollinger_upper': indicators.bollinger_upper,
                'bollinger_lower': indicators.bollinger_lower
            }
        }
    
    # Generate explanation
    if explanations:
        explanation = f"{symbol.ticker}: " + ", ".join(explanations)
    else:
        explanation = f"{symbol.ticker}: No clear signals detected"
    
    return round(score, 2), explanation, trigger_data

def analyze_trend(indicators):
    """Analyze trend indicators"""
    score = 0
    explanations = []
    
    # Price above moving averages
    current_price = None  # Would need to get from latest bar
    if indicators.sma_20 and current_price and current_price > indicators.sma_20:
        score += 25
        explanations.append("Above 20-day SMA")
    
    if indicators.sma_50 and current_price and current_price > indicators.sma_50:
        score += 25
        explanations.append("Above 50-day SMA")
    
    # Positive price momentum
    if indicators.price_change_20d and indicators.price_change_20d > 5:
        score += 20
        explanations.append(f"+{indicators.price_change_20d:.1f}% in 20 days")
    
    # Moving average alignment
    if (indicators.sma_20 and indicators.sma_50 and 
        indicators.sma_20 > indicators.sma_50):
        score += 15
        explanations.append("Bullish MA alignment")
    
    return score, explanations

def analyze_momentum(indicators):
    """Analyze momentum indicators"""
    score = 0
    explanations = []
    
    # RSI analysis
    if indicators.rsi:
        if 30 <= indicators.rsi <= 70:
            score += 20
            explanations.append(f"RSI {indicators.rsi:.0f} (neutral)")
        elif 70 < indicators.rsi <= 80:
            score += 15
            explanations.append(f"RSI {indicators.rsi:.0f} (strong)")
    
    # MACD analysis
    if (indicators.macd and indicators.macd_signal and 
        indicators.macd > indicators.macd_signal):
        score += 25
        explanations.append("MACD bullish crossover")
    
    # Short-term momentum
    if indicators.price_change_5d and indicators.price_change_5d > 3:
        score += 15
        explanations.append(f"+{indicators.price_change_5d:.1f}% in 5 days")
    
    return score, explanations

def analyze_volume(indicators):
    """Analyze volume indicators"""
    score = 0
    explanations = []
    
    # Volume spike
    if indicators.volume_ratio and indicators.volume_ratio > 2.0:
        score += 30
        explanations.append(f"Volume {indicators.volume_ratio:.1f}x average")
    elif indicators.volume_ratio and indicators.volume_ratio > 1.5:
        score += 15
        explanations.append(f"Volume {indicators.volume_ratio:.1f}x average")
    
    return score, explanations

def analyze_volatility(indicators):
    """Analyze volatility indicators"""
    score = 0
    explanations = []
    
    # Bollinger Band position (near upper band suggests strength)
    if (indicators.bollinger_upper and indicators.bollinger_lower and 
        indicators.bollinger_middle):
        # Would need current price to calculate position
        pass
    
    # ATR expansion (could indicate breakout potential)
    # This would require historical ATR comparison
    
    return score, explanations

def generate_alerts():
    """Generate alerts from recent scan hits"""
    logger.info("Starting alert generation...")
    
    try:
        # Get recent high-scoring scan hits from the last hour
        from datetime import timedelta
        recent_time = datetime.utcnow() - timedelta(hours=1)
        
        recent_hits = db.session.query(ScanHit).join(ScanRun).filter(
            ScanRun.completed_at >= recent_time,
            ScanHit.score >= 70  # Only high-scoring hits
        ).all()
        
        alerts_created = 0
        
        for hit in recent_hits:
            # Check if alert already exists for this hit
            existing_alert = Alert.query.filter_by(scan_hit_id=hit.id).first()
            if existing_alert:
                continue
            
            # Create alert for scan definition owner
            scan_run = db.session.query(ScanRun).filter_by(id=hit.scan_run_id).first()
            scan_definition = db.session.query(ScanDefinition).filter_by(id=scan_run.scan_definition_id).first()
            
            alert = Alert(
                user_id=scan_definition.user_id,
                symbol_id=hit.symbol_id,
                scan_hit_id=hit.id,
                title=f"Scan Alert: {hit.symbol.ticker}",
                message=hit.explanation,
                alert_type='scan_hit',
                severity='high' if hit.score >= 85 else 'medium'
            )
            
            db.session.add(alert)
            alerts_created += 1
        
        db.session.commit()
        logger.info(f"Generated {alerts_created} alerts from recent scan hits")
        
    except Exception as e:
        logger.error(f"Error generating alerts: {e}")
        db.session.rollback()
