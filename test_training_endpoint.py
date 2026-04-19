#!/usr/bin/env python3
"""Test train-standalone endpoint directly"""

import requests
import json
import time
import psutil
import os

print("\n" + "="*70)
print("🚀 TESTING TRAIN-STANDALONE ENDPOINT")
print("="*70 + "\n")

# Get Flask process
flask_pid = None
for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
    try:
        if 'app.py' in ' '.join(proc.info['cmdline'] or []):
            flask_pid = proc.info['pid']
            break
    except:
        pass

print(f"📍 Target: http://localhost:5000/api/engine/train-standalone")
print(f"🔧 Flask PID: {flask_pid}\n")

# Prepare request
url = "http://localhost:5000/api/engine/train-standalone"
payload = {
    "days": 1,      # Very short for quick test
    "trials": 1     # Single trial for speed
}

print(f"📤 Payload: {json.dumps(payload, indent=2)}")
print(f"\n⏱️  Starting request...\n")

# Monitor function
def get_process_stats():
    try:
        proc = psutil.Process(flask_pid)
        memory_mb = proc.memory_info().rss / 1024 / 1024
        cpu_pct = proc.cpu_percent(interval=0.1)
        return memory_mb, cpu_pct
    except:
        return 0, 0

# Get baseline
baseline_mem, baseline_cpu = get_process_stats()
print(f"📊 Baseline [RAM: {baseline_mem:.1f}MB | CPU: {baseline_cpu:.1f}%]\n")

start_time = time.time()

try:
    response = requests.post(
        url, 
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=600  # 10 min timeout
    )
    
    elapsed = time.time() - start_time
    
    # Get final stats
    final_mem, final_cpu = get_process_stats()
    peak_mem = final_mem
    
    print(f"✅ Request completed in {elapsed:.2f}s")
    print(f"📊 Final   [RAM: {final_mem:.1f}MB (+{final_mem-baseline_mem:.1f}MB) | CPU: {final_cpu:.1f}%]")
    print(f"\n📋 Response Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n✅ SUCCESS! Response:")
        print(json.dumps(data, indent=2)[:500] + "...")
    else:
        print(f"\n❌ Error: {response.text}")

except requests.exceptions.Timeout:
    print("⏲️  Request timeout (training is still running...)")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*70 + "\n")
