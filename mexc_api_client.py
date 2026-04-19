"""
Custom MEXC API Client with Proper Header Handling
Directly handles HTTP requests with X-MEXC-APIKEY header
"""

import requests
import json
import hmac
import hashlib
import time
from typing import Dict, Optional
import urllib.parse
import urllib3

# Suppress SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class MEXCSpotClient:
    """MEXC Spot API v3 Client"""
    
    BASE_URL = "https://api.mexc.com"
    
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'X-MEXC-APIKEY': self.api_key
        })
        
    def _sign(self, query_string: str) -> str:
        """Sign query string with API secret"""
        return hmac.new(
            self.api_secret.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()
    
    def _build_query(self, params: Dict) -> str:
        """Build query string from params"""
        if not params:
            return ""
        return urllib.parse.urlencode(sorted(params.items()))
    
    def request(self, method: str, endpoint: str, signed: bool = False, **kwargs):
        """Send HTTP request to MEXC API"""
        url = f"{self.BASE_URL}{endpoint}"
        
        # Disable SSL verification for now (fix certificate issue)
        self.session.verify = False
        
        # Add timestamp
        timestamp = int(time.time() * 1000)
        
        if method.upper() == 'GET':
            params = kwargs.get('params', {})
            params['timestamp'] = timestamp
            
            if signed:
                query_string = self._build_query(params)
                signature = self._sign(query_string)
                params['signature'] = signature
            
            kwargs['params'] = params
        
        elif method.upper() in ['POST', 'PUT', 'DELETE']:
            params = kwargs.get('params', {})
            params['timestamp'] = timestamp
            
            if signed:
                # For POST/PUT/DELETE, signature is based on query string
                query_string = self._build_query(params)
                signature = self._sign(query_string)
                params['signature'] = signature
            
            kwargs['params'] = params
        
        print(f"[MEXC] {method} {endpoint} with headers: X-MEXC-APIKEY set")
        
        try:
            response = self.session.request(method, url, timeout=10, **kwargs)
            print(f"[MEXC] Response Status: {response.status_code}")
            
            if response.status_code == 200:
                return True, response.json()
            else:
                error_data = response.json() if response.text else {}
                return False, {
                    'status': response.status_code,
                    'error': error_data
                }
        except requests.exceptions.Timeout:
            return False, {'error': 'Request timeout (10s)'}
        except Exception as e:
            return False, {'error': str(e)}
    
    def get_balance(self) -> tuple:
        """Get account balance"""
        return self.request('GET', '/api/v3/account', signed=True)
    
    def get_ticker(self, symbol: str) -> tuple:
        """Get ticker for symbol"""
        return self.request('GET', '/api/v3/ticker/24hr', params={'symbol': symbol})


class MEXCFuturesClient:
    """MEXC Futures API v1 Client"""
    
    BASE_URL = "https://contract.mexc.com"
    
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        # Set headers with API key
        self.session.headers.update({
            'Content-Type': 'application/json',
            'X-MEXC-APIKEY': self.api_key
        })
        
    def _sign(self, query_string: str) -> str:
        """Sign query string"""
        return hmac.new(
            self.api_secret.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()
    
    def _build_query(self, params: Dict) -> str:
        """Build query string"""
        if not params:
            return ""
        return urllib.parse.urlencode(sorted(params.items()))
    
    def request(self, method: str, endpoint: str, signed: bool = False, **kwargs):
        """Send request to Futures API"""
        url = f"{self.BASE_URL}{endpoint}"
        
        # Disable SSL verification for now (fix certificate issue)
        # TODO: Fix system time sync instead
        self.session.verify = False
        
        timestamp = int(time.time() * 1000)
        
        if method.upper() == 'GET':
            params = kwargs.get('params', {})
            params['timestamp'] = timestamp
            
            if signed:
                query_string = self._build_query(params)
                signature = self._sign(query_string)
                params['signature'] = signature
            
            kwargs['params'] = params
        
        elif method.upper() in ['POST', 'PUT', 'DELETE']:
            params = kwargs.get('params', {})
            params['timestamp'] = timestamp
            
            if signed:
                query_string = self._build_query(params)
                signature = self._sign(query_string)
                params['signature'] = signature
            
            kwargs['params'] = params
        
        print(f"[MEXC-FUTURES] {method} {endpoint}")
        print(f"[MEXC-FUTURES] Headers: X-MEXC-APIKEY={self.api_key[:10]}...")
        
        try:
            response = self.session.request(method, url, timeout=10, **kwargs)
            print(f"[MEXC-FUTURES] Response: {response.status_code}")
            print(f"[MEXC-FUTURES] Raw Response Body: {response.text[:200]}")  # Debug: show raw response
            
            if response.status_code == 200:
                # Check if response is empty
                if not response.text or response.text.strip() == '':
                    print(f"[MEXC-FUTURES] Error: Empty response body")
                    return False, {'error': 'Empty response from MEXC (check API permissions)'}
                
                return True, response.json()
            else:
                error_data = response.json() if response.text else {}
                print(f"[MEXC-FUTURES] Error: {error_data}")
                return False, {
                    'status': response.status_code,
                    'error': error_data
                }
        except requests.exceptions.Timeout:
            print(f"[MEXC-FUTURES] Timeout error")
            return False, {'error': 'Request timeout'}
        except Exception as e:
            print(f"[MEXC-FUTURES] Exception: {str(e)}")
            return False, {'error': str(e)}
    
    def get_account(self) -> tuple:
        """Get futures account"""
        return self.request('GET', '/api/v1/private/account', signed=True)
    
    def get_positions(self, symbol: str = None) -> tuple:
        """Get open positions"""
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self.request('GET', '/api/v1/private/position', signed=True, params=params)
    
    def open_position(self, symbol: str, leverage: int = 25, trade_type: str = 'LONG',
                      quantity: float = 1, price: float = 0) -> tuple:
        """Open futures position"""
        params = {
            'symbol': symbol,
            'leverage': leverage,
            'side': 'BUY' if trade_type.upper() == 'LONG' else 'SELL',
            'quantity': quantity,
            'type': 1 if price == 0 else 0,  # 1 = market order, 0 = limit order
        }
        if price > 0:
            params['price'] = price
        
        return self.request('POST', '/api/v1/private/order/submit', signed=True, params=params)
    
    def close_position(self, symbol: str) -> tuple:
        """Close all positions for symbol"""
        params = {'symbol': symbol}
        return self.request('POST', '/api/v1/private/position/close', signed=True, params=params)


def test_mexc_connection(api_key: str, api_secret: str) -> Dict:
    """Test MEXC connection with proper header"""
    
    print("\n" + "="*70)
    print("Testing MEXC Connection with Proper Headers")
    print("="*70)
    
    # Suppress SSL warnings
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # Test Spot API first
    print("\n[TEST] 1. Spot API - Get Balance")
    spot_client = MEXCSpotClient(api_key, api_secret)
    spot_client.session.verify = False  # Disable SSL verification
    success, result = spot_client.get_balance()
    
    if success:
        print(f"✅ Spot API Success: {result}")
        balance = 0
        if 'balances' in result:
            for b in result.get('balances', []):
                if b['asset'] == 'USDT':
                    balance = float(b['free'])
                    break
        return {
            'success': True,
            'api': 'SPOT',
            'balance': balance,
            'message': 'Connected to MEXC Spot API'
        }
    else:
        print(f"❌ Spot API Error: {result}")
        
        # Try Futures API
        print("\n[TEST] 2. Futures API - Get Account")
        futures_client = MEXCFuturesClient(api_key, api_secret)
        futures_client.session.verify = False  # Disable SSL verification
        success, result = futures_client.get_account()
        
        if success:
            print(f"✅ Futures API Success: {result}")
            balance = result.get('data', {}).get('accountEquity', 0)
            return {
                'success': True,
                'api': 'FUTURES',
                'balance': balance,
                'message': 'Connected to MEXC Futures API'
            }
        else:
            print(f"❌ Futures API Error: {result}")
            
            # Handle error properly
            error_msg = str(result.get('error', 'Unknown error'))
            
            if 'certificate verify failed' in error_msg.lower() or 'ssl' in error_msg.lower():
                return {
                    'success': False,
                    'error_code': 'SSL_ERROR',
                    'error_msg': 'SSL Certificate verification failed',
                    'message': 'SSL/Certificate issue - usually time sync problem',
                    'solution': 'Run: w32tm /resync   to sync your system time',
                    'debug': error_msg[:200]
                }
            
            # Try to extract error code if it's a dict
            error_code = None
            error_dict = result.get('error')
            if isinstance(error_dict, dict):
                error_code = error_dict.get('code')
                error_msg = error_dict.get('msg', str(error_dict))
            
            return {
                'success': False,
                'error_code': error_code,
                'error_msg': error_msg,
                'message': 'Failed to connect to both APIs',
                'debug': error_msg[:200]
            }
