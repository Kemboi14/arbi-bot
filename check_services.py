#!/usr/bin/env python3
import requests
import time
import sys

def check_service(url, name, timeout=5):
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            print(f"✅ {name}: RUNNING (status {response.status_code})")
            return True
        else:
            print(f"⚠️  {name}: RESPONDING (status {response.status_code})")
            return True
    except Exception as e:
        print(f"❌ {name}: NOT ACCESSIBLE ({str(e)})")
        return False

print("🔍 Checking Arbitek Bot Services...")
print("=" * 40)

# Wait a moment for services to start
time.sleep(5)

services = [
    ("http://localhost:8000/api/v1/health", "API"),
    ("http://localhost:9090/-/healthy", "Prometheus"),
    ("http://localhost:3000/api/health", "Grafana"),
    ("http://localhost:8000/metrics", "API Metrics"),
]

all_running = True
for url, name in services:
    if not check_service(url, name):
        all_running = False

print("\n" + "=" * 40)
if all_running:
    print("🎉 All core services are running!")
else:
    print("⚠️  Some services are not accessible")

# Check Prometheus targets
print("\n📊 Checking Prometheus scraping configuration...")
try:
    response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
    if response.status_code == 200:
        data = response.json()
        active_targets = data.get('data', {}).get('activeTargets', [])

        arbitek_targets = [t for t in active_targets if t.get('labels', {}).get('job') == 'arbitek-api']
        if arbitek_targets:
            target = arbitek_targets[0]
            health = target.get('health')
            if health == 'up':
                print("✅ Prometheus is successfully scraping the API!")
            else:
                print(f"⚠️  Prometheus target exists but health is: {health}")
        else:
            print("❌ No arbitek-api target found in Prometheus")
            print("💡 You may need to add the scrape target manually in Prometheus UI")
    else:
        print(f"⚠️  Could not access Prometheus targets API (status {response.status_code})")
except Exception as e:
    print(f"❌ Could not check Prometheus targets: {str(e)}")

print("\n📋 Next steps:")
print("1. Visit http://localhost:9090/targets to see scrape targets")
print("2. Visit http://localhost:3000 (admin/admin) for Grafana dashboards")
print("3. Check http://localhost:8000/metrics to see raw metrics")
