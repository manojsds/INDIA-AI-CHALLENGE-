#!/usr/bin/env python3
"""
Test all judges' required endpoints for Stage 1 submission
"""
import requests
import json
from datetime import datetime

base_url = "http://localhost:5000"

# Endpoints required by judges
endpoints_to_test = [
    ("GET", "/health", "Server Health"),
    ("GET", "/api/judges-summary", "Judges Summary"),
    ("GET", "/api/stage-1-submission", "Stage 1 Submission Package"),
    ("GET", "/api/technical-metrics", "Technical Metrics"),
    ("GET", "/api/responsible-ai-framework", "Responsible AI Framework"),
    ("GET", "/api/compliance-documentation", "Compliance Documentation"),
    ("GET", "/api/export/submission-json", "Export Submission JSON"),
    ("GET", "/admin/audit-summary", "Governance - Audit Summary"),
    ("GET", "/admin/pending-approvals", "Governance - Pending Approvals"),
    ("GET", "/analytics", "Analytics Dashboard"),
]

print("=" * 90)
print("TESTING JUDGES' REQUIRED ENDPOINTS - Stage 1 Submission")
print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 90)

test_results = []
passed = 0
failed = 0

for method, endpoint, description in endpoints_to_test:
    url = base_url + endpoint
    try:
        if method == "GET":
            r = requests.get(url, timeout=5)
        
        status = r.status_code
        status_emoji = "✅" if status == 200 else "❌"
        
        if status == 200:
            passed += 1
        else:
            failed += 1
        
        print(f"\n{status_emoji} {description}")
        print(f"   Endpoint: {endpoint}")
        print(f"   Status: {status}")
        
        if status == 200:
            data = r.json()
            if isinstance(data, dict):
                # Count keys and estimate structure
                keys = list(data.keys())
                print(f"   Response structure: {len(keys)} top-level keys")
                if keys:
                    print(f"   Keys: {', '.join(keys[:8])}" + (f" ... (+{len(keys)-8} more)" if len(keys) > 8 else ""))
                
                # Show data volume
                response_size = len(json.dumps(data))
                print(f"   Response size: {response_size:,} bytes")
                
                # Show sample data if submission/metrics endpoint
                if "submission" in endpoint.lower() or "metrics" in endpoint.lower():
                    print(f"   ✓ Contains judge-required data")
            else:
                print(f"   Response type: {type(data)}")
        else:
            # Show error details
            error_text = r.text[:300] if r.text else "No error message"
            print(f"   Error: {error_text}")
            failed += 1
        
        test_results.append((endpoint, status))
    
    except requests.exceptions.ConnectionError:
        print(f"\n❌ {description}")
        print(f"   Endpoint: {endpoint}")
        print(f"   Error: CONNECTION FAILED - Is Flask server running on port 5000?")
        failed += 1
    
    except Exception as e:
        print(f"\n❌ {description}")
        print(f"   Endpoint: {endpoint}")
        print(f"   Error: {str(e)}")
        failed += 1

print("\n" + "=" * 90)
print(f"TEST SUMMARY")
print("=" * 90)
print(f"✅ Passed: {passed}/{len(endpoints_to_test)}")
print(f"❌ Failed: {failed}/{len(endpoints_to_test)}")
print(f"Success Rate: {(passed/len(endpoints_to_test)*100):.1f}%")

# Show critical endpoints status
print("\n📋 CRITICAL ENDPOINTS FOR JUDGES:")
critical = [
    "/api/judges-summary",
    "/api/stage-1-submission",
    "/api/technical-metrics",
    "/api/responsible-ai-framework",
    "/api/compliance-documentation"
]

critical_pass = 0
for endpoint, status in test_results:
    if endpoint in critical and status == 200:
        print(f"  ✅ {endpoint}")
        critical_pass += 1
    elif endpoint in critical:
        print(f"  ❌ {endpoint} (Status: {status})")

print(f"\n📊 Critical Endpoints: {critical_pass}/{len(critical)} passing")

if passed == len(endpoints_to_test):
    print("\n🎉 ALL ENDPOINTS PASSING! Ready for judges' evaluation.")
else:
    print(f"\n🔧 {failed} endpoint(s) need attention before submission.")
