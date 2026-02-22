"""
Demo Data Generator - TEAM Initiative
Creates 20 sample records: 5 SNPs + 15 MSEs for complete demo flow
"""

import json
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, MarketNetwork, MSMERegistration, AuditLog

# Database setup
engine = create_engine('sqlite:///msme_system.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
db = Session()

# ========================
# SNP DATABASE (5 SNPs)
# ========================

snps_data = [
    {
        "snp_code": "SNP_BLR_SPICE",
        "name": "Bangalore Retail Spices Hub",
        "location": "Bangalore",
        "state": "Karnataka",
        "category_supported": "SPICES",
        "description": "Premium spice distribution network",
        "min_volume": 10,
        "max_volume": 1000,
        "operational_capacity": 1000,
        "current_load": 450,
        "active": True,
        "transaction_score": 4.5
    },
    {
        "snp_code": "SNP_BLR_DAIRY",
        "name": "South India Dairy Cooperative",
        "location": "Bangalore",
        "state": "Karnataka",
        "category_supported": "DAIRY",
        "description": "Dairy products and processed milk",
        "min_volume": 50,
        "max_volume": 500,
        "operational_capacity": 600,
        "current_load": 480,
        "active": True,
        "transaction_score": 4.2
    },
    {
        "snp_code": "SNP_DEL_TEXT",
        "name": "Delhi Textiles & Handicrafts",
        "location": "Delhi",
        "state": "Delhi",
        "category_supported": "TEXTILES",
        "description": "Textile and handicraft supply chain",
        "min_volume": 100,
        "max_volume": 800,
        "operational_capacity": 900,
        "current_load": 200,
        "active": True,
        "transaction_score": 4.3
    },
    {
        "snp_code": "SNP_MUM_ELEC",
        "name": "Mumbai Electronics Components",
        "location": "Mumbai",
        "state": "Maharashtra",
        "category_supported": "ELECTRONICS",
        "description": "Electronics and spare parts network",
        "min_volume": 200,
        "max_volume": 600,
        "operational_capacity": 800,
        "current_load": 350,
        "active": True,
        "transaction_score": 4.1
    },
    {
        "snp_code": "SNP_KOL_GRAIN",
        "name": "Kolkata Grains & Agriculture",
        "location": "Kolkata",
        "state": "West Bengal",
        "category_supported": "GRAINS",
        "description": "Agricultural products distribution",
        "min_volume": 20,
        "max_volume": 400,
        "operational_capacity": 500,
        "current_load": 150,
        "active": True,
        "transaction_score": 4.0
    }
]

# ========================
# MSE DATABASE (15 MSEs + 3 live demo)
# ========================

base_date = datetime.now() - timedelta(days=5)

mses_data = [
    # Demo Live Registrations (will be registered during demo)
    {
        "enterprise_name": "ABC Spices Limited",
        "owner_name": "Rajesh Kumar",
        "product_name": "Turmeric",
        "category": "SPICES",
        "monthly_production_volume": 500,
        "location": "Bangalore",
        "state": "Karnataka",
        "udyam_number": "UDYAM-KA-01234",
        "pan": "AAAA0000A",
        "gstin": "29AABCA1234A1Z0",
        "mobile": "9876543210",
        "email": "rajesh@abc.com",
        "compliance_status": "APPROVED",
        "risk_level": "LOW",
        "risk_score": 32,
        "capability_score": 78.5,
        "capability_grade": "A",
        "recommended_snp": "SNP_BLR_SPICE",
        "snp_match_score": 95,
        "verified_by_nsic": False,
        "is_auto_approved": True,
        "created_at": base_date
    },
    {
        "enterprise_name": "Fresh Dairy Co.",
        "owner_name": "Priya Sharma",
        "product_name": "Milk Products",
        "category": "DAIRY",
        "monthly_production_volume": 300,
        "location": "Bangalore",
        "state": "Karnataka",
        "udyam_number": "UDYAM-KA-05678",
        "pan": "BBBB1111B",
        "gstin": "29ABCBA5678B2Z5",
        "mobile": "9876543211",
        "email": "priya@fresh.com",
        "compliance_status": "MANUAL_REVIEW",
        "risk_level": "MEDIUM",
        "risk_score": 48,
        "risk_factors": ["Incomplete_GST_docs", "Business_less_than_2_years"],
        "capability_score": 72.0,
        "capability_grade": "B",
        "recommended_snp": "SNP_BLR_DAIRY",
        "snp_match_score": 88,
        "verified_by_nsic": False,
        "is_auto_approved": False,
        "created_at": base_date - timedelta(days=1)
    },
    {
        "enterprise_name": "Quality Textiles Pvt Ltd",
        "owner_name": "Amit Verma",
        "product_name": "Cotton Fabrics",
        "category": "TEXTILES",
        "monthly_production_volume": 200,
        "location": "Delhi",
        "state": "Delhi",
        "udyam_number": "UDYAM-DL-09876",
        "pan": "CCCC2222C",
        "gstin": "07AABCU1234C3Z0",
        "mobile": "9876543212",
        "email": "amit@qtextiles.com",
        "compliance_status": "APPROVED",
        "risk_level": "LOW",
        "risk_score": 28,
        "capability_score": 82.5,
        "capability_grade": "A",
        "recommended_snp": "SNP_DEL_TEXT",
        "snp_match_score": 92,
        "verified_by_nsic": True,
        "nsic_remarks": "All documents verified by officer",
        "is_auto_approved": False,
        "created_at": base_date - timedelta(days=2)
    },
    
    # Preloaded MSEs for Dashboard (15 more)
    {
        "enterprise_name": "Mumbai Electronics Hub",
        "owner_name": "Suresh Patel",
        "product_name": "Electronic Components",
        "category": "ELECTRONICS",
        "monthly_production_volume": 400,
        "location": "Mumbai",
        "state": "Maharashtra",
        "udyam_number": "UDYAM-MH-11111",
        "pan": "DDDD3333D",
        "gstin": "27AABCU1234D4Z1",
        "compliance_status": "APPROVED",
        "risk_score": 35,
        "capability_score": 75.0,
        "capability_grade": "B",
        "recommended_snp": "SNP_MUM_ELEC",
        "snp_match_score": 90,
        "verified_by_nsic": False,
        "is_auto_approved": True,
        "created_at": base_date - timedelta(days=3)
    },
    {
        "enterprise_name": "Bengal Grains Export",
        "owner_name": "Rajaram Das",
        "product_name": "Rice",
        "category": "GRAINS",
        "monthly_production_volume": 150,
        "location": "Kolkata",
        "state": "West Bengal",
        "udyam_number": "UDYAM-WB-22222",
        "pan": "EEEE4444E",
        "gstin": "19AABCU1234E5Z2",
        "compliance_status": "APPROVED",
        "risk_score": 25,
        "capability_score": 80.0,
        "capability_grade": "A",
        "recommended_snp": "SNP_KOL_GRAIN",
        "snp_match_score": 94,
        "verified_by_nsic": False,
        "is_auto_approved": True,
        "created_at": base_date - timedelta(days=4)
    },
    {
        "enterprise_name": "Bangalore Spice Factory",
        "owner_name": "Anand Kumar",
        "product_name": "Chilli Powder",
        "category": "SPICES",
        "monthly_production_volume": 250,
        "location": "Bangalore",
        "state": "Karnataka",
        "udyam_number": "UDYAM-KA-33333",
        "pan": "FFFF5555F",
        "gstin": "29AABCU1234F6Z3",
        "compliance_status": "MANUAL_REVIEW",
        "risk_level": "HIGH",
        "risk_score": 65,
        "risk_factors": ["PAN_not_verified", "High_Risk_Score"],
        "capability_score": 50.0,
        "capability_grade": "C",
        "recommended_snp": "SNP_BLR_SPICE",
        "snp_match_score": 70,
        "verified_by_nsic": False,
        "is_auto_approved": False,
        "created_at": base_date - timedelta(days=5)
    },
    {
        "enterprise_name": "Delhi Textile Mills",
        "owner_name": "Vikram Singh",
        "product_name": "Synthetic Fabrics",
        "category": "TEXTILES",
        "monthly_production_volume": 350,
        "location": "Delhi",
        "state": "Delhi",
        "udyam_number": "UDYAM-DL-44444",
        "pan": "GGGG6666G",
        "gstin": "07AABCU1234G7Z4",
        "compliance_status": "APPROVED",
        "risk_score": 40,
        "capability_score": 70.0,
        "capability_grade": "B",
        "recommended_snp": "SNP_DEL_TEXT",
        "snp_match_score": 85,
        "verified_by_nsic": True,
        "nsic_remarks": "Verified and approved",
        "is_auto_approved": False,
        "created_at": base_date
    },
    {
        "enterprise_name": "Pune Dairy Producers",
        "owner_name": "Meera Desai",
        "product_name": "Paneer",
        "category": "DAIRY",
        "monthly_production_volume": 200,
        "location": "Bangalore",
        "state": "Karnataka",
        "udyam_number": "UDYAM-KA-55555",
        "pan": "HHHH7777H",
        "gstin": "29AABCU1234H8Z5",
        "compliance_status": "REJECTED",
        "risk_level": "HIGH",
        "risk_score": 72,
        "risk_factors": ["GST_mismatch", "No_factory_registration"],
        "capability_score": 45.0,
        "capability_grade": "D",
        "recommended_snp": "SNP_BLR_DAIRY",
        "snp_match_score": 60,
        "verified_by_nsic": False,
        "rejection_reason": "GST registration doesnt match PAN. Document mismatch.",
        "rejection_by": "OFFICER_VIJAY",
        "is_auto_approved": False,
        "created_at": base_date - timedelta(days=1)
    },
    {
        "enterprise_name": "Chennai Electronics Ltd",
        "owner_name": "Shekhar Rao",
        "product_name": "Circuit Boards",
        "category": "ELECTRONICS",
        "monthly_production_volume": 500,
        "location": "Mumbai",
        "state": "Maharashtra",
        "udyam_number": "UDYAM-MH-66666",
        "pan": "IIII8888I",
        "gstin": "27AABCU1234I9Z6",
        "compliance_status": "APPROVED",
        "risk_score": 32,
        "capability_score": 86.0,
        "capability_grade": "A+",
        "recommended_snp": "SNP_MUM_ELEC",
        "snp_match_score": 96,
        "verified_by_nsic": False,
        "is_auto_approved": True,
        "created_at": base_date
    },
    {
        "enterprise_name": "Jharkhand Grains Cooperative",
        "owner_name": "Rajendra Singh",
        "product_name": "Wheat",
        "category": "GRAINS",
        "monthly_production_volume": 300,
        "location": "Kolkata",
        "state": "West Bengal",
        "udyam_number": "UDYAM-WB-77777",
        "pan": "JJJJ9999J",
        "gstin": "19AABCU1234J0Z7",
        "compliance_status": "APPROVED",
        "risk_score": 38,
        "capability_score": 76.0,
        "capability_grade": "B",
        "recommended_snp": "SNP_KOL_GRAIN",
        "snp_match_score": 88,
        "verified_by_nsic": True,
        "nsic_remarks": "Cooperative verified",
        "is_auto_approved": False,
        "created_at": base_date - timedelta(days=2)
    },
    {
        "enterprise_name": "Bengaluru Organic Spices",
        "owner_name": "Sushma Reddy",
        "product_name": "Organic Turmeric",
        "category": "SPICES",
        "monthly_production_volume": 100,
        "location": "Bangalore",
        "state": "Karnataka",
        "udyam_number": "UDYAM-KA-88888",
        "pan": "KKKK0000K",
        "gstin": "29AABCU1234K1Z8",
        "compliance_status": "APPROVED",
        "risk_score": 20,
        "capability_score": 84.0,
        "capability_grade": "A",
        "recommended_snp": "SNP_BLR_SPICE",
        "snp_match_score": 93,
        "verified_by_nsic": False,
        "is_auto_approved": True,
        "created_at": base_date - timedelta(days=3)
    },
    {
        "enterprise_name": "Lucknow Textiles",
        "owner_name": "Mohammad Khan",
        "product_name": "Kurta Fabric",
        "category": "TEXTILES",
        "monthly_production_volume": 400,
        "location": "Delhi",
        "state": "Delhi",
        "udyam_number": "UDYAM-DL-99999",
        "pan": "LLLL1111L",
        "gstin": "07AABCU1234L2Z9",
        "compliance_status": "APPROVED",
        "risk_score": 35,
        "capability_score": 73.5,
        "capability_grade": "B",
        "recommended_snp": "SNP_DEL_TEXT",
        "snp_match_score": 87,
        "verified_by_nsic": False,
        "is_auto_approved": True,
        "created_at": base_date - timedelta(days=4)
    },
    {
        "enterprise_name": "Hyderabad Dairy",
        "owner_name": "Venkatesh Rao",
        "product_name": "Milk",
        "category": "DAIRY",
        "monthly_production_volume": 250,
        "location": "Bangalore",
        "state": "Karnataka",
        "udyam_number": "UDYAM-KA-10101",
        "pan": "MMMM2222M",
        "gstin": "29AABCU1234M3Z0",
        "compliance_status": "APPROVED",
        "risk_score": 42,
        "capability_score": 68.0,
        "capability_grade": "B",
        "recommended_snp": "SNP_BLR_DAIRY",
        "snp_match_score": 82,
        "verified_by_nsic": True,
        "nsic_remarks": "Dairy producer verified",
        "is_auto_approved": False,
        "created_at": base_date
    },
    {
        "enterprise_name": "Ahmedabad Electronics",
        "owner_name": "Hitesh Joshi",
        "product_name": "Transformers",
        "category": "ELECTRONICS",
        "monthly_production_volume": 150,
        "location": "Mumbai",
        "state": "Maharashtra",
        "udyam_number": "UDYAM-MH-20202",
        "pan": "NNNN3333N",
        "gstin": "27AABCU1234N4Z1",
        "compliance_status": "MANUAL_REVIEW",
        "risk_level": "MEDIUM",
        "risk_score": 50,
        "risk_factors": ["New_business", "Limited_documentation"],
        "capability_score": 62.0,
        "capability_grade": "B",
        "recommended_snp": "SNP_MUM_ELEC",
        "snp_match_score": 79,
        "verified_by_nsic": False,
        "is_auto_approved": False,
        "created_at": base_date - timedelta(days=1)
    },
    {
        "enterprise_name": "Madhya Pradesh Grains",
        "owner_name": "Govind Rao",
        "product_name": "Maize",
        "category": "GRAINS",
        "monthly_production_volume": 200,
        "location": "Kolkata",
        "state": "West Bengal",
        "udyam_number": "UDYAM-WB-30303",
        "pan": "OOOO4444O",
        "gstin": "19AABCU1234O5Z2",
        "compliance_status": "APPROVED",
        "risk_score": 30,
        "capability_score": 77.0,
        "capability_grade": "B",
        "recommended_snp": "SNP_KOL_GRAIN",
        "snp_match_score": 91,
        "verified_by_nsic": False,
        "is_auto_approved": True,
        "created_at": base_date - timedelta(days=2)
    },
]

print("=" * 60)
print("TEAM Initiative - Demo Data Generator")
print("=" * 60)

# Clear existing data
print("\n[1/3] Clearing existing demo data...")
db.query(MarketNetwork).delete()
db.query(MSMERegistration).delete()
db.query(AuditLog).delete()
db.commit()
print("✓ Cleared")

# Load SNPs
print("\n[2/3] Loading 5 SNPs into database...")
for snp in snps_data:
    network = MarketNetwork(**snp)
    db.add(network)
print(f"✓ Loaded {len(snps_data)} SNPs")

db.commit()

# Load MSEs
print("\n[3/3] Loading 18 sample MSEs into database...")
for idx, mse in enumerate(mses_data, 1):
    registration = MSMERegistration(**mse)
    db.add(registration)
    
    # Auto-log AI decisions for preloaded data
    if mse['created_at'] != base_date:  # Only for preloaded, not live demo
        log = AuditLog(
            registration_id=None,  # Will be set after commit
            action="AI_DECISION",
            performed_by="AI_ENGINE",
            details={
                "enterprise_name": mse['enterprise_name'],
                "compliance_status": mse['compliance_status'],
                "risk_score": mse['risk_score'],
                "why_decision": f"AI processed and determined status: {mse['compliance_status']}"
            },
            compliance_before=None,
            compliance_after=mse['compliance_status'],
            officer_remarks=f"Auto-generated: {mse['compliance_status']} by AI"
        )
        db.add(log)

print(f"✓ Loaded {len(mses_data)} MSEs")
db.commit()

# Print summary
print("\n" + "=" * 60)
print("DEMO DATA LOADED SUCCESSFULLY")
print("=" * 60)

print("\n📊 DATASET SUMMARY:")
print(f"   Total SNPs: {len(snps_data)}")
print(f"   Total MSEs: {len(mses_data)}")
print(f"   Total Records: {len(snps_data) + len(mses_data)}")

print("\n📍 SNP NETWORK:")
for snp in snps_data:
    print(f"   • {snp['snp_code']}: {snp['name']} ({snp['location']})")
    print(f"     Category: {snp['category_supported']} | Capacity: {snp['operational_capacity']} | Utilization: {snp['current_load']}/{snp['operational_capacity']}")

print("\n📋 MSE STATUS DISTRIBUTION:")
approved_count = len([m for m in mses_data if m['compliance_status'] == 'APPROVED'])
manual_count = len([m for m in mses_data if m['compliance_status'] == 'MANUAL_REVIEW'])
rejected_count = len([m for m in mses_data if m['compliance_status'] == 'REJECTED'])
print(f"   ✅ APPROVED: {approved_count}")
print(f"   ⏳ MANUAL_REVIEW: {manual_count}")
print(f"   ❌ REJECTED: {rejected_count}")

print("\n✨ Ready for demo. You can now:")
print("   1. Register new MSE via voice (will go to live demo)")
print("   2. Look up preloaded MSEs by seller_id")
print("   3. Officer reviews MANUAL_REVIEW cases")
print("   4. Admin dashboard shows all analytics")

print("\n" + "=" * 60 + "\n")

db.close()
