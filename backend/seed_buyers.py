"""
Seed database with 20+ diverse buyers (SNPs) across India
National-level competition quality data
"""
from database import SessionLocal
from models import MarketNetwork
from datetime import datetime

def seed_buyers():
    db = SessionLocal()
    
    # Clear existing buyers
    db.query(MarketNetwork).delete()
    
    buyers = [
        # TEXTILES - Multiple cities
        {
            "snp_code": "SNP-TEX-MUM-001",
            "name": "Mumbai Textile Hub",
            "state": "Maharashtra",
            "location": "Mumbai",
            "category_supported": "Textiles",
            "min_volume": 10000,
            "max_volume": 500000,
            "domain_expertise": "Cotton, Silk, Handloom",
            "available_capacity": 450000,
            "fulfillment_rating": 92.5,
            "operational_capacity": 500000,
            "current_load": 50000,
            "transaction_score": 92.5
        },
        {
            "snp_code": "SNP-TEX-BLR-001",
            "name": "Bangalore Silk Exchange",
            "state": "Karnataka",
            "location": "Bangalore",
            "category_supported": "Textiles",
            "min_volume": 5000,
            "max_volume": 300000,
            "domain_expertise": "Silk Sarees, Cotton Fabrics",
            "available_capacity": 280000,
            "fulfillment_rating": 88.0,
            "operational_capacity": 300000,
            "current_load": 20000,
            "transaction_score": 88.0
        },
        {
            "snp_code": "SNP-TEX-SUR-001",
            "name": "Surat Cotton Exports",
            "state": "Gujarat",
            "location": "Surat",
            "category_supported": "Textiles",
            "min_volume": 20000,
            "max_volume": 800000,
            "domain_expertise": "Cotton, Synthetic Fabrics",
            "available_capacity": 750000,
            "fulfillment_rating": 95.0,
            "operational_capacity": 800000,
            "current_load": 50000,
            "transaction_score": 95.0
        },
        
        # SPICES - Different regions
        {
            "snp_code": "SNP-SPI-KER-001",
            "name": "Kerala Spice Board",
            "state": "Kerala",
            "location": "Kochi",
            "category_supported": "Spices",
            "min_volume": 5000,
            "max_volume": 200000,
            "domain_expertise": "Black Pepper, Cardamom, Turmeric",
            "available_capacity": 180000,
            "fulfillment_rating": 91.0,
            "operational_capacity": 200000,
            "current_load": 20000,
            "transaction_score": 91.0
        },
        {
            "snp_code": "SNP-SPI-DEL-001",
            "name": "Delhi Spice Market",
            "state": "Delhi",
            "location": "Delhi",
            "category_supported": "Spices",
            "min_volume": 3000,
            "max_volume": 150000,
            "domain_expertise": "Cumin, Coriander, Red Chilli",
            "available_capacity": 140000,
            "fulfillment_rating": 87.5,
            "operational_capacity": 150000,
            "current_load": 10000,
            "transaction_score": 87.5
        },
        {
            "snp_code": "SNP-SPI-RAJ-001",
            "name": "Rajasthan Red Chilli Hub",
            "state": "Rajasthan",
            "location": "Jodhpur",
            "category_supported": "Spices",
            "min_volume": 8000,
            "max_volume": 250000,
            "domain_expertise": "Red Chilli, Cumin",
            "available_capacity": 230000,
            "fulfillment_rating": 89.0,
            "operational_capacity": 250000,
            "current_load": 20000,
            "transaction_score": 89.0
        },
        
        # GRAINS - Agricultural states
        {
            "snp_code": "SNP-GRN-PUN-001",
            "name": "Punjab Grains Corporation",
            "state": "Punjab",
            "location": "Ludhiana",
            "category_supported": "Grains",
            "min_volume": 50000,
            "max_volume": 2000000,
            "domain_expertise": "Wheat, Rice, Pulses",
            "available_capacity": 1800000,
            "fulfillment_rating": 93.0,
            "operational_capacity": 2000000,
            "current_load": 200000,
            "transaction_score": 93.0
        },
        {
            "snp_code": "SNP-GRN-HAR-001",
            "name": "Haryana Rice Mill Federation",
            "state": "Haryana",
            "location": "Karnal",
            "category_supported": "Grains",
            "min_volume": 40000,
            "max_volume": 1500000,
            "domain_expertise": "Basmati Rice, Wheat",
            "available_capacity": 1400000,
            "fulfillment_rating": 90.0,
            "operational_capacity": 1500000,
            "current_load": 100000,
            "transaction_score": 90.0
        },
        
        # HANDICRAFTS - Traditional craft centers
        {
            "snp_code": "SNP-HND-JAI-001",
            "name": "Jaipur Handicrafts Emporium",
            "state": "Rajasthan",
            "location": "Jaipur",
            "category_supported": "Handicrafts",
            "min_volume": 2000,
            "max_volume": 100000,
            "domain_expertise": "Blue Pottery, Wooden Crafts, Jewelry",
            "available_capacity": 90000,
            "fulfillment_rating": 86.0,
            "operational_capacity": 100000,
            "current_load": 10000,
            "transaction_score": 86.0
        },
        {
            "snp_code": "SNP-HND-MYS-001",
            "name": "Mysore Sandalwood Arts",
            "state": "Karnataka",
            "location": "Mysore",
            "category_supported": "Handicrafts",
            "min_volume": 1000,
            "max_volume": 50000,
            "domain_expertise": "Sandalwood Crafts, Silk Paintings",
            "available_capacity": 45000,
            "fulfillment_rating": 88.5,
            "operational_capacity": 50000,
            "current_load": 5000,
            "transaction_score": 88.5
        },
        
        # VEGETABLES - Fresh produce markets
        {
            "snp_code": "SNP-VEG-MUM-001",
            "name": "Mumbai Agro Fresh",
            "state": "Maharashtra",
            "location": "Mumbai",
            "category_supported": "Vegetables",
            "min_volume": 10000,
            "max_volume": 300000,
            "domain_expertise": "Onion, Potato, Tomato",
            "available_capacity": 280000,
            "fulfillment_rating": 85.0,
            "operational_capacity": 300000,
            "current_load": 20000,
            "transaction_score": 85.0
        },
        {
            "snp_code": "SNP-VEG-BLR-001",
            "name": "Bangalore Veggie Mart",
            "state": "Karnataka",
            "location": "Bangalore",
            "category_supported": "Vegetables",
            "min_volume": 8000,
            "max_volume": 200000,
            "domain_expertise": "Organic Vegetables, Leafy Greens",
            "available_capacity": 190000,
            "fulfillment_rating": 87.0,
            "operational_capacity": 200000,
            "current_load": 10000,
            "transaction_score": 87.0
        },
        
        # DAIRY - Major dairy states
        {
            "snp_code": "SNP-DAI-GUJ-001",
            "name": "Gujarat Dairy Federation",
            "state": "Gujarat",
            "location": "Anand",
            "category_supported": "Dairy",
            "min_volume": 15000,
            "max_volume": 500000,
            "domain_expertise": "Milk, Ghee, Paneer",
            "available_capacity": 470000,
            "fulfillment_rating": 94.0,
            "operational_capacity": 500000,
            "current_load": 30000,
            "transaction_score": 94.0
        },
        {
            "snp_code": "SNP-DAI-PUN-001",
            "name": "Punjab Milk Producers",
            "state": "Punjab",
            "location": "Amritsar",
            "category_supported": "Dairy",
            "min_volume": 20000,
            "max_volume": 600000,
            "domain_expertise": "Milk, Butter, Cheese",
            "available_capacity": 550000,
            "fulfillment_rating": 92.0,
            "operational_capacity": 600000,
            "current_load": 50000,
            "transaction_score": 92.0
        },
        
        # AGRO PRODUCTS - Multi-category
        {
            "snp_code": "SNP-AGR-TAM-001",
            "name": "Tamil Nadu Agro Hub",
            "state": "Tamil Nadu",
            "location": "Chennai",
            "category_supported": "Agro Products",
            "min_volume": 5000,
            "max_volume": 250000,
            "domain_expertise": "Honey, Jaggery, Coconut Products",
            "available_capacity": 230000,
            "fulfillment_rating": 88.0,
            "operational_capacity": 250000,
            "current_load": 20000,
            "transaction_score": 88.0
        },
        {
            "snp_code": "SNP-AGR-MAH-001",
            "name": "Maharashtra Organic Farms",
            "state": "Maharashtra",
            "location": "Pune",
            "category_supported": "Agro Products",
            "min_volume": 3000,
            "max_volume": 150000,
            "domain_expertise": "Organic Honey, Turmeric Powder",
            "available_capacity": 140000,
            "fulfillment_rating": 86.5,
            "operational_capacity": 150000,
            "current_load": 10000,
            "transaction_score": 86.5
        },
        
        # FOOD PROCESSING - Urban centers
        {
            "snp_code": "SNP-FDP-BLR-001",
            "name": "Bangalore Food Processors",
            "state": "Karnataka",
            "location": "Bangalore",
            "category_supported": "Food Processing",
            "min_volume": 10000,
            "max_volume": 400000,
            "domain_expertise": "Packaged Foods, Ready-to-eat",
            "available_capacity": 370000,
            "fulfillment_rating": 89.5,
            "operational_capacity": 400000,
            "current_load": 30000,
            "transaction_score": 89.5
        },
        {
            "snp_code": "SNP-FDP-HYD-001",
            "name": "Hyderabad Processing Unit",
            "state": "Telangana",
            "location": "Hyderabad",
            "category_supported": "Food Processing",
            "min_volume": 8000,
            "max_volume": 300000,
            "domain_expertise": "Pickles, Chutneys, Snacks",
            "available_capacity": 280000,
            "fulfillment_rating": 87.5,
            "operational_capacity": 300000,
            "current_load": 20000,
            "transaction_score": 87.5
        },
        
        # LEATHER - Traditional hubs
        {
            "snp_code": "SNP-LTH-CHE-001",
            "name": "Chennai Leather Exports",
            "state": "Tamil Nadu",
            "location": "Chennai",
            "category_supported": "Leather",
            "min_volume": 5000,
            "max_volume": 200000,
            "domain_expertise": "Leather Goods, Footwear",
            "available_capacity": 180000,
            "fulfillment_rating": 90.0,
            "operational_capacity": 200000,
            "current_load": 20000,
            "transaction_score": 90.0
        },
        {
            "snp_code": "SNP-LTH-KAN-001",
            "name": "Kanpur Leather Hub",
            "state": "Uttar Pradesh",
            "location": "Kanpur",
            "category_supported": "Leather",
            "min_volume": 8000,
            "max_volume": 300000,
            "domain_expertise": "Leather Processing, Tanning",
            "available_capacity": 270000,
            "fulfillment_rating": 88.0,
            "operational_capacity": 300000,
            "current_load": 30000,
            "transaction_score": 88.0
        },
        
        # ELECTRONICS - Tech cities
        {
            "snp_code": "SNP-ELC-BLR-001",
            "name": "Bangalore Electronics Zone",
            "state": "Karnataka",
            "location": "Bangalore",
            "category_supported": "Electronics",
            "min_volume": 3000,
            "max_volume": 150000,
            "domain_expertise": "PCB Assembly, Components",
            "available_capacity": 140000,
            "fulfillment_rating": 91.0,
            "operational_capacity": 150000,
            "current_load": 10000,
            "transaction_score": 91.0
        },
        {
            "snp_code": "SNP-ELC-GUR-001",
            "name": "Gurugram Tech Components",
            "state": "Haryana",
            "location": "Gurugram",
            "category_supported": "Electronics",
            "min_volume": 2000,
            "max_volume": 100000,
            "domain_expertise": "Electronic Parts, Assemblies",
            "available_capacity": 95000,
            "fulfillment_rating": 89.0,
            "operational_capacity": 100000,
            "current_load": 5000,
            "transaction_score": 89.0
        },
    ]
    
    for buyer_data in buyers:
        buyer = MarketNetwork(**buyer_data)
        db.add(buyer)
    
    db.commit()
    print(f"✅ Seeded {len(buyers)} diverse buyers across India!")
    print("\nCategories covered:")
    categories = set([b["category_supported"] for b in buyers])
    for cat in sorted(categories):
        count = len([b for b in buyers if b["category_supported"] == cat])
        print(f"  - {cat}: {count} buyers")
    
    print("\nStates covered:")
    states = set([b["state"] for b in buyers])
    for state in sorted(states):
        print(f"  - {state}")
    
    db.close()

if __name__ == "__main__":
    seed_buyers()
