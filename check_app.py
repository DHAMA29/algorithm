#!/usr/bin/env python
import sys
try:
    from app import app
    print("✅ Flask app loaded successfully")
    routes = [str(r) for r in app.url_map.iter_rules() if 'api' in str(r)]
    print(f"\n📍 API Routes ({len(routes)}):")
    for r in sorted(routes)[:15]:
        print(f"   {r}")
    if len(routes) > 15:
        print(f"   ... and {len(routes)-15} more")
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
