from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from datetime import datetime
from database import Base

class MSMERegistration(Base):
    __tablename__ = "msme_registration"
    
    # Primary identification
    id = Column(Integer, primary_key=True, index=True)  # Auto-increment integer ID
    # Note: MSE ID is generated dynamically as "MSE-{id.zfill(6)}" (e.g., MSE-000001)
    # This avoids database storage and auto-generates consistent IDs
    
    # Enterprise details (Government fields)
    enterprise_name = Column(String, index=True)  # Official registered name
    udyam_number = Column(String, unique=True, index=True)  # Udyam Registration Number
    pan = Column(String, index=True)  # PAN Card
    gstin = Column(String)  # GST Identification Number
    business_type = Column(String)  # Proprietorship, Partnership, Pvt Ltd, LLP
    sector = Column(String)  # Manufacturing, Services, Trading
    nic_code = Column(String)  # National Industrial Classification
    date_of_incorporation = Column(String)
    
    # Owner details
    owner_name = Column(String)
    owner_aadhaar = Column(String)
    mobile = Column(String, index=True)
    email = Column(String, index=True)
    
    # Bank details
    bank_account_number = Column(String)
    bank_ifsc = Column(String)
    bank_name = Column(String)
    
    # Business details
    product_name = Column(String)
    product_description = Column(Text)
    category = Column(String, index=True)
    sub_category = Column(String)
    annual_turnover_lakhs = Column(Float)
    monthly_production_volume = Column(Float)
    employee_count = Column(Integer)
    msme_type = Column(String)  # Micro or Small
    
    # Location details
    factory_address = Column(Text)
    location = Column(String, index=True)  # City
    state = Column(String, index=True)
    district = Column(String)
    pincode = Column(String)
    delivery_range = Column(String)  # Local, Regional, National, International
    
    # Licenses and certifications
    licenses = Column(String)  # JSON array as string
    certifications = Column(String)  # JSON array as string
    quality_system = Column(Boolean, default=False)
    
    # Digital capabilities
    has_website = Column(Boolean, default=False)
    website_url = Column(String)
    sells_online = Column(Boolean, default=False)
    digital_payment = Column(Boolean, default=False)
    social_media = Column(Boolean, default=False)
    
    # Infrastructure
    has_warehouse = Column(Boolean, default=False)
    cold_chain = Column(Boolean, default=False)
    owns_transport = Column(Boolean, default=False)
    packaging_facility = Column(Boolean, default=False)
    automation_level = Column(String, default="Manual")
    
    # Financial details
    years_in_business = Column(Integer, default=0)
    profit_margin = Column(Float)
    credit_rating = Column(String)
    
    # Scoring and assessment
    readiness_score = Column(Float)  # Digital commerce readiness (0-100)
    capability_score = Column(Float)  # Overall capability (0-100)
    capability_grade = Column(String)  # Capability grade (A+, A, B+, B, C, D)
    risk_score = Column(Float)  # Risk assessment (0-100, lower is better)
    risk_level = Column(String)  # LOW, MEDIUM, HIGH
    compliance_status = Column(String)  # APPROVED, REJECTED, MANUAL_REVIEW
    
    # Rejection tracking (Government transparency)
    rejection_reason = Column(String)  # Reason code: GST_INVALID, PAN_MISMATCH, UDYAM_INVALID, INCOMPLETE_DOCS, COMPLIANCE_FAILED, etc.
    rejection_details = Column(Text)  # JSON with detailed breakdown of why rejected
    rejection_by = Column(String)  # Who rejected: AI_ENGINE or NSIC_OFFICER_NAME
    rejection_timestamp = Column(DateTime)  # When rejected
    
    # SNP matching
    recommended_snp = Column(String)  # SNP = Seller Network Participant
    snp_match_score = Column(Float)  # SNP matching confidence score
    snp_allocation_reason = Column(Text)
    
    # Admin fields
    verified_by_nsic = Column(Boolean, default=False)
    nsic_remarks = Column(Text)
    ondc_onboarded = Column(Boolean, default=False)
    onboarding_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MarketNetwork(Base):
    __tablename__ = "market_networks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    snp_code = Column(String, unique=True)  # SNP identification code
    min_volume = Column(Float)
    max_volume = Column(Float)
    category_supported = Column(String)
    location = Column(String, index=True)
    state = Column(String, index=True)
    domain_expertise = Column(String, default="General")  # e.g., "Spices", "Dairy", "Retail"
    
    # Capacity management
    operational_capacity = Column(Integer, default=100)  # Max MSEs they can handle
    current_load = Column(Integer, default=0)  # Current number of MSEs mapped
    available_capacity = Column(Integer, default=100)
    
    # Performance metrics
    transaction_score = Column(Float, default=0.0)  # Historical performance score (0-100)
    fulfillment_rating = Column(Float, default=0.0)  # Order fulfillment rating (0-5)
    response_time_hours = Column(Integer, default=24)  # Average response time
    
    # Certifications and compliance
    ondc_certified = Column(Boolean, default=True)
    certifications = Column(String)  # JSON array as string
    
    # Logistics
    logistics_partners = Column(String)  # JSON array as string
    delivery_coverage = Column(String)  # Service area
    cold_chain_available = Column(Boolean, default=False)
    
    # Admin
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AuditLog(Base):
    """Audit logging for government traceability"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    registration_id = Column(Integer, index=True)
    action = Column(String, index=True)  # REGISTRATION, AI_DECISION, OFFICER_REVIEW, STATUS_CHANGE
    actor = Column(String)  # SYSTEM, OFFICER_NAME, API
    details = Column(Text)  # JSON string with action details
    compliance_status_before = Column(String)
    compliance_status_after = Column(String)
    risk_level = Column(String)
    officer_remarks = Column(Text)
    ip_address = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

class ConfigurableWeight(Base):
    """Configurable weights for SNP matching algorithm"""
    __tablename__ = "configurable_weights"
    
    id = Column(Integer, primary_key=True, index=True)
    weight_name = Column(String, unique=True, index=True)  # location_weight, category_weight, etc.
    weight_value = Column(Float)  # Weight percentage (e.g., 25.0)
    description = Column(Text)
    category = Column(String)  # MATCHING, SCORING, RISK
    is_active = Column(Boolean, default=True)
    updated_by = Column(String)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class SellerProfile(Base):
    __tablename__ = "seller_profiles"

    id = Column(Integer, primary_key=True, index=True)
    seller_code = Column(String, unique=True, index=True)

    enterprise_name = Column(String, index=True)
    udyam_number = Column(String, unique=True, nullable=True, index=True)
    pan = Column(String, index=True)
    gstin = Column(String)
    business_type = Column(String)
    sector = Column(String)
    nic_code = Column(String)
    date_of_incorporation = Column(String)

    owner_name = Column(String)
    owner_aadhaar = Column(String)
    mobile = Column(String, index=True)
    email = Column(String, index=True)

    bank_account_number = Column(String)
    bank_ifsc = Column(String)
    bank_name = Column(String)

    factory_address = Column(Text)
    location = Column(String, index=True)
    state = Column(String, index=True)
    district = Column(String)
    pincode = Column(String)

    licenses = Column(String)
    certifications = Column(String)
    compliance_status = Column(String)
    risk_score = Column(Float)
    risk_level = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ProductListing(Base):
    __tablename__ = "product_listings"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, index=True)

    product_name = Column(String)
    category = Column(String, index=True)
    quantity = Column(Float)
    location = Column(String, index=True)
    state = Column(String, index=True)

    recommended_snp = Column(String)
    snp_match_score = Column(Float)
    snp_allocation_reason = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)
