#!/usr/bin/env python
"""Validate API Key format"""

import sys

if len(sys.argv) < 3:
    print("Usage: python validate_key.py <api_key> <api_secret>")
    sys.exit(1)

api_key = sys.argv[1]
api_secret = sys.argv[2]

print("\n" + "="*70)
print("API Key Validation Check")
print("="*70 + "\n")

# Check API Key format
print(f"📌 API Key:")
print(f"   Value: '{api_key}'")
print(f"   Length: {len(api_key)} characters")
print(f"   Has whitespace: {' ' in api_key or api_key != api_key.strip()}")
print(f"   First 10: {api_key[:10]}")
print(f"   Last 10: {api_key[-10:]}")

# Check Secret format
print(f"\n📌 API Secret:")
print(f"   Value: '{api_secret}'")
print(f"   Length: {len(api_secret)} characters")
print(f"   Has whitespace: {' ' in api_secret or api_secret != api_secret.strip()}")
print(f"   First 10: {api_secret[:10]}")
print(f"   Last 10: {api_secret[-10:]}")

# MEXC API Key format check
print(f"\n✓ MEXC Format Check:")

# MEXC Keys are usually lowercase alphanumeric
if api_key.isalnum() and api_key.islower():
    print(f"   ✅ API Key format valid (alphanumeric lowercase)")
else:
    print(f"   ⚠️  API Key may have invalid characters")

if api_secret.isalnum() and api_secret.islower():
    print(f"   ✅ Secret format valid (alphanumeric lowercase)")
else:
    print(f"   ⚠️  Secret may have invalid characters")

# Length check
if 20 <= len(api_key) <= 50:
    print(f"   ✅ API Key length reasonable")
else:
    print(f"   ⚠️  API Key length unusual: {len(api_key)}")

if 20 <= len(api_secret) <= 50:
    print(f"   ✅ Secret length reasonable")
else:
    print(f"   ⚠️  Secret length unusual: {len(api_secret)}")

print("\n" + "="*70)
print("Tips:")
print("1. Copy API Key dari MEXC - jangan ada spasi sebelum/sesudah")
print("2. Copy Secret - double check tidak ada extra character")
print("3. Kalau masih error, buat API Key baru di MEXC dan copy ulang")
print("="*70 + "\n")
