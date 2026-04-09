import requests
import os
from datetime import datetime, date, timedelta
from typing import List, Dict, Any

class TiingoProvider:
    """Tiingo API provider for market data"""
    
    def __init__(self):
        self.api_key = os.getenv('TIINGO_API_KEY')
        self.base_url = 'https://api.tiingo.com/tiingo'
        
        if not self.api_key:
            raise ValueError("TIINGO_API_KEY environment variable is required")
    
    def get_symbol_universe(self) -> List[Dict[str, Any]]:
        """Get list of available symbols"""
        url = f"{self.base_url}/daily"
        params = {
            'token': self.api_key,
            'tickers': 'spy,qqq,aapl,msft,goog,tsla,nvda,amd,meta,amzn'  # Sample symbols
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        # Transform response data
        symbols = []
        for ticker, data in response.json().items():
            symbols.append({
                'ticker': ticker.upper(),
                'name': ticker,  # Tiingo doesn't provide names in this endpoint
                'exchange': 'NASDAQ',  # Default
                'sector': 'Technology',  # Default
                'industry': 'Software',  # Default
                'market_cap': None
            })
        
        return symbols
    
    def get_daily_bars(self, ticker: str, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Get daily price bars for a symbol"""
        url = f"{self.base_url}/daily/{ticker}/prices"
        params = {
            'token': self.api_key,
            'startDate': start_date.strftime('%Y-%m-%d'),
            'endDate': end_date.strftime('%Y-%m-%d'),
            'format': 'json'
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        bars = []
        for bar_data in response.json():
            bars.append({
                'timestamp': datetime.strptime(bar_data['date'], '%Y-%m-%dT%H:%M:%S.%fZ'),
                'open': bar_data['open'],
                'high': bar_data['high'],
                'low': bar_data['low'],
                'close': bar_data['close'],
                'volume': bar_data['volume']
            })
        
        return bars
    
    def get_intraday_bars(self, ticker: str, frequency: str, bars: int) -> List[Dict[str, Any]]:
        """Get intraday price bars for a symbol"""
        # Tiingo intraday data requires premium subscription
        # This is a placeholder implementation
        url = f"{self.base_url}/iex/{ticker}"
        params = {
            'token': self.api_key,
            'columns': 'open,high,low,close,volume',
            'resampleFreq': f'{frequency}min'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            bars = []
            for bar_data in response.json()[-bars:]:  # Get last N bars
                bars.append({
                    'timestamp': datetime.strptime(bar_data['date'], '%Y-%m-%dT%H:%M:%S.%fZ'),
                    'open': bar_data['open'],
                    'high': bar_data['high'],
                    'low': bar_data['low'],
                    'close': bar_data['close'],
                    'volume': bar_data['volume']
                })
            
            return bars
            
        except Exception as e:
            # Fallback to mock data for development
            return self._get_mock_intraday_bars(ticker, bars)
    
    def _get_mock_intraday_bars(self, ticker: str, count: int) -> List[Dict[str, Any]]:
        """Generate mock intraday data for development"""
        import random
        
        bars = []
        base_price = 100.0
        current_time = datetime.utcnow().replace(second=0, microsecond=0)
        
        for i in range(count):
            timestamp = current_time - timedelta(minutes=i)
            
            # Generate random price movement
            price_change = random.uniform(-0.5, 0.5)
            base_price += price_change
            
            high = base_price + random.uniform(0, 0.3)
            low = base_price - random.uniform(0, 0.3)
            open_price = low + random.uniform(0, high - low)
            close_price = low + random.uniform(0, high - low)
            volume = random.randint(10000, 100000)
            
            bars.append({
                'timestamp': timestamp,
                'open': round(open_price, 2),
                'high': round(high, 2),
                'low': round(low, 2),
                'close': round(close_price, 2),
                'volume': volume
            })
        
        return list(reversed(bars))
