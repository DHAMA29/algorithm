#!/usr/bin/env python
"""Test multiple MEXC Futures API endpoints"""

import sys
sys.path.insert(0, '.')

credentials = {
    'key': sys.argv[1] if len(sys.argv) > 1 else '',
    'secret': sys.argv[2] if len(sys.argv) > 2 else ''
}

if not credentials['key']:
    print("Usage: python test_endpoints.py <api_key> <api_secret>")
    sys.exit(1)

import requests
import time
import hmac
import hashlib
import urllib.parse

api_key = credentials['key']
api_secret = credentials['secret']

def sign(query_string: str) -> str:
    return hmac.new(
        api_secret.encode(),
        query_string.encode(),
        hashlib.sha256
    ).hexdigest()

def build_query(params: dict) -> str:
    if not params:
        return ""
    return urllib.parse.urlencode(sorted(params.items()))

# Disable SSL verification
import urllib3
urllib3.disable_warnings()

session = requests.Session()
session.verify = False
session.headers.update({
    'Content-Type': 'application/json',
    'X-MEXC-APIKEY': api_key
})

# Test multiple endpoints
endpoints = [
    ('GET', 'https://contract.mexc.com/api/v1/private/account', True),
    ('GET', 'https://contract.mexc.com/api/v1/account', True),
    ('GET', 'https://contract.mexc.com/fapi/v1/account', True),
    ('GET', 'https://contract.mexc.com/api/v1/private/info', True),
    ('GET', 'https://contract.mexc.com/api/v1/ping', False),  # No signature needed
]

print("\n" + "="*70)
print("Testing Multiple MEXC Futures API Endpoints")
print("="*70 + "\n")

for method, url, needs_signature in endpoints:
    print(f"🔍 Testing: {url}")
    
    try:
        timestamp = int(time.time() * 1000)
        params = {'timestamp': timestamp}
        
        if needs_signature:
            query_string = build_query(params)
            signature = sign(query_string)
            params['signature'] = signature
        
        response = session.request(method, url, params=params, timeout=10)
        
        print(f"   Status: {response.status_code}")
        
        # Show first 300 chars of response
        text = response.text[:300] if response.text else "(empty)"
        print(f"   Response: {text}")
        
        # Check if it's JSON or HTML
        if response.text.startswith('{'):
            print(f"   ✅ JSON Response (Valid!)")
            try:
                data = response.json()
                print(f"   Data: {data}")
            except:
                pass
        elif response.text.startswith('<'):
            print(f"   ❌ HTML Response (Error page)")
        
        print()
        
    except Exception as e:
        print(f"   ❌ Error: {e}\n")

print("="*70)
print("Test completed. If any endpoint returns JSON, that's the correct one!")
print("="*70)
