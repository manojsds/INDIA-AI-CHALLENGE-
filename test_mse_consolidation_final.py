"""Comprehensive MSE ID consolidation test"""
import requests
import json

BASE_URL = 'http://localhost:5000'

def test_mse_id_consolidation():
    """Test all aspects of MSE ID consolidation"""
    
    print("\n" + "="*70)
    print("MSE ID CONSOLIDATION - COMPREHENSIVE TEST")
    print("="*70)
    
    tests_passed = 0
    tests_failed = 0
    
    # TEST 1: List registrations returns mse_id
    print("\n[TEST 1] List all registrations with correct mse_id format")
    try:
        r = requests.get(f'{BASE_URL}/registrations')
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        
        data = r.json()
        total = data.get('total', 0)
        assert total > 0, "No registrations found"
        
        # Check first registration has mse_id
        first_reg = data['registrations'][0]
        assert 'mse_id' in first_reg, "Missing 'mse_id' key"
        assert first_reg['mse_id'].startswith('MSE-'), f"Invalid format: {first_reg['mse_id']}"
        assert 'seller_id' not in first_reg, "'seller_id' should not exist"
        
        print(f"  ✓ Status: HTTP 200")
        print(f"  ✓ Total registrations: {total}")
        print(f"  ✓ First MSE: {first_reg['mse_id']} ({first_reg.get('enterprise_name')})")
        print(f"  ✓ Format check: {first_reg['mse_id']} matches MSE-XXXXXX")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        tests_failed += 1
    
    # TEST 2: Standard MSE format lookup
    print("\n[TEST 2] Lookup by standard MSE format (MSE-000001)")
    try:
        r = requests.get(f'{BASE_URL}/registration/MSE-000001')
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        
        data = r.json()
        assert 'mse_id' in data, "Missing 'mse_id' key"
        assert data['mse_id'] == 'MSE-000001', f"Expected MSE-000001, got {data['mse_id']}"
        assert 'seller_id' not in data, "'seller_id' should not exist"
        
        print(f"  ✓ Status: HTTP 200")
        print(f"  ✓ MSE ID: {data['mse_id']}")
        print(f"  ✓ Enterprise: {data.get('enterprise_name')}")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        tests_failed += 1
    
    # TEST 3: Numeric ID lookup (backward compatibility)
    print("\n[TEST 3] Lookup by numeric ID (1) returns MSE format")
    try:
        r = requests.get(f'{BASE_URL}/registration/1')
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        
        data = r.json()
        assert 'mse_id' in data, "Missing 'mse_id' key"
        assert data['mse_id'] == 'MSE-000001', f"Expected MSE-000001, got {data['mse_id']}"
        
        print(f"  ✓ Status: HTTP 200")
        print(f"  ✓ Numeric ID 1 → MSE format: {data['mse_id']}")
        print(f"  ✓ Enterprise: {data.get('enterprise_name')}")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        tests_failed += 1
    
    # TEST 4: Legacy MSME format backward compatibility
    print("\n[TEST 4] Legacy MSME format (MSME-000001) auto-converts to MSE")
    try:
        r = requests.get(f'{BASE_URL}/registration/MSME-000001')
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        
        data = r.json()
        assert 'mse_id' in data, "Missing 'mse_id' key"
        assert data['mse_id'] == 'MSE-000001', f"Expected MSE-000001, got {data['mse_id']}"
        
        print(f"  ✓ Status: HTTP 200")
        print(f"  ✓ Legacy format MSME-000001 auto-converted")
        print(f"  ✓ Returns: {data['mse_id']}")
        print(f"  ✓ Enterprise: {data.get('enterprise_name')}")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        tests_failed += 1
    
    # TEST 5: All MSEs have consistent format
    print("\n[TEST 5] Consistency: All 15 MSEs use MSE-XXXXXX format")
    try:
        r = requests.get(f'{BASE_URL}/registrations')
        data = r.json()
        registrations = data.get('registrations', [])
        
        mse_ids = [reg['mse_id'] for reg in registrations]
        
        # Check all are in correct format
        for mse_id in mse_ids:
            assert mse_id.startswith('MSE-'), f"Invalid format: {mse_id}"
            assert len(mse_id) == 10, f"Invalid length: {mse_id} (should be 10)"
            numeric_part = mse_id[4:]
            assert numeric_part.isdigit(), f"Invalid numeric part: {numeric_part}"
        
        print(f"  ✓ Found {len(mse_ids)} registrations")
        print(f"  ✓ Range: {mse_ids[-1]} to {mse_ids[0]}")
        print(f"  ✓ All use MSE-XXXXXX format")
        print(f"  ✓ Sample IDs: {mse_ids[:3]}")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        tests_failed += 1
    
    # TEST 6: No seller_id in any response
    print("\n[TEST 6] Safety: Verify 'seller_id' completely removed")
    try:
        r = requests.get(f'{BASE_URL}/registrations')
        data = r.json()
        registrations = data.get('registrations', [])
        
        has_seller_id = any('seller_id' in reg for reg in registrations)
        assert not has_seller_id, "'seller_id' found in responses"
        
        print(f"  ✓ Checked {len(registrations)} registrations")
        print(f"  ✓ No 'seller_id' fields found")
        print(f"  ✓ All use 'mse_id' key")
        tests_passed += 1
    except AssertionError as e:
        print(f"  ✗ FAILED: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        tests_failed += 1
    
    # SUMMARY
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"✓ Tests Passed: {tests_passed}")
    print(f"✗ Tests Failed: {tests_failed}")
    print(f"📊 Success Rate: {tests_passed}/{tests_passed + tests_failed} ({100*tests_passed//(tests_passed + tests_failed)}%)")
    
    if tests_failed == 0:
        print("\n🎉 ALL TESTS PASSED!")
        print("✓ MSE ID consolidation is complete and working correctly")
        print("✓ No more confusing dual terminology (seller_id vs msme_id)")
        print("✓ System is ready for judges evaluation")
    else:
        print(f"\n⚠️ Some tests failed. Review the errors above.")
    
    print("="*70 + "\n")
    
    return tests_failed == 0

if __name__ == '__main__':
    success = test_mse_id_consolidation()
    exit(0 if success else 1)
