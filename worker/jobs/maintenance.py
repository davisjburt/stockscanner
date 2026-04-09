import logging
from datetime import datetime, timedelta
from backend.app import db
from backend.app.models.market_data import Bar1m, Bar5m
from backend.app.models.indicators import IndicatorSnapshot
from backend.app.models.alert import Alert

logger = logging.getLogger(__name__)

def cleanup_old_intraday_data():
    """Clean up old intraday data to manage storage"""
    logger.info("Starting intraday data cleanup...")
    
    try:
        # Delete 1-minute bars older than 7 days
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        deleted_1m = Bar1m.query.filter(Bar1m.timestamp < cutoff_date).delete()
        
        # Delete 5-minute bars older than 30 days
        cutoff_date_5m = datetime.utcnow() - timedelta(days=30)
        deleted_5m = Bar5m.query.filter(Bar5m.timestamp < cutoff_date_5m).delete()
        
        # Delete indicator snapshots older than 7 days (except 1d timeframe)
        deleted_indicators = IndicatorSnapshot.query.filter(
            IndicatorSnapshot.timestamp < cutoff_date,
            IndicatorSnapshot.timeframe != '1d'
        ).delete()
        
        db.session.commit()
        
        logger.info(f"Cleanup completed: {deleted_1m} 1m bars, {deleted_5m} 5m bars, {deleted_indicators} indicator snapshots deleted")
        
    except Exception as e:
        logger.error(f"Error during cleanup: {e}")
        db.session.rollback()

def backfill_missing_history():
    """Backfill missing historical data for symbols"""
    logger.info("Starting historical data backfill...")
    
    try:
        from backend.app.models.symbol import Symbol
        from backend.app.providers.tiingo import TiingoProvider
        
        provider = TiingoProvider()
        active_symbols = Symbol.query.filter_by(is_active=True).limit(50).all()
        
        for symbol in active_symbols:
            try:
                # Check for missing daily data
                latest_bar = Bar1d.query.filter_by(symbol_id=symbol.id).order_by(Bar1d.timestamp.desc()).first()
                
                if not latest_bar:
                    # No data exists, get last 2 years
                    end_date = datetime.utcnow().date()
                    start_date = end_date - timedelta(days=730)
                    
                    bars = provider.get_daily_bars(symbol.ticker, start_date, end_date)
                    
                    for bar_data in bars:
                        bar = Bar1d(
                            symbol_id=symbol.id,
                            timestamp=bar_data['timestamp'],
                            open=bar_data['open'],
                            high=bar_data['high'],
                            low=bar_data['low'],
                            close=bar_data['close'],
                            volume=bar_data['volume']
                        )
                        db.session.add(bar)
                    
                    logger.info(f"Backfilled 2 years of daily data for {symbol.ticker}")
                
                else:
                    # Check if we're missing recent data
                    days_since_latest = (datetime.utcnow().date() - latest_bar.timestamp.date()).days
                    
                    if days_since_latest > 1:
                        # Fill the gap
                        start_date = latest_bar.timestamp.date() + timedelta(days=1)
                        end_date = datetime.utcnow().date()
                        
                        bars = provider.get_daily_bars(symbol.ticker, start_date, end_date)
                        
                        for bar_data in bars:
                            bar = Bar1d(
                                symbol_id=symbol.id,
                                timestamp=bar_data['timestamp'],
                                open=bar_data['open'],
                                high=bar_data['high'],
                                low=bar_data['low'],
                                close=bar_data['close'],
                                volume=bar_data['volume']
                            )
                            db.session.add(bar)
                        
                        logger.info(f"Backfilled {len(bars)} days of data for {symbol.ticker}")
                
                # Commit periodically to avoid long transactions
                if active_symbols.index(symbol) % 10 == 0:
                    db.session.commit()
                
            except Exception as e:
                logger.error(f"Error backfilling data for {symbol.ticker}: {e}")
                continue
        
        db.session.commit()
        logger.info("Historical data backfill completed")
        
    except Exception as e:
        logger.error(f"Error in historical backfill: {e}")
        db.session.rollback()

def cleanup_old_alerts():
    """Clean up old resolved alerts"""
    logger.info("Starting alert cleanup...")
    
    try:
        # Delete resolved alerts older than 30 days
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        deleted_alerts = Alert.query.filter(
            Alert.is_resolved == True,
            Alert.resolved_at < cutoff_date
        ).delete()
        
        db.session.commit()
        
        logger.info(f"Deleted {deleted_alerts} old resolved alerts")
        
    except Exception as e:
        logger.error(f"Error during alert cleanup: {e}")
        db.session.rollback()
