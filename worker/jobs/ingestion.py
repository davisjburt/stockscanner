import logging
from datetime import datetime, timedelta
from backend.app import db
from backend.app.models.symbol import Symbol
from backend.app.models.market_data import Bar1m, Bar5m, Bar1d
from backend.app.providers.tiingo import TiingoProvider
from backend.app.providers.finnhub import FinnhubProvider

logger = logging.getLogger(__name__)

def ingest_symbol_universe():
    """Refresh the list of available symbols"""
    logger.info("Starting symbol universe ingestion...")
    
    try:
        provider = TiingoProvider()
        symbols = provider.get_symbol_universe()
        
        for symbol_data in symbols:
            symbol = Symbol.query.filter_by(ticker=symbol_data['ticker']).first()
            if not symbol:
                symbol = Symbol(
                    ticker=symbol_data['ticker'],
                    name=symbol_data.get('name'),
                    exchange=symbol_data.get('exchange'),
                    sector=symbol_data.get('sector'),
                    industry=symbol_data.get('industry'),
                    market_cap=symbol_data.get('market_cap'),
                    is_active=True
                )
                db.session.add(symbol)
            else:
                # Update existing symbol
                symbol.name = symbol_data.get('name', symbol.name)
                symbol.exchange = symbol_data.get('exchange', symbol.exchange)
                symbol.sector = symbol_data.get('sector', symbol.sector)
                symbol.industry = symbol_data.get('industry', symbol.industry)
                symbol.market_cap = symbol_data.get('market_cap', symbol.market_cap)
                symbol.updated_at = datetime.utcnow()
        
        db.session.commit()
        logger.info(f"Successfully updated {len(symbols)} symbols")
        
    except Exception as e:
        logger.error(f"Error ingesting symbol universe: {e}")
        db.session.rollback()

def ingest_intraday_bars():
    """Ingest latest intraday bars for active symbols"""
    logger.info("Starting intraday bar ingestion...")
    
    try:
        provider = FinnhubProvider()
        active_symbols = Symbol.query.filter_by(is_active=True).limit(100).all()
        
        for symbol in active_symbols:
            try:
                # Get latest 1-minute bars
                bars = provider.get_intraday_bars(symbol.ticker, '1', 60)  # Last 60 minutes
                
                for bar_data in bars:
                    # Check if bar already exists
                    existing_bar = Bar1m.query.filter_by(
                        symbol_id=symbol.id,
                        timestamp=bar_data['timestamp']
                    ).first()
                    
                    if not existing_bar:
                        bar = Bar1m(
                            symbol_id=symbol.id,
                            timestamp=bar_data['timestamp'],
                            open=bar_data['open'],
                            high=bar_data['high'],
                            low=bar_data['low'],
                            close=bar_data['close'],
                            volume=bar_data['volume']
                        )
                        db.session.add(bar)
                
            except Exception as e:
                logger.error(f"Error ingesting bars for {symbol.ticker}: {e}")
                continue
        
        db.session.commit()
        logger.info(f"Successfully ingested intraday bars for {len(active_symbols)} symbols")
        
    except Exception as e:
        logger.error(f"Error in intraday bar ingestion: {e}")
        db.session.rollback()

def ingest_daily_bars():
    """Ingest daily bars for active symbols"""
    logger.info("Starting daily bar ingestion...")
    
    try:
        provider = TiingoProvider()
        active_symbols = Symbol.query.filter_by(is_active=True).all()
        
        for symbol in active_symbols:
            try:
                # Get daily bars for the last 30 days
                end_date = datetime.utcnow().date()
                start_date = end_date - timedelta(days=30)
                
                bars = provider.get_daily_bars(symbol.ticker, start_date, end_date)
                
                for bar_data in bars:
                    # Check if bar already exists
                    existing_bar = Bar1d.query.filter_by(
                        symbol_id=symbol.id,
                        timestamp=bar_data['timestamp']
                    ).first()
                    
                    if not existing_bar:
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
                
            except Exception as e:
                logger.error(f"Error ingesting daily bars for {symbol.ticker}: {e}")
                continue
        
        db.session.commit()
        logger.info(f"Successfully ingested daily bars for {len(active_symbols)} symbols")
        
    except Exception as e:
        logger.error(f"Error in daily bar ingestion: {e}")
        db.session.rollback()
