import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from backend.app import db
from backend.app.models.symbol import Symbol
from backend.app.models.market_data import Bar1m, Bar5m, Bar1d
from backend.app.models.indicators import IndicatorSnapshot

logger = logging.getLogger(__name__)

def compute_indicator_snapshots():
    """Compute technical indicators for all active symbols"""
    logger.info("Starting indicator computation...")
    
    try:
        active_symbols = Symbol.query.filter_by(is_active=True).limit(100).all()
        
        for symbol in active_symbols:
            try:
                # Compute indicators for different timeframes
                compute_indicators_for_symbol(symbol, '1m')
                compute_indicators_for_symbol(symbol, '5m') 
                compute_indicators_for_symbol(symbol, '1d')
                
            except Exception as e:
                logger.error(f"Error computing indicators for {symbol.ticker}: {e}")
                continue
        
        logger.info(f"Successfully computed indicators for {len(active_symbols)} symbols")
        
    except Exception as e:
        logger.error(f"Error in indicator computation: {e}")

def compute_indicators_for_symbol(symbol, timeframe):
    """Compute indicators for a specific symbol and timeframe"""
    
    # Get the appropriate bar data
    if timeframe == '1m':
        bars = Bar1m.query.filter_by(symbol_id=symbol.id).order_by(Bar1m.timestamp.desc()).limit(300).all()
    elif timeframe == '5m':
        bars = Bar5m.query.filter_by(symbol_id=symbol.id).order_by(Bar5m.timestamp.desc()).limit(300).all()
    else:  # 1d
        bars = Bar1d.query.filter_by(symbol_id=symbol.id).order_by(Bar1d.timestamp.desc()).limit(300).all()
    
    if len(bars) < 20:  # Need at least 20 bars for meaningful indicators
        return
    
    # Convert to DataFrame
    df = pd.DataFrame([{
        'timestamp': bar.timestamp,
        'open': float(bar.open),
        'high': float(bar.high),
        'low': float(bar.low),
        'close': float(bar.close),
        'volume': int(bar.volume)
    } for bar in bars])
    
    df = df.sort_values('timestamp').reset_index(drop=True)
    
    # Calculate indicators
    indicators = calculate_indicators(df)
    
    # Save the latest snapshot
    latest_bar = df.iloc[-1]
    snapshot = IndicatorSnapshot(
        symbol_id=symbol.id,
        timeframe=timeframe,
        timestamp=latest_bar['timestamp'],
        **indicators
    )
    
    # Check if snapshot already exists for this timestamp
    existing = IndicatorSnapshot.query.filter_by(
        symbol_id=symbol.id,
        timeframe=timeframe,
        timestamp=latest_bar['timestamp']
    ).first()
    
    if existing:
        # Update existing snapshot
        for key, value in indicators.items():
            setattr(existing, key, value)
    else:
        db.session.add(snapshot)

def calculate_indicators(df):
    """Calculate technical indicators for a DataFrame of bars"""
    indicators = {}
    
    try:
        # Simple Moving Averages
        if len(df) >= 20:
            indicators['sma_20'] = df['close'].rolling(window=20).iloc[-1]
        if len(df) >= 50:
            indicators['sma_50'] = df['close'].rolling(window=50).iloc[-1]
        if len(df) >= 200:
            indicators['sma_200'] = df['close'].rolling(window=200).iloc[-1]
        
        # Exponential Moving Averages
        if len(df) >= 12:
            indicators['ema_12'] = df['close'].ewm(span=12).iloc[-1]
        if len(df) >= 26:
            indicators['ema_26'] = df['close'].ewm(span=26).iloc[-1]
        
        # RSI (14-period)
        if len(df) >= 14:
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            indicators['rsi'] = 100 - (100 / (1 + rs.iloc[-1]))
        
        # MACD
        if len(df) >= 26:
            ema_12 = df['close'].ewm(span=12).mean()
            ema_26 = df['close'].ewm(span=26).mean()
            macd_line = ema_12 - ema_26
            signal_line = macd_line.ewm(span=9).mean()
            
            indicators['macd'] = macd_line.iloc[-1]
            indicators['macd_signal'] = signal_line.iloc[-1]
            indicators['macd_histogram'] = macd_line.iloc[-1] - signal_line.iloc[-1]
        
        # ATR (Average True Range)
        if len(df) >= 14:
            high_low = df['high'] - df['low']
            high_close = np.abs(df['high'] - df['close'].shift())
            low_close = np.abs(df['low'] - df['close'].shift())
            true_range = np.maximum(high_low, np.maximum(high_close, low_close))
            indicators['atr'] = true_range.rolling(window=14).mean().iloc[-1]
        
        # Bollinger Bands (20-period, 2 standard deviations)
        if len(df) >= 20:
            sma_20 = df['close'].rolling(window=20).mean()
            std_20 = df['close'].rolling(window=20).std()
            
            indicators['bollinger_middle'] = sma_20.iloc[-1]
            indicators['bollinger_upper'] = sma_20.iloc[-1] + (2 * std_20.iloc[-1])
            indicators['bollinger_lower'] = sma_20.iloc[-1] - (2 * std_20.iloc[-1])
        
        # Volume indicators
        if len(df) >= 20:
            indicators['volume_sma'] = df['volume'].rolling(window=20).mean().iloc[-1]
            if indicators['volume_sma'] > 0:
                indicators['volume_ratio'] = df['volume'].iloc[-1] / indicators['volume_sma']
        
        # Price changes
        if len(df) >= 1:
            indicators['price_change_1d'] = ((df['close'].iloc[-1] - df['close'].iloc[-2]) / df['close'].iloc[-2] * 100) if len(df) >= 2 else 0
        if len(df) >= 5:
            indicators['price_change_5d'] = ((df['close'].iloc[-1] - df['close'].iloc[-6]) / df['close'].iloc[-6] * 100)
        if len(df) >= 20:
            indicators['price_change_20d'] = ((df['close'].iloc[-1] - df['close'].iloc[-21]) / df['close'].iloc[-21] * 100)
        
        # Convert NaN values to None
        for key, value in indicators.items():
            if pd.isna(value):
                indicators[key] = None
        
    except Exception as e:
        logger.error(f"Error calculating indicators: {e}")
        return {}
    
    return indicators
