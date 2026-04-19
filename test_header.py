#!/usr/bin/env python
"""
MEXC API Header Test
Test if X-MEXC-APIKEY header is properly sent
"""

import sys
from mexc_api_client import test_mexc_connection

def main():
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*15 + "MEXC API Header Connection Test" + " "*22 + "║")
    print("╚" + "="*68 + "╝")
    
    if len(sys.argv) < 3:
        print("\nUsage:")
        print("  python test_header.py <api_key> <api_secret>\n")
        print("Example:")
        print("  python test_header.py mx_abc123xyz secret_abc123xyz\n")
        
        print("This script tests if X-MEXC-APIKEY header is properly sent to MEXC API.")
        print("\nSteps:")
        print("  1. Tests Spot API first")
        print("  2. If Spot fails, tests Futures API")
        print("  3. Shows exact error if header is missing\n")
        return 1
    
    api_key = sys.argv[1]
    api_secret = sys.argv[2]
    
    print(f"\nAPI Key: {api_key[:10]}...")
    print(f"API Secret: {api_secret[:10]}...")
    
    result = test_mexc_connection(api_key, api_secret)
    
    print("\n" + "="*70)
    print("TEST RESULTS")
    print("="*70)
    
    if result['success']:
        print(f"\n✅ SUCCESS!")
        print(f"   API: {result.get('api')}")
        print(f"   Balance: ${result.get('balance'):.2f}")
        print(f"   Message: {result.get('message')}")
        return 0
    else:
        print(f"\n❌ FAILED!")
        print(f"   Error Code: {result.get('error_code')}")
        print(f"   Error: {result.get('error_msg')}")
        print(f"   Message: {result.get('message')}")
        
        # If error is 400 "api key required"
        if result.get('error_code') == 400 and 'api key required' in str(result.get('error_msg', '')).lower():
            print("\n⚠️  ERROR: API key header not being sent correctly!")
            print("   The X-MEXC-APIKEY header is not reaching MEXC API.")
            print("   This might be due to:")
            print("   1. Network/firewall blocking headers")
            print("   2. Proxy intercepting requests")
            print("   3. Time sync issue (timestamp mismatch)")
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
