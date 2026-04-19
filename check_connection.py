#!/usr/bin/env python
"""
MEXC Connection Tester
Tests connection to MEXC with detailed error reporting
"""

import sys
import json
import requests
from error_handler import parse_mexc_error, print_error_details

BASE_URL = "http://localhost:5000"

def test_health():
    """Test backend health"""
    print("\n" + "="*70)
    print("1️⃣  Testing Backend Health")
    print("="*70)
    
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        print(f"✅ Backend responding: {response.status_code}")
        print(f"   Data: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Backend not responding: {str(e)}")
        print("\n   Solution: Make sure to run 'python app.py' in terminal first")
        return False

def test_connection(api_key="TEST_KEY", api_secret="TEST_SECRET"):
    """Test MEXC connection"""
    print("\n" + "="*70)
    print("2️⃣  Testing MEXC Connection")
    print("="*70)
    print(f"Using API Key: {api_key[:15]}...")
    print(f"Using API Secret: {api_secret[:10]}...")
    
    try:
        payload = {
            "api_key": api_key,
            "api_secret": api_secret,
            "passphrase": ""
        }
        
        response = requests.post(
            f"{BASE_URL}/api/connect",
            json=payload,
            timeout=15
        )
        
        print(f"\n📊 Response Status: {response.status_code}")
        result = response.json()
        print(f"📊 Response Body:")
        print(json.dumps(result, indent=2))
        
        if response.status_code == 200:
            print("\n✅ CONNECTION SUCCESSFUL!")
            print(f"   Account Info: {result.get('account')}")
            return True
        else:
            print(f"\n❌ CONNECTION FAILED")
            error_msg = result.get('error', 'Unknown error')
            print(f"   Error: {error_msg}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout (15 seconds)")
        print("   Solution: Check internet connection or MEXC server status")
        return False
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        print_error_details(str(e))
        return False

def test_cors_preflight():
    """Test CORS preflight"""
    print("\n" + "="*70)
    print("3️⃣  Testing CORS Preflight")
    print("="*70)
    
    try:
        response = requests.options(
            f"{BASE_URL}/api/connect",
            timeout=5
        )
        print(f"✅ Preflight Response: {response.status_code}")
        print(f"   Headers: {dict(response.headers)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Preflight failed: {str(e)}")
        return False

def run_all_tests():
    """Run all connection tests"""
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*15 + "MEXC Trading Bot Connection Tester" + " "*19 + "║")
    print("╚" + "="*68 + "╝")
    
    print("\n📝 This script tests:")
    print("   1. If backend is running")
    print("   2. CORS preflight headers")
    print("   3. Connection to MEXC with sample credentials")
    print("   4. Error handling")
    
    # Run tests
    health_ok = test_health()
    
    if not health_ok:
        print("\n" + "="*70)
        print("❌ BACKEND NOT RUNNING")
        print("="*70)
        print("\nTo start backend:")
        print("  1. Open terminal/PowerShell")
        print('  2. cd c:\\Users\\DELL\\Documents\\mexc-trading-bot')
        print("  3. python app.py")
        print("\nThen run this test again.")
        return False
    
    cors_ok = test_cors_preflight()
    
    # Test with fake credentials (will fail authentication but tests connection)
    print("\n" + "="*70)
    print("Testing with FAKE credentials (expected to fail)")
    print("="*70)
    test_connection("mx_fake_key_12345", "fake_secret_abcdefgh")
    
    # Test with user's real credentials
    print("\n" + "="*70)
    print("4️⃣  Ready to Test with Real Credentials")
    print("="*70)
    print("\nTo test with your real MEXC credentials:")
    print("  1. Get API Key & Secret from: https://www.mexc.com → Account → API Mgmt")
    print("  2. Make sure 'Futures Trading' permission is ✓ ENABLED")
    print("  3. Run this script with your credentials:")
    print('     python check_connection.py "your_api_key" "your_api_secret"')
    
    return cors_ok

if __name__ == '__main__':
    if len(sys.argv) >= 3:
        # User provided credentials
        api_key = sys.argv[1]
        api_secret = sys.argv[2]
        
        print("\n" + "="*70)
        print("Testing Connection with User-Provided Credentials")
        print("="*70)
        print(f"\n⚠️  API Key: {api_key[:15]}...")
        print(f"⚠️  API Secret: {api_secret[:10]}...")
        
        # Quick health check first
        if not test_health():
            sys.exit(1)
        
        # Test connection
        if test_connection(api_key, api_secret):
            print("\n✅ SUCCESS! Bot is connected to MEXC")
            print("\nYou can now:")
            print("  • View account balance")
            print("  • Execute trades")
            print("  • Monitor positions")
        else:
            print("\n❌ Connection failed. Check errors above.")
            sys.exit(1)
    else:
        # Run standard tests
        if not run_all_tests():
            sys.exit(1)

print("\n" + "="*70)
print("✅ Tests Complete!")
print("="*70)
