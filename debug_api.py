#!/usr/bin/env python
"""Detailed debug for Spot and Futures API"""

import sys
sys.path.insert(0, '.')

if len(sys.argv) < 3:
    print("Usage: python debug_api.py <api_key> <api_secret>")
    sys.exit(1)

api_key = sys.argv[1]
api_secret = sys.argv[2]

import requests
import time
import hmac
import hashlib
import urllib.parse

import urllib3
urllib3.disable_warnings()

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

session = requests.Session()
session.verify = False
session.headers.update({
    'Content-Type': 'application/json',
    'X-MEXC-APIKEY': api_key,
    'User-Agent': 'Mozilla/5.0'
})

print("\n" + "="*70)
print("DETAILED API DEBUG")
print("="*70)

# Test Spot API
print("\n🔍 TEST 1: SPOT API (/api/v3/account)")
print("-"*70)

try:
    url = "https://api.mexc.com/api/v3/account"
    timestamp = int(time.time() * 1000)
    params = {'timestamp': timestamp}
    query_string = build_query(params)
    signature = sign(query_string)
    params['signature'] = signature
    
    print(f"📌 URL: {url}")
    print(f"📌 Method: GET")
    print(f"📌 Headers: X-MEXC-APIKEY set, Content-Type: application/json")
    print(f"📌 Timeout: 10 seconds")
    
    response = session.get(url, params=params, timeout=10)
    
    print(f"\n✅ Response Status: {response.status_code}")
    print(f"📊 Content-Length: {len(response.content)} bytes")
    print(f"📊 Response Headers:")
    for key, value in response.headers.items():
        if key.lower() in ['content-type', 'content-length', 'server', 'date']:
            print(f"    {key}: {value}")
    
    print(f"\n📝 Response Body (first 300 chars):")
    print(f"    {response.text[:300] if response.text else '(EMPTY)'}")
    
    # Try parse JSON
    if response.status_code == 200:
        if response.text and response.text.startswith('{'):
            try:
                data = response.json()
                print(f"\n✅ Valid JSON: {data}")
            except Exception as e:
                print(f"\n❌ JSON Parse Error: {e}")
        elif not response.text or response.text.strip() == '':
            print(f"\n⚠️  WARNING: Empty response body even though status 200!")
            print("    This could mean:")
            print("    1. Account has no balance to show")
            print("    2. API response is truncated")
            print("    3. Network issue")
        else:
            print(f"\n❓ Non-JSON response: {response.text[:100]}")
            
except Exception as e:
    print(f"❌ Error: {e}")

# Test Futures API dengan timeout lebih pendek
print("\n\n🔍 TEST 2: FUTURES API (/api/v1/private/account)")
print("-"*70)

try:
    url = "https://contract.mexc.com/api/v1/private/account"
    timestamp = int(time.time() * 1000)
    params = {'timestamp': timestamp}
    query_string = build_query(params)
    signature = sign(query_string)
    params['signature'] = signature
    
    print(f"📌 URL: {url}")
    print(f"📌 Method: GET")
    print(f"📌 Timeout: 5 seconds (short test)")
    
    # Try with shorter timeout
    response = session.get(url, params=params, timeout=5)
    
    print(f"\n✅ Response Status: {response.status_code}")
    print(f"📝 Response (first 300 chars): {response.text[:300]}")
    
except requests.exceptions.Timeout:
    print(f"\n⏱️  TIMEOUT after 5 seconds")
    print("   Trying again with longer timeout (15s)...")
    
    try:
        response = session.get(url, params=params, timeout=15)
        print(f"✅ Response Status: {response.status_code}")
        print(f"📝 Response (first 300 chars): {response.text[:300]}")
    except Exception as e2:
        print(f"❌ Still timeout/error: {e2}")

except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*70)
