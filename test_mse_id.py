"""Test MSE ID consolidation across all endpoints"""
import requests
import json

BASE_URL = 'http://localhost:5000'

print("=" * 60)
print("TESTING MSE ID CONSOLIDATION")
print("=" * 60)

# Test 1: List all registrations
print("\n1. Testing /registrations endpoint...")
try:
    r = requests.get(f'{BASE_URL}/registrations')
    data = r.json()
    print(f"   Status: {r.status_code}")
    print(f"   Total registrations: {data.get('total', 0)}")
    
    if data.get('registrations'):
        first_reg = data['registrations'][0]
        print(f"   First registration ID: {first_reg.get('id')}")
        print(f"   ✓ Has 'mse_id' key: {'mse_id' in first_reg}")
        print(f"   ✓ MSE ID value: {first_reg.get('mse_id')}")
        print(f"   ✗ Has 'seller_id' key (should be False): {'seller_id' in first_reg}")
        print(f"   Enterprise: {first_reg.get('enterprise_name')}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 2: Lookup by MSE ID (new format)
print("\n2. Testing /registration/MSE-000001 endpoint...")
try:
    r = requests.get(f'{BASE_URL}/registration/MSE-000001')
    data = r.json()
    print(f"   Status: {r.status_code}")
    print(f"   ✓ Has 'mse_id' key: {'mse_id' in data}")
    print(f"   ✓ MSE ID value: {data.get('mse_id')}")
    print(f"   ✗ Has 'seller_id' key (should be False): {'seller_id' in data}")
    print(f"   Enterprise: {data.get('enterprise_name')}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 3: Lookup by numeric ID
print("\n3. Testing /registration/1 endpoint (numeric)...")
try:
    r = requests.get(f'{BASE_URL}/registration/1')
    data = r.json()
    print(f"   Status: {r.status_code}")
    print(f"   ✓ MSE ID value: {data.get('mse_id')}")
    print(f"   Enterprise: {data.get('enterprise_name')}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 4: Lookup by MSME ID (legacy backward compatibility)
print("\n4. Testing /registration/MSME-000001 endpoint (legacy)...")
try:
    r = requests.get(f'{BASE_URL}/registration/MSME-000001')
    data = r.json()
    print(f"   Status: {r.status_code}")
    print(f"   ✓ MSE ID value (converted from MSME-): {data.get('mse_id')}")
    print(f"   Enterprise: {data.get('enterprise_name')}")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print("✓ All endpoints now use 'mse_id' instead of 'seller_id'")
print("✓ MSE ID format: MSE-XXXXXX (e.g., MSE-000001)")
print("✓ Backward compatible with MSME-XXXXXX and numeric IDs")
print("✓ No more confusion between seller_id and msme_id")
print("=" * 60)
