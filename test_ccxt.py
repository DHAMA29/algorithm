#!/usr/bin/env python
"""Test dengan CCXT library - simple check"""

import sys
sys.path.insert(0, '.')

if len(sys.argv) < 3:
    print("Usage: python test_ccxt.py <api_key> <api_secret>")
    sys.exit(1)

api_key = sys.argv[1]
api_secret = sys.argv[2]

try:
    import ccxt
    print(f"✅ CCXT installed, version: {ccxt.__version__}\n")
except ImportError:
    print("❌ CCXT not installed. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "ccxt", "-q"])
    import ccxt
    print(f"✅ CCXT installed\n")

import urllib3
urllib3.disable_warnings()

print("="*70)
print("Testing MEXC via CCXT Library")
print("="*70 + "\n")

try:
    # Initialize MEXC client
    exchange = ccxt.mexc({
        'apiKey': api_key,
        'secret': api_secret,
        'enableRateLimit': True,
        'verify': False,  # Disable SSL verification
    })
    
    print("🔍 Test 1: Fetch Markets")
    markets = exchange.load_markets()
    print(f"✅ Markets loaded: {len(markets)} trading pairs")
    
    print("\n🔍 Test 2: Fetch Account Info (Spot)")
    try:
        account = exchange.fetch_balance()
        print(f"✅ Account fetched!")
        print(f"   Accounts: {list(account.keys())}")
        if 'free' in account:
            print(f"   Free balance: {account['free']}")
        if 'USDT' in account:
            print(f"   USDT: {account['USDT']}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n🔍 Test 3: Check Futures Markets")
    try:
        # MEXC futures
        exchange_future = ccxt.mexc({
            'apiKey': api_key,
            'secret': api_secret,
            'enableRateLimit': True,
            'verify': False,
            'options': {'defaultType': 'future'}
        })
        
        future_markets = exchange_future.load_markets()
        print(f"✅ Futures markets loaded: {len(future_markets)} pairs")
    except Exception as e:
        print(f"⚠️  Futures: {e}")
    
    print("\n" + "="*70)
    print("✅ CCXT able to connect!")
    print("="*70 + "\n")
    
except Exception as e:
    print(f"\n❌ CCXT Connection Error:")
    print(f"   {e}\n")
    print("This error from MEXC means:")
    print("1. API Key invalid or not activated in MEXC")
    print("2. API permissions not set correctly")
    print("3. API Key already deleted")
    print("\nSolution: Create NEW API Key in MEXC and ensure:")
    print("- Reading enabled")
    print("- Spot Trading enabled")
    print("- IP whitelist EMPTY (no restrictions)")
