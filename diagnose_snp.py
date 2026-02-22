"""Diagnose SNP matching issue"""
import requests
import json

BASE_URL = 'http://localhost:5000'

print("\n" + "="*70)
print("SNP MATCHING DIAGNOSTIC")
print("="*70)

# Test 1: Check available SNPs in database
print("\n[1] Checking SNPs in database...")
try:
    r = requests.get(f'{BASE_URL}/snp/list')
    if r.status_code == 200:
        snps = r.json().get('snps', [])
        print(f"  Total SNPs: {len(snps)}")
        for snp in snps:
            print(f"    - {snp['name']}")
            print(f"      Domain: {snp.get('domain_expertise', 'N/A')}")
            print(f"      Category: {snp.get('category_supported', 'N/A')}")
            print(f"      Location: {snp.get('location', 'N/A')}")
except Exception as e:
    print(f"  ✗ Error: {e}")

# Test 2: Test SNP matching via /api/match-snp endpoint
print("\n[2] Testing SNP matching endpoint...")
test_cases = [
    {"product_category": "Spices", "region": "Karnataka"},
    {"product_category": "Textiles", "region": "Tamil Nadu"},
    {"product_category": "Handicrafts", "region": "Uttar Pradesh"},
    {"product_category": "Electronics", "region": "Karnataka"},
]

for test in test_cases:
    try:
        r = requests.post(f'{BASE_URL}/api/match-snp', json=test)
        print(f"  {test['product_category']} + {test['region']}:")
        if r.status_code == 200:
            result = r.json()
            matches = result.get('matches', [])
            print(f"    Matches: {len(matches)}")
            for match in matches:
                print(f"      - {match.get('name', 'Unknown')}")
        else:
            print(f"    Error: {r.status_code} - {r.text[:100]}")
    except Exception as e:
        print(f"    Exception: {e}")

# Test 3: Test product submit & SNP allocation
print("\n[3] Testing product submission & SNP matching...")
try:
    # First get a seller
    sellers_r = requests.get(f'{BASE_URL}/sellers')
    if sellers_r.status_code == 200:
        sellers = sellers_r.json().get('sellers', [])
        if sellers:
            seller = sellers[0]
            seller_code = seller['seller_id']
            print(f"  Using seller: {seller_code}")
            
            # Submit product
            product_data = {
                "seller_code": seller_code,
                "product_name": "Spices",
                "category": "Spices",
                "quantity": 1000,
                "location": "Bangalore",
                "state": "Karnataka"
            }
            
            r = requests.post(f'{BASE_URL}/seller/product', json=product_data)
            print(f"  Submit status: {r.status_code}")
            
            if r.status_code == 201:
                result = r.json()
                snp = result.get('recommended_market', 'No match')
                print(f"  Recommended SNP: {snp}")
                print(f"  Reason: {result.get('reason', 'N/A')}")
                if result.get('score_breakdown'):
                    print(f"  Score breakdown: {json.dumps(result['score_breakdown'], indent=4)}")
            else:
                print(f"  Error: {r.text[:200]}")
except Exception as e:
    print(f"  Exception: {e}")

print("\n" + "="*70)
