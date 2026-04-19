#!/usr/bin/env python3
"""Quick test of multi-pair endpoint"""

import sys
import json
sys.path.insert(0, '.')

# Import app directly
from app import app

print("[TEST] Testing multi-pair endpoint with Flask test client\n")

# Create test client
client = app.test_client()

# Test 1: Health check
print("[1] Testing GET /api/health")
response = client.get('/api/health')
print(f"    Status: {response.status_code}")
if response.status_code == 200:
    print(f"    OK - Server responding\n")
else:
    print(f"    FAIL - {response.text}\n")

# Test 2: Check all POST endpoints
print("[2] Checking all registered POST endpoints:")
for rule in app.url_map.iter_rules():
    if 'POST' in rule.methods and '/api/' in str(rule):
        print(f"    - {rule.rule}")

# Test 3: Multi-pair endpoint
print("\n[3] Testing POST /api/engine/train-multi-pair")
payload = {
    "days": 10,
    "trials": 1,
    "symbols": ["BTCUSDT", "ETHUSDT"]
}

print(f"    Payload: {json.dumps(payload)}")

try:
    response = client.post(
        '/api/engine/train-multi-pair',
        data=json.dumps(payload),
        content_type='application/json'
    )
    
    print(f"    Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.get_json()
        print(f"    SUCCESS!")
        print(f"    - Symbols: {data.get('symbols')}")
        print(f"    - Accuracy: {data.get('model_accuracy')}%")
        print(f"    - AUC: {data.get('model_auc_roc')}%")
    else:
        print(f"    FAILED!")
        print(f"    Response: {response.get_data(as_text=True)[:300]}")
        
except Exception as e:
    print(f"    ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n[DONE]")
