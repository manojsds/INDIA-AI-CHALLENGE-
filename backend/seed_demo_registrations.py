"""
Seed Demo Registrations for Officer Review Testing
Creates sample MSME registrations with complete data for officer review workflow
"""

from database import SessionLocal, init_db
from models import MSMERegistration
from datetime import datetime
import json

def seed_demo_data():
    """Insert demo registration data for testing officer review"""
    init_db()
    db = SessionLocal()
    
    try:
        # Check if demo data already exists
        existing_count = db.query(MSMERegistration).count()
        print(f"[SEED] Current registrations in DB: {existing_count}")
        
        # Demo registrations with different statuses
        demo_registrations = [
            {
                # Registration 1: MANUAL_REVIEW - Missing Documents
                "enterprise_name": "Handloom Weavers Co-operative Society",
                "udyam_number": "UDYAM-TN-01-0012345",
                "pan": "ABCDE1234F",
                "gstin": None,  # Missing - triggers manual review
                "business_type": "Co-operative",
                "sector": "Textiles",
                "owner_name": "Rajesh Kumar",
                "owner_aadhaar": "567812349876",
                "mobile": "9876543210",
                "email": "rajesh@handloom.co.in",
                "bank_account_number": "1234567890123456",
                "bank_ifsc": "SBIN0001234",
                "bank_name": "State Bank of India",
                "product_name": "Handwoven Cotton Sarees",
                "product_description": "Traditional handwoven cotton sarees with temple border designs",
                "category": "Textiles & Apparel",
                "sub_category": "Traditional Wear",
                "annual_turnover_lakhs": 45.0,
                "monthly_production_volume": 500,
                "employee_count": 25,
                "msme_type": "Micro",
                "factory_address": "12/3, Weavers Colony, Salem",
                "location": "Salem",
                "state": "Tamil Nadu",
                "district": "Salem",
                "pincode": "636001",
                "delivery_range": "Pan India",
                "years_in_business": 8,
                "compliance_status": "MANUAL_REVIEW",
                "risk_score": 45,
                "risk_level": "MEDIUM",
                "capability_score": 72.5,
                "capability_grade": "B",
                "recommended_snp": "ONDC Network",
                "snp_match_score": 85,
                "snp_allocation_reason": "High match for textile category with regional coverage",
                "verified_by_nsic": False,
                "nsic_remarks": "Risk Score: 45. Risk Factors: Missing GSTIN verification",
                "ondc_onboarded": False,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                # Registration 2: APPROVED - All docs complete
                "enterprise_name": "Organic Spice Exporters Pvt Ltd",
                "udyam_number": "UDYAM-KL-03-0045678",
                "pan": "FGHIJ5678K",
                "gstin": "32FGHIJ5678K1Z5",
                "business_type": "Private Limited",
                "sector": "Food Processing",
                "owner_name": "Sanjay Menon",
                "owner_aadhaar": "234567891234",
                "mobile": "9876543211",
                "email": "sanjay@organicspices.in",
                "bank_account_number": "9876543210987654",
                "bank_ifsc": "ICIC0001234",
                "bank_name": "ICICI Bank",
                "product_name": "Organic Kerala Spices Mix",
                "product_description": "Premium organic spice mix including cardamom, pepper, and cloves",
                "category": "Spices & Condiments",
                "sub_category": "Spice Blends",
                "annual_turnover_lakhs": 120.0,
                "monthly_production_volume": 2000,
                "employee_count": 45,
                "msme_type": "Small",
                "factory_address": "Estate Road, Kochi",
                "location": "Kochi",
                "state": "Kerala",
                "district": "Ernakulam",
                "pincode": "682001",
                "delivery_range": "International",
                "years_in_business": 12,
                "compliance_status": "APPROVED",
                "risk_score": 15,
                "risk_level": "LOW",
                "capability_score": 88.5,
                "capability_grade": "A",
                "recommended_snp": "ONDC Network",
                "snp_match_score": 92,
                "snp_allocation_reason": "Perfect match for spices category with export capability",
                "verified_by_nsic": True,
                "nsic_remarks": "All documents verified. Ready for onboarding.",
                "ondc_onboarded": False,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                # Registration 3: REJECTED - Missing critical docs
                "enterprise_name": "Village Pottery Workshop",
                "udyam_number": None,  # Missing critical doc
                "pan": None,  # Missing critical doc
                "gstin": None,
                "business_type": "Proprietorship",
                "sector": "Handicrafts",
                "owner_name": "Lakshmi Devi",
                "owner_aadhaar": None,  # Missing
                "mobile": "9876543212",
                "email": "lakshmi@pottery.in",
                "bank_account_number": None,  # Missing
                "bank_ifsc": None,
                "bank_name": None,
                "product_name": "Hand-painted Terracotta Pots",
                "product_description": "Traditional terracotta pots with hand-painted designs",
                "category": "Ceramics & Pottery",
                "sub_category": "Decorative",
                "annual_turnover_lakhs": 8.0,
                "monthly_production_volume": 200,
                "employee_count": 5,
                "msme_type": "Micro",
                "factory_address": "Village Road, Kumbakonam",
                "location": "Kumbakonam",
                "state": "Tamil Nadu",
                "district": "Thanjavur",
                "pincode": "612001",
                "delivery_range": "Regional",
                "years_in_business": 3,
                "compliance_status": "REJECTED",
                "rejection_reason": "INCOMPLETE_DOCS",
                "rejection_details": json.dumps({
                    "rejection_code": "INCOMPLETE_DOCS",
                    "rejection_message": "Missing critical documents: PAN, Udyam, Aadhar, Bank Details",
                    "risk_factors": ["Missing PAN", "Missing Udyam Registration", "Missing Bank Details", "Missing Aadhar"],
                    "risk_score": 85,
                    "detailed_reasons": [
                        "PAN not provided - cannot verify business identity",
                        "Udyam registration missing - MSME status not verified",
                        "Bank details incomplete - payment processing not possible",
                        "Aadhar not provided - owner identity not verified"
                    ],
                    "corrective_actions": [
                        "Provide valid PAN card",
                        "Complete Udyam registration",
                        "Submit bank account details with cancelled cheque",
                        "Provide Aadhar card of owner"
                    ]
                }),
                "rejection_by": "AI_ENGINE",
                "rejection_timestamp": datetime.utcnow(),
                "risk_score": 85,
                "risk_level": "HIGH",
                "capability_score": 45.0,
                "capability_grade": "D",
                "recommended_snp": "State Logistics Hub",
                "snp_match_score": 45,
                "snp_allocation_reason": "Limited match due to regional scope",
                "verified_by_nsic": False,
                "nsic_remarks": "AI Rejection: Multiple critical documents missing",
                "ondc_onboarded": False,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                # Registration 4: MANUAL_REVIEW - Medium Risk
                "enterprise_name": "Bamboo Furniture Manufacturers",
                "udyam_number": "UDYAM-AS-05-0078901",
                "pan": "KLMNO9012P",
                "gstin": "18KLMNO9012P1Z8",
                "business_type": "Partnership",
                "sector": "Furniture",
                "owner_name": "Ravi Sharma",
                "owner_aadhaar": "345678901234",
                "mobile": "9876543213",
                "email": "ravi@bamboofurniture.in",
                "bank_account_number": "5678901234567890",
                "bank_ifsc": "HDFC0001234",
                "bank_name": "HDFC Bank",
                "product_name": "Eco-friendly Bamboo Furniture Set",
                "product_description": "Sustainable bamboo furniture including chairs, tables, and storage units",
                "category": "Furniture",
                "sub_category": "Eco-friendly",
                "annual_turnover_lakhs": 65.0,
                "monthly_production_volume": 300,
                "employee_count": 18,
                "msme_type": "Small",
                "factory_address": "Industrial Area, Guwahati",
                "location": "Guwahati",
                "state": "Assam",
                "district": "Kamrup",
                "pincode": "781001",
                "delivery_range": "Pan India",
                "years_in_business": 5,
                "compliance_status": "MANUAL_REVIEW",
                "risk_score": 35,
                "risk_level": "MEDIUM",
                "capability_score": 78.0,
                "capability_grade": "B+",
                "recommended_snp": "ONDC Network",
                "snp_match_score": 88,
                "snp_allocation_reason": "Excellent match for furniture category with pan-India delivery",
                "verified_by_nsic": False,
                "nsic_remarks": "Risk Score: 35. Requires manual verification of quality certifications",
                "ondc_onboarded": False,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        ]
        
        # Insert demo registrations
        added_count = 0
        for reg_data in demo_registrations:
            # Check if already exists by name
            existing = db.query(MSMERegistration).filter(
                MSMERegistration.enterprise_name == reg_data["enterprise_name"]
            ).first()
            
            if not existing:
                registration = MSMERegistration(**reg_data)
                db.add(registration)
                added_count += 1
                print(f"[SEED] ✅ Added: {reg_data['enterprise_name']} (Status: {reg_data['compliance_status']})")
            else:
                print(f"[SEED] ⏭️  Skipped (exists): {reg_data['enterprise_name']}")
        
        db.commit()
        
        print(f"\n[SEED] ===== SUMMARY =====")
        print(f"[SEED] Total registrations after seed: {db.query(MSMERegistration).count()}")
        print(f"[SEED] New registrations added: {added_count}")
        print(f"[SEED] MANUAL_REVIEW count: {db.query(MSMERegistration).filter(MSMERegistration.compliance_status == 'MANUAL_REVIEW').count()}")
        print(f"[SEED] APPROVED count: {db.query(MSMERegistration).filter(MSMERegistration.compliance_status == 'APPROVED').count()}")
        print(f"[SEED] REJECTED count: {db.query(MSMERegistration).filter(MSMERegistration.compliance_status == 'REJECTED').count()}")
        print(f"[SEED] ✅ Demo data seeded successfully!")
        
    except Exception as e:
        print(f"[SEED] ❌ Error seeding data: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("[SEED] Starting demo registration seed...")
    seed_demo_data()
