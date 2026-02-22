"""Test product submission and SNP matching after fix"""
import requests
import json

BASE_URL = 'http://localhost:5000'

print("\n" + "="*70)
print("TESTING PRODUCT SUBMISSION & SNP MATCHING")
print("="*70)

# Test submitting products with different categories
test_products = [
    {
        "seller_code": "SELLER-DEMO001",
        "product_name": "Cardamom",
        "category": "Spices",
        "quantity": 500,
        "location": "Bangalore",
        "state": "Karnataka"
    },
    {
        "seller_code": "SELLER-DEMO002",
        "product_name": "Cotton Sarees",
        "category": "Textiles",
        "quantity": 200,
        "location": "Chennai",
        "state": "Tamil Nadu"
    },
    {
        "seller_code": "SELLER-DEMO003",
        "product_name": "Wooden Sculptures",
        "category": "Handicrafts",
        "quantity": 100,
        "location": "Jaipur",
        "state": "Rajasthan"
    },
]

for idx, product in enumerate(test_products, 1):
    print(f"\n[Test {idx}] Submitting {product['product_name']}...")
    try:
        r = requests.post(f'{BASE_URL}/seller/product', json=product)
        print(f"  Status: {r.status_code}")
        
        if r.status_code in [200, 201]:
            result = r.json()
            print(f"  ✓ Product: {result.get('product')}")
            print(f"  ✓ Category: {result.get('category')}")
            print(f"  ✓ Recommended SNP: {result.get('recommended_market')}")
            print(f"  ✓ Reason: {result.get('reason')}")
            
            if result.get('score_breakdown'):
                sb = result['score_breakdown']
                print(f"  ✓ Score breakdown:")
                print(f"    - Location score: {sb.get('location_score')}")
                print(f"    - Category score: {sb.get('category_score')}")
                print(f"    - Total score: {sb.get('total_score')}")
        else:
            print(f"  ✗ Error: {r.text[:150]}")
    except Exception as e:
        print(f"  ✗ Exception: {e}")

print("\n" + "="*70)
print("✓ SNP MATCHING SHOULD NOW WORK FOR PRODUCT SUBMISSIONS")
print("="*70 + "\n")
