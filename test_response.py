#!/usr/bin/env python
"""Direct test of MEXC Futures API endpoint"""

import sys
sys.path.insert(0, '.')

credentials = {
    'key': sys.argv[1] if len(sys.argv) > 1 else '',
    'secret': sys.argv[2] if len(sys.argv) > 2 else ''
}

if not credentials['key']:
    print("Usage: python test_response.py <api_key> <api_secret>")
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

url = "https://contract.mexc.com/api/v1/private/account"

timestamp = int(time.time() * 1000)
params = {'timestamp': timestamp}
query_string = build_query(params)
signature = sign(query_string)
params['signature'] = signature

print(f"\n🔍 Testing: {url}")
print(f"📦 Params: {params}")
print(f"🔑 Headers: X-MEXC-AP IKEY (set)\n")

try:
    response = session.request('GET', url, params=params, timeout=10)
    
    print(f"✅ Status Code: {response.status_code}")
    print(f"📝 Response Text Length: {len(response.text)} bytes")
    print(f"📝 Response Text (first 500 chars):\n{response.text[:500]}")
    print(f"📝 Response Headers:\n{dict(response.headers)}\n")
    
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"✅ Valid JSON: {data}")
        except Exception as e:
            print(f"❌ JSON Parse Error: {e}")
            
except Exception as e:
    print(f"❌ Request Error: {e}")
