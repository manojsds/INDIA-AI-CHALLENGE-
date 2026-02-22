"""
Enhanced NLP Extraction for Government Registration
Extracts structured government fields from voice/text input
"""
import re
from typing import Dict, Optional, Tuple

# Indian states
INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Delhi", "Puducherry", "Jammu and Kashmir", "Ladakh"
]

# Business types
BUSINESS_TYPES = [
    "proprietorship", "partnership", "private limited", "pvt ltd",
    "public limited", "llp", "limited liability partnership", "one person company"
]

# Common sectors
SECTORS = {
    "manufacturing": ["manufacture", "factory", "production", "make"],
    "services": ["service", "consulting", "agency"],
    "trading": ["trade", "trader", "wholesale", "retail", "distribution"]
}

def extract_enterprise_name(text: str) -> Optional[str]:
    """Extract enterprise/business name from text"""
    patterns = [
        r"(?:enterprise|business|company|firm) (?:name is |named |called )?([A-Z][A-Za-z\s&]+)",
        r"my (?:business|company|enterprise) is ([A-Z][A-Za-z\s&]+)",
        r"([A-Z][A-Za-z\s&]+) (?:enterprise|industries|traders|manufacturing)",
        r"I (?:own|run|operate) ([A-Z][A-Za-z\s&]+)"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            name = match.group(1).strip()
            # Clean up
            name = re.sub(r'\s+', ' ', name)
            return name.title()
    
    return None

def extract_owner_name(text: str) -> Optional[str]:
    """Extract owner/proprietor name"""
    patterns = [
        r"(?:owner|proprietor|director) (?:name is |named )?([A-Z][a-z]+ [A-Z][a-z]+)",
        r"my name is ([A-Z][a-z]+ [A-Z][a-z]+)",
        r"I am ([A-Z][a-z]+ [A-Z][a-z]+)"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    return None

def extract_contact_details(text: str) -> Dict:
    """Extract mobile and email"""
    contact = {}
    
    # Mobile number
    mobile_pattern = r'\b[6-9]\d{9}\b'
    mobile_match = re.search(mobile_pattern, text)
    if mobile_match:
        contact['mobile'] = mobile_match.group(0)
    
    # Email
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_match = re.search(email_pattern, text)
    if email_match:
        contact['email'] = email_match.group(0).lower()
    
    return contact

def extract_business_type(text: str) -> Optional[str]:
    """Extract business constitution type"""
    text_lower = text.lower()
    
    for biz_type in BUSINESS_TYPES:
        if biz_type in text_lower:
            if "pvt" in biz_type or "private" in biz_type:
                return "Private Limited"
            elif "llp" in biz_type or "limited liability" in biz_type:
                return "LLP"
            elif "partnership" in biz_type:
                return "Partnership"
            elif "proprietor" in biz_type:
                return "Proprietorship"
            elif "one person" in biz_type:
                return "One Person Company"
    
    # Default for MSMEs
    return "Proprietorship"

def extract_sector(text: str) -> Optional[str]:
    """Extract business sector"""
    text_lower = text.lower()
    
    for sector, keywords in SECTORS.items():
        if any(keyword in text_lower for keyword in keywords):
            return sector.title()
    
    return "Manufacturing"  # Default

def extract_state(text: str) -> Optional[str]:
    """Extract Indian state from text"""
    text_lower = text.lower()
    
    for state in INDIAN_STATES:
        if state.lower() in text_lower:
            return state
    
    return None

def extract_turnover(text: str) -> Optional[float]:
    """Extract annual turnover"""
    patterns = [
        r'turnover (?:of |is )?(?:rs\.? ?)?(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|lacs|l)',
        r'(?:rs\.? ?)?(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|lacs)\s*turnover',
        r'annual (?:revenue|sales) (?:of )?(?:rs\.? ?)?(\d+(?:\.\d+)?)\s*(?:lakh|lac)',
        r'(\d+(?:\.\d+)?)\s*(?:crore|cr)\s*turnover'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = float(match.group(1))
            # Convert crore to lakhs if needed
            if 'crore' in text.lower() or 'cr' in match.group(0).lower():
                value *= 100
            return value
    
    return None

def extract_employee_count(text: str) -> Optional[int]:
    """Extract number of employees"""
    patterns = [
        r'(\d+)\s*(?:employees|workers|staff|people)',
        r'(?:team|workforce) (?:of |size )?(\d+)',
        r'employing (\d+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    
    return None

def extract_years_in_business(text: str) -> Optional[int]:
    """Extract years of operation"""
    patterns = [
        r'(\d+)\s*years?\s*(?:old|in business|of experience|operating)',
        r'established (?:in |since )?(\d{4})',
        r'running (?:for |since )?(\d+)\s*years?'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = int(match.group(1))
            # If it's a year (like 2020), calculate age
            if value > 1900:
                from datetime import datetime
                value = datetime.now().year - value
            return value
    
    return None

def extract_government_ids(text: str) -> Dict:
    """Extract PAN, GSTIN, Udyam, Aadhaar"""
    ids = {}
    
    # PAN pattern
    pan_pattern = r'\b[A-Z]{5}\d{4}[A-Z]\b'
    pan_match = re.search(pan_pattern, text)
    if pan_match:
        ids['pan'] = pan_match.group(0).upper()
    
    # GSTIN pattern
    gstin_pattern = r'\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b'
    gstin_match = re.search(gstin_pattern, text)
    if gstin_match:
        ids['gstin'] = gstin_match.group(0).upper()
    
    # Udyam pattern
    udyam_pattern = r'UDYAM-[A-Z]{2}-\d{2}-\d{7}'
    udyam_match = re.search(udyam_pattern, text, re.IGNORECASE)
    if udyam_match:
        ids['udyam'] = udyam_match.group(0).upper()
    
    # Aadhaar pattern (careful with privacy)
    aadhaar_pattern = r'\b[2-9]\d{11}\b'
    aadhaar_match = re.search(aadhaar_pattern, text)
    if aadhaar_match:
        ids['aadhaar'] = aadhaar_match.group(0)
    
    return ids

def extract_product_name(text: str) -> Optional[str]:
    """Extract product/service name from text"""
    patterns = [
        r"(?:product|service|produce|manufacture|sell) (?:name is |called )?([A-Za-z\s]+?)(?:\s+(?:and|in|from|at)|$)",
        r"(?:I |we )?(?:make|produce|sell|manufacture|provide) ([A-Za-z\s]+?)(?:\s+(?:and|in|from|,)|$)",
        r"([A-Za-z ]+) (?:production|manufacturing|trading)",
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            product = match.group(1).strip().title()
            return product
    
    return "General Products"

def extract_monthly_volume(text: str) -> Optional[int]:
    """Extract monthly production/sales volume"""
    patterns = [
        r'(\d+)\s*(?:units|pieces|items|kg|tons?)\s*(?:per|monthly|per month)',
        r'monthly\s+(?:production|volume)\s*(?:of |is )?(\d+)',
        r'(\d+)\s*(?:units?|pieces?)\s*monthly',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    
    return 100  # Default volume

def extract_location_detail(text: str) -> Optional[str]:
    """Extract location/city details"""
    # Already extracted by extract_state, this gets more specific location
    patterns = [
        r"(?:located|located in|based in) ([A-Za-z\s]+?)(?:,|\s+(?:state|district|in|near)|$)",
        r"(?:from|at) ([A-Za-z\s]+?)(?:\s+state|\s*,|$)",
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            location = match.group(1).strip().title()
            return location
    
    return None

def extract_digital_capabilities(text: str) -> Dict:
    """Extract digital infrastructure mentions"""
    capabilities = {}
    
    text_lower = text.lower()
    
    # Website
    capabilities['has_website'] = bool(re.search(r'(?:have|has|own) (?:a )?website', text_lower))
    website_match = re.search(r'https?://[^\s]+', text)
    if website_match:
        capabilities['website_url'] = website_match.group(0)
    
    # Online selling
    capabilities['sells_online'] = any(word in text_lower for word in ['amazon', 'flipkart', 'online selling', 'ecommerce', 'e-commerce'])
    
    # Digital payment
    capabilities['digital_payment'] = any(word in text_lower for word in ['upi', 'digital payment', 'paytm', 'phonepe', 'gpay'])
    
    # Social media
    capabilities['social_media'] = any(word in text_lower for word in ['facebook', 'instagram', 'twitter', 'linkedin', 'social media'])
    
    return capabilities

def extract_comprehensive_data(text: str) -> Dict:
    """
    Comprehensive extraction of all government-required fields from voice/text
    This mimics intelligent form auto-fill functionality
    """
    result = {}
    
    # Enterprise basics
    enterprise_name = extract_enterprise_name(text)
    if enterprise_name:
        result['enterprise_name'] = enterprise_name
    
    owner_name = extract_owner_name(text)
    if owner_name:
        result['owner_name'] = owner_name
    
    # Contact details
    contact = extract_contact_details(text)
    result.update(contact)
    
    # Business structure
    result['business_type'] = extract_business_type(text)
    result['sector'] = extract_sector(text)
    
    # Government IDs
    gov_ids = extract_government_ids(text)
    result.update(gov_ids)
    
    # Location
    state = extract_state(text)
    if state:
        result['state'] = state
    
    # Financial metrics
    turnover = extract_turnover(text)
    if turnover:
        result['annual_turnover_lakhs'] = turnover
    
    employees = extract_employee_count(text)
    if employees:
        result['employee_count'] = employees
    
    years = extract_years_in_business(text)
    if years:
        result['years_in_business'] = years
    
    # Digital capabilities
    digital_caps = extract_digital_capabilities(text)
    result.update(digital_caps)
    # Product details (direct extraction without dependency)
    product_name = extract_product_name(text)
    result['product_name'] = product_name
    
    quantity = extract_monthly_volume(text)
    result['monthly_production_volume'] = quantity
    
    product_location = extract_location_detail(text)
    if product_location and 'location' not in result:
        result['location'] = product_location
    
    return result
