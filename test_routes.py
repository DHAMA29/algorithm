#!/usr/bin/env python3
"""Test if train-standalone route is registered"""

import sys
sys.path.insert(0, '.')

try:
    from app import app
    
    print("\n" + "="*60)
    print("✅ FLASK ROUTES CHECK")
    print("="*60 + "\n")
    
    # Get all routes
    routes = [str(rule).split(' ')[0] for rule in app.url_map.iter_rules()]
    
    # Filter engine routes
    engine_routes = sorted([r for r in routes if 'engine' in r])
    
    print(f"📊 Total routes: {len(routes)}")
    print(f"\n🧠 Engine routes ({len(engine_routes)}):")
    for route in engine_routes:
        status = "✅" if route else "❌"
        print(f"  {status} {route}")
    
    # Check specific route
    target = '/api/engine/train-standalone'
    if target in routes:
        print(f"\n✅ {target} ROUTE EXISTS!")
    else:
        print(f"\n❌ {target} ROUTE NOT FOUND!")
        print("\nAvailable POST routes:")
        for rule in app.url_map.iter_rules():
            if 'POST' in str(rule) and 'engine' in str(rule):
                print(f"  - {rule}")

except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
