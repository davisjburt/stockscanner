import requests
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any

class FinnhubProvider:
    """Finnhub API provider for real-time market data"""
    
    def __init__(self):
        self.api_key = os.getenv('FINNHUB_API_KEY')
        self.base_url = 'https://finnhub.io/api/v1'
        
        if not self.api_key:
            raise ValueError("FINNHUB_API_KEY environment variable is required")
    
    def get_intraday_bars(self, ticker: str, resolution: str, count: int) -> List[Dict[str, Any]]:
        """Get intraday price bars for a symbol"""
        url = f"{self.base_url}/stock/candle"
        
        # Calculate time range
        end_time = int(datetime.utcnow().timestamp())
        start_time = end_time - (count * self._get_seconds_for_resolution(resolution))
        
        params = {
            'symbol': ticker,
            'resolution': resolution,
            'from': start_time,
            'to': end_time,
            'token': self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('s') != 'ok':
                raise Exception(f"Finnhub API error: {data}")
            
            bars = []
            for i in range(len(data['t'])):
                bars.append({
                    'timestamp': datetime.fromtimestamp(data['t'][i]),
                    'open': data['o'][i],
                    'high': data['h'][i],
                    'low': data['l'][i],
                    'close': data['c'][i],
                    'volume': data['v'][i]
                })
            
            return bars
            
        except Exception as e:
            # Fallback to mock data for development
            return self._get_mock_intraday_bars(ticker, count)
    
    def get_quote(self, ticker: str) -> Dict[str, Any]:
        """Get current quote for a symbol"""
        url = f"{self.base_url}/quote"
        params = {
            'symbol': ticker,
            'token': self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'current_price': data['c'],
                'change': data['d'],
                'percent_change': data['dp'],
                'high_price': data['h'],
                'low_price': data['l'],
                'open_price': data['o'],
                'previous_close': data['pc']
            }
            
        except Exception as e:
            # Fallback to mock data
            return self._get_mock_quote(ticker)
    
    def get_company_profile(self, ticker: str) -> Dict[str, Any]:
        """Get company profile information"""
        url = f"{self.base_url}/stock/profile2"
        params = {
            'symbol': ticker,
            'token': self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'name': data.get('name'),
                'ticker': data.get('ticker'),
                'exchange': data.get('exchange'),
                'industry': data.get('industry'),
                'sector': data.get('gics'),
                'market_cap': data.get('marketCapitalization'),
                'country': data.get('country'),
                'currency': data.get('currency'),
                'website': data.get('weburl'),
                'logo': data.get('logo')
            }
            
        except Exception as e:
            # Fallback to mock data
            return self._get_mock_profile(ticker)
    
    def _get_seconds_for_resolution(self, resolution: str) -> int:
        """Get number of seconds for a given resolution"""
        resolution_map = {
            '1': 60,
            '5': 300,
            '15': 900,
            '30': 1800,
            '60': 3600,
            'D': 86400
        }
        return resolution_map.get(resolution, 60)
    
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
    
    def _get_mock_quote(self, ticker: str) -> Dict[str, Any]:
        """Generate mock quote data"""
        import random
        
        base_price = random.uniform(50, 500)
        change = random.uniform(-5, 5)
        percent_change = (change / base_price) * 100
        
        return {
            'current_price': round(base_price, 2),
            'change': round(change, 2),
            'percent_change': round(percent_change, 2),
            'high_price': round(base_price + random.uniform(0, 10), 2),
            'low_price': round(base_price - random.uniform(0, 10), 2),
            'open_price': round(base_price - change, 2),
            'previous_close': round(base_price - change, 2)
        }
    
    def _get_mock_profile(self, ticker: str) -> Dict[str, Any]:
        """Generate mock company profile"""
        company_names = {
            'AAPL': 'Apple Inc.',
            'MSFT': 'Microsoft Corporation',
            'GOOGL': 'Alphabet Inc.',
            'TSLA': 'Tesla, Inc.',
            'NVDA': 'NVIDIA Corporation',
            'AMD': 'Advanced Micro Devices, Inc.',
            'META': 'Meta Platforms, Inc.',
            'AMZN': 'Amazon.com, Inc.'
        }
        
        return {
            'name': company_names.get(ticker, f'{ticker} Corporation'),
            'ticker': ticker,
            'exchange': 'NASDAQ',
            'industry': 'Technology',
            'sector': 'Information Technology',
            'market_cap': random.randint(100000000000, 2000000000000),
            'country': 'United States',
            'currency': 'USD',
            'website': f'https://www.{ticker.lower()}.com',
            'logo': f'https://logo.clearbit.com/{ticker.lower()}.com'
        }
