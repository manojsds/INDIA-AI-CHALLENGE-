"""
Compliance Validation Engine for TEAM Initiative
Validates government documents, licenses, and regulatory requirements
"""
import re
import json
from typing import Dict, List, Tuple
from datetime import datetime
from checksum_validators import IndianDocumentValidator

class ComplianceValidator:
    def __init__(self):
        with open('datasets/compliance_rules.json', 'r') as f:
            self.rules = json.load(f)
        self.doc_validator = IndianDocumentValidator()
    
    def validate_pan(self, pan: str) -> Tuple[bool, str]:
        """Validate PAN Card format with checksum validation"""
        if not pan:
            return False, "PAN is mandatory"
        
        pan = pan.upper().strip()
        
        pattern = self.rules['document_validation_rules']['pan']['pattern']
        if not re.match(pattern, pan):
            return False, f"Invalid PAN format: {pan}. Expected: ABCDE1234F (5 letters, 4 digits, 1 letter)"
        
        # Enhanced validation: Check for suspicious patterns
        # PAN = AAAAA DDDD A (where A=letter, D=digit)
        first_5 = pan[:5]
        middle_4 = pan[5:9]
        last_1 = pan[9]
        
        # Check 1: First 5 letters should not be all same character
        if len(set(first_5)) == 1:
            return False, f"Suspicious PAN: All first 5 characters are same ({first_5}) - likely OCR error"
        
        # Check 2: First 5 should have at least one vowel (AEIOU)
        if not any(c in first_5 for c in 'AEIOU'):
            return False, f"Suspicious PAN: First 5 characters have no vowels ({first_5}) - likely OCR error"
        
        # Check 3: Middle 4 digits should not be all same
        if len(set(middle_4)) == 1:
            return False, f"Suspicious PAN: All middle 4 digits are same ({middle_4}) - likely OCR error"
        
        # Check 4: Last character should be a letter (not digit)
        if not last_1.isalpha():
            return False, f"Suspicious PAN: Last character is not letter ({last_1}) - likely OCR error"
        
        # Checksum validation using weighted algorithm
        is_valid, message = self.doc_validator.validate_pan(pan)
        if not is_valid:
            return False, f"PAN checksum validation failed: {message}"
        
        return True, f"PAN validated successfully: {pan}"
    
    def validate_gstin(self, gstin: str, pan: str) -> Tuple[bool, str]:
        """Validate GSTIN with checksum validation"""
        if not gstin:
            return True, "GST is optional for some enterprises"
        
        # Clean the GSTIN
        gstin_clean = gstin.upper().strip()
        
        # Use comprehensive validator with MOD-11 checksum
        is_valid, message = self.doc_validator.validate_gstin(gstin_clean)
        if not is_valid:
            return False, message
        
        return True, "GSTIN validated successfully"
    
    def validate_udyam(self, udyam: str) -> Tuple[bool, str]:
        """Validate Udyam Registration Number"""
        if not udyam:
            return False, "Udyam Registration is mandatory"
        
        pattern = self.rules['document_validation_rules']['udyam']['pattern']
        if not re.match(pattern, udyam.upper()):
            return False, "Invalid Udyam format. Expected: UDYAM-KA-29-0012345"
        
        return True, "Udyam Registration validated"
    
    def validate_aadhaar(self, aadhaar: str) -> Tuple[bool, str]:
        """Validate Aadhaar number with Verhoeff checksum"""
        if not aadhaar:
            return False, "Aadhaar is mandatory"
        
        # Remove spaces and dashes
        aadhaar_clean = re.sub(r'[\s\-]', '', aadhaar)
        
        # Use comprehensive validator with Verhoeff checksum
        is_valid, message = self.doc_validator.validate_aadhar(aadhaar_clean)
        if not is_valid:
            return False, message
        
        return True, f"Aadhaar validated successfully: {aadhaar_clean}"
    
    def validate_mobile(self, mobile: str) -> Tuple[bool, str]:
        """Validate Indian mobile number"""
        if not mobile:
            return False, "Mobile number is mandatory"
        
        mobile_clean = re.sub(r'[\s\-\+]', '', mobile)
        if mobile_clean.startswith('91'):
            mobile_clean = mobile_clean[2:]
        
        pattern = self.rules['document_validation_rules']['mobile']['pattern']
        if not re.match(pattern, mobile_clean):
            return False, "Invalid mobile number format"
        
        return True, "Mobile number validated"
    
    def validate_email(self, email: str) -> Tuple[bool, str]:
        """Validate email address"""
        if not email:
            return False, "Email is mandatory"
        
        pattern = self.rules['document_validation_rules']['email']['pattern']
        if not re.match(pattern, email):
            return False, "Invalid email format"
        
        return True, "Email validated"
    
    def validate_ifsc(self, ifsc: str) -> Tuple[bool, str]:
        """Validate Bank IFSC Code"""
        if not ifsc:
            return False, "IFSC Code is mandatory"
        
        pattern = self.rules['document_validation_rules']['ifsc']['pattern']
        if not re.match(pattern, ifsc.upper()):
            return False, "Invalid IFSC format"
        
        return True, "IFSC Code validated"
    
    def check_sector_compliance(self, sector: str, licenses: List[str]) -> Dict:
        """Check sector-specific compliance requirements"""
        sector_rules = self.rules['sector_specific_compliance'].get(sector, {})
        
        if not sector_rules:
            return {
                'status': 'pass',
                'message': 'No specific compliance required for this sector',
                'missing_licenses': []
            }
        
        mandatory_licenses = sector_rules.get('mandatory_licenses', [])
        missing = [lic for lic in mandatory_licenses if lic not in licenses]
        
        if missing:
            return {
                'status': 'fail',
                'message': f'Missing mandatory licenses: {", ".join(missing)}',
                'missing_licenses': missing,
                'required': mandatory_licenses
            }
        
        return {
            'status': 'pass',
            'message': 'All mandatory licenses present',
            'missing_licenses': [],
            'optional_certifications': sector_rules.get('optional_certifications', [])
        }
    
    def validate_business_type(self, business_type: str, documents: List[str]) -> Dict:
        """Validate required documents for business type"""
        type_rules = self.rules['business_type_validations'].get(business_type, {})
        
        if not type_rules:
            return {
                'status': 'fail',
                'message': 'Invalid business type'
            }
        
        required_docs = type_rules.get('required_documents', [])
        missing_docs = [doc for doc in required_docs if doc not in documents]
        
        if missing_docs:
            return {
                'status': 'fail',
                'message': f'Missing documents: {", ".join(missing_docs)}',
                'missing': missing_docs
            }
        
        return {
            'status': 'pass',
            'message': 'All required documents present'
        }
    
    def calculate_risk_score(self, validation_results: Dict) -> Dict:
        """Calculate risk score based on validation results"""
        risk_score = 0
        risk_factors = []
        
        # High risk factors (+30 points each)
        if not validation_results.get('pan_valid', False):
            risk_score += 30
            risk_factors.append('Invalid PAN')
        
        if validation_results.get('gstin_pan_mismatch', False):
            risk_score += 30
            risk_factors.append('PAN-GSTIN mismatch')
        
        if validation_results.get('missing_mandatory_licenses', 0) > 0:
            risk_score += 30
            risk_factors.append('Missing licenses')
        
        # Medium risk factors (+15 points each)
        if validation_results.get('incomplete_documents', False):
            risk_score += 15
            risk_factors.append('Incomplete documents')
        
        if not validation_results.get('transaction_history', False):
            risk_score += 10
            risk_factors.append('No transaction history')
        
        # Low risk indicators (-10 points each)
        if validation_results.get('quality_certifications', 0) > 0:
            risk_score -= 10
        
        if validation_results.get('years_in_business', 0) > 2:
            risk_score -= 10
        
        # Normalize to 0-100
        risk_score = max(0, min(100, risk_score))
        
        if risk_score >= 50:
            risk_level = 'HIGH'
            recommendation = 'Manual NSIC verification required'
        elif risk_score >= 25:
            risk_level = 'MEDIUM'
            recommendation = 'Automated checks + sample verification'
        else:
            risk_level = 'LOW'
            recommendation = 'Auto-approve with periodic audit'
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'risk_factors': risk_factors,
            'recommendation': recommendation
        }
    
    def comprehensive_validation(self, enterprise_data: Dict) -> Dict:
        """Run comprehensive validation on enterprise data with detailed error handling"""
        results = {
            'validation_timestamp': datetime.utcnow().isoformat(),
            'enterprise_name': enterprise_data.get('enterprise_name'),
            'validations': {},
            'compliance_status': 'pending',
            'risk_assessment': {},
            'validation_errors': []  # Track errors for government audit
        }
        
        try:
            # Validate documents with error catching
            try:
                pan_valid, pan_msg = self.validate_pan(enterprise_data.get('pan', ''))
                results['validations']['pan'] = {'valid': pan_valid, 'message': pan_msg}
            except Exception as e:
                results['validations']['pan'] = {'valid': False, 'message': f'PAN validation error: {str(e)}'}
                results['validation_errors'].append(f'PAN: {str(e)}')
            
            try:
                gstin_valid, gstin_msg = self.validate_gstin(
                    enterprise_data.get('gstin', ''),
                    enterprise_data.get('pan', '')
                )
                results['validations']['gstin'] = {'valid': gstin_valid, 'message': gstin_msg}
            except Exception as e:
                results['validations']['gstin'] = {'valid': False, 'message': f'GSTIN validation error: {str(e)}'}
                results['validation_errors'].append(f'GSTIN: {str(e)}')
            
            try:
                udyam_valid, udyam_msg = self.validate_udyam(enterprise_data.get('udyam', ''))
                results['validations']['udyam'] = {'valid': udyam_valid, 'message': udyam_msg}
            except Exception as e:
                results['validations']['udyam'] = {'valid': False, 'message': f'Udyam validation error: {str(e)}'}
                results['validation_errors'].append(f'Udyam: {str(e)}')
            
            try:
                aadhaar_valid, aadhaar_msg = self.validate_aadhaar(enterprise_data.get('aadhaar', ''))
                results['validations']['aadhaar'] = {'valid': aadhaar_valid, 'message': aadhaar_msg}
            except Exception as e:
                results['validations']['aadhaar'] = {'valid': False, 'message': f'Aadhaar validation error: {str(e)}'}
                results['validation_errors'].append(f'Aadhaar: {str(e)}')
            
            try:
                mobile_valid, mobile_msg = self.validate_mobile(enterprise_data.get('mobile', ''))
                results['validations']['mobile'] = {'valid': mobile_valid, 'message': mobile_msg}
            except Exception as e:
                results['validations']['mobile'] = {'valid': False, 'message': f'Mobile validation error: {str(e)}'}
                results['validation_errors'].append(f'Mobile: {str(e)}')
            
            try:
                email_valid, email_msg = self.validate_email(enterprise_data.get('email', ''))
                results['validations']['email'] = {'valid': email_valid, 'message': email_msg}
            except Exception as e:
                results['validations']['email'] = {'valid': False, 'message': f'Email validation error: {str(e)}'}
                results['validation_errors'].append(f'Email: {str(e)}')
            
            # Check sector compliance
            try:
                sector_compliance = self.check_sector_compliance(
                    enterprise_data.get('sector', ''),
                    enterprise_data.get('licenses', [])
                )
                results['validations']['sector_compliance'] = sector_compliance
            except Exception as e:
                results['validations']['sector_compliance'] = {'status': 'error', 'message': str(e)}
                results['validation_errors'].append(f'Sector compliance: {str(e)}')
            
            # Check business type documents
            try:
                business_type_validation = self.validate_business_type(
                    enterprise_data.get('business_type', ''),
                    enterprise_data.get('documents', [])
                )
                results['validations']['business_type'] = business_type_validation
            except Exception as e:
                results['validations']['business_type'] = {'status': 'error', 'message': str(e)}
                results['validation_errors'].append(f'Business type: {str(e)}')
            
            # Calculate risk with safe defaults
            try:
                validation_summary = {
                    'pan_valid': results['validations'].get('pan', {}).get('valid', False),
                    'gstin_pan_mismatch': not results['validations'].get('gstin', {}).get('valid', False) 
                                         and 'mismatch' in results['validations'].get('gstin', {}).get('message', '').lower(),
                    'missing_mandatory_licenses': len(results['validations'].get('sector_compliance', {}).get('missing_licenses', [])),
                    'incomplete_documents': results['validations'].get('business_type', {}).get('status') == 'fail',
                    'quality_certifications': len(enterprise_data.get('certifications', [])),
                    'years_in_business': enterprise_data.get('years_in_business', 0),
                    'transaction_history': enterprise_data.get('transaction_history', False)
                }
                
                results['risk_assessment'] = self.calculate_risk_score(validation_summary)
            except Exception as e:
                results['risk_assessment'] = {
                    'risk_score': 50,  # Default to medium risk on error
                    'risk_level': 'MEDIUM',
                    'risk_factors': [f'Risk calculation error: {str(e)}'],
                    'recommendation': 'Manual review required due to calculation error'
                }
                results['validation_errors'].append(f'Risk calculation: {str(e)}')
            
            # Overall compliance status with error consideration
            pan_valid = results['validations'].get('pan', {}).get('valid', False)
            udyam_valid = results['validations'].get('udyam', {}).get('valid', False)
            sector_valid = results['validations'].get('sector_compliance', {}).get('status') != 'fail'
            
            critical_failures = [
                not pan_valid,
                not udyam_valid,
                not sector_valid
            ]
            
            if len(results['validation_errors']) > 3:
                results['compliance_status'] = 'VALIDATION_ERROR'
                results['rejection_reason'] = f'Too many validation errors ({len(results["validation_errors"])})'
            elif any(critical_failures):
                results['compliance_status'] = 'REJECTED'
                results['rejection_reason'] = 'Critical validation failures detected'
            elif results['risk_assessment'].get('risk_level') == 'HIGH':
                results['compliance_status'] = 'MANUAL_REVIEW'
                results['rejection_reason'] = 'High risk - requires NSIC verification'
            else:
                results['compliance_status'] = 'APPROVED'
        
        except Exception as e:
            # Graceful fallback for unexpected errors
            results['compliance_status'] = 'VALIDATION_ERROR'
            results['validation_errors'].append(f'Critical validation failure: {str(e)}')
            results['risk_assessment'] = {
                'risk_score': 75,
                'risk_level': 'HIGH',
                'risk_factors': ['System error during validation'],
                'recommendation': 'Manual NSIC verification required'
            }
        
        return results

