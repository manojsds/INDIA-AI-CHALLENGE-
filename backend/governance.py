"""
Governance Layer - Officer Approval, Audit Logging, Compliance
Implements role-based access control, approval workflows, and audit trails
"""

from enum import Enum
from datetime import datetime
from typing import Optional, Dict, List
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UserRole(Enum):
    """User roles in system"""
    MSME = "msme"
    SNP_OFFICER = "snp_officer"
    NSIC_ADMIN = "nsic_admin"
    AUDITOR = "auditor"


class RegistrationStatus(Enum):
    """Registration status lifecycle"""
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"


class AuditAction(Enum):
    """Types of actions logged"""
    REGISTRATION_CREATED = "registration_created"
    CLASSIFICATION_EXECUTED = "classification_executed"
    SNP_MATCHING_EXECUTED = "snp_matching_executed"
    APPROVAL_SUBMITTED = "approval_submitted"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_REJECTED = "approval_rejected"
    ESCALATION_CREATED = "escalation_created"
    DATA_ACCESSED = "data_accessed"
    DATA_DELETED = "data_deleted"


class GovernancePolicy:
    """Data governance and compliance rules"""
    
    # Data retention (months)
    RETENTION_ACTIVE = 24
    RETENTION_AUDIT_LOG = 36
    
    # Classification thresholds
    MIN_CONFIDENCE_AUTO_APPROVE = 0.85  # High confidence = auto approve
    MIN_CONFIDENCE_OFFICER_REVIEW = 0.70  # Medium = officer review
    LOW_CONFIDENCE_THRESHOLD = 0.70  # Low confidence = manual review required
    
    # Approval rules
    REQUIRE_OFFICER_APPROVAL_IF_CONFIDENCE_BELOW = 0.85
    AUTO_ESCALATE_IF_NO_SNP_FOUND = True
    
    @staticmethod
    def should_auto_approve(confidence_score: float) -> bool:
        """High confidence (>85%) can auto-approve"""
        return confidence_score >= GovernancePolicy.MIN_CONFIDENCE_AUTO_APPROVE
    
    @staticmethod
    def requires_officer_review(confidence_score: float) -> bool:
        """Medium confidence requires officer review"""
        return GovernancePolicy.MIN_CONFIDENCE_OFFICER_REVIEW <= confidence_score < GovernancePolicy.MIN_CONFIDENCE_AUTO_APPROVE
    
    @staticmethod
    def is_low_confidence(confidence_score: float) -> bool:
        """Low confidence needs escalation"""
        return confidence_score < GovernancePolicy.LOW_CONFIDENCE_THRESHOLD


class AuditLogger:
    """Comprehensive audit trail system"""
    
    def __init__(self, db):
        self.db = db
        from models import AuditLog
        self.AuditLog = AuditLog
    
    def log_action(self, 
                  action: AuditAction,
                  msme_id: int,
                  user_id: str,
                  user_role: UserRole,
                  details: Dict = None,
                  ip_address: str = None) -> int:
        """Log an action"""
        
        audit_entry = self.AuditLog(
            action=action.value,
            msme_id=msme_id,
            user_id=user_id,
            user_role=user_role.value,
            details=json.dumps(details or {}),
            ip_address=ip_address,
            timestamp=datetime.utcnow()
        )
        
        self.db.add(audit_entry)
        self.db.commit()
        
        logger.info(f"📝 Audit logged: {action.value} for MSME {msme_id} by {user_id}")
        
        return audit_entry.id
    
    def get_audit_trail(self, msme_id: int) -> List[Dict]:
        """Get full audit trail for MSME"""
        
        logs = self.db.query(self.AuditLog).filter_by(msme_id=msme_id).order_by(
            self.AuditLog.timestamp.desc()
        ).all()
        
        return [{
            'id': log.id,
            'action': log.action,
            'user_id': log.user_id,
            'user_role': log.user_role,
            'timestamp': log.timestamp.isoformat(),
            'details': json.loads(log.details) if log.details else {},
            'ip_address': log.ip_address
        } for log in logs]


class ApprovalWorkflow:
    """Officer approval and decision workflow"""
    
    def __init__(self, db, audit_logger):
        self.db = db
        self.audit = audit_logger
        from models import MSMERegistration
        self.MSMERegistration = MSMERegistration
    
    def submit_for_review(self, msme_id: int, officer_id: str, ip_address: str):
        """Submit registration for officer review"""
        
        registration = self.db.query(self.MSMERegistration).filter_by(id=msme_id).first()
        if not registration:
            return {'success': False, 'error': 'Registration not found'}
        
        registration.status = RegistrationStatus.UNDER_REVIEW.value
        registration.reviewed_by = officer_id
        registration.reviewed_at = datetime.utcnow()
        
        self.db.commit()
        
        self.audit.log_action(
            AuditAction.APPROVAL_SUBMITTED,
            msme_id,
            officer_id,
            UserRole.SNP_OFFICER,
            {'confidence_score': registration.confidence_score},
            ip_address
        )
        
        logger.info(f"✓ MSME {msme_id} submitted for review by {officer_id}")
        
        return {'success': True, 'status': RegistrationStatus.UNDER_REVIEW.value}
    
    def approve(self, msme_id: int, officer_id: str, notes: str = "", ip_address: str = None):
        """Officer approves registration"""
        
        registration = self.db.query(self.MSMERegistration).filter_by(id=msme_id).first()
        if not registration:
            return {'success': False, 'error': 'Registration not found'}
        
        registration.status = RegistrationStatus.APPROVED.value
        registration.approved_by = officer_id
        registration.approved_at = datetime.utcnow()
        registration.approval_notes = notes
        
        self.db.commit()
        
        self.audit.log_action(
            AuditAction.APPROVAL_GRANTED,
            msme_id,
            officer_id,
            UserRole.SNP_OFFICER,
            {'notes': notes, 'recommended_snp': registration.recommended_market},
            ip_address
        )
        
        logger.info(f"✓ MSME {msme_id} APPROVED by {officer_id}")
        
        return {'success': True, 'status': RegistrationStatus.APPROVED.value}
    
    def reject(self, msme_id: int, officer_id: str, reason: str, ip_address: str = None):
        """Officer rejects registration"""
        
        registration = self.db.query(self.MSMERegistration).filter_by(id=msme_id).first()
        if not registration:
            return {'success': False, 'error': 'Registration not found'}
        
        registration.status = RegistrationStatus.REJECTED.value
        registration.rejected_by = officer_id
        registration.rejected_at = datetime.utcnow()
        registration.rejection_reason = reason
        
        self.db.commit()
        
        self.audit.log_action(
            AuditAction.APPROVAL_REJECTED,
            msme_id,
            officer_id,
            UserRole.SNP_OFFICER,
            {'reason': reason},
            ip_address
        )
        
        logger.info(f"✗ MSME {msme_id} REJECTED by {officer_id}: {reason}")
        
        return {'success': True, 'status': RegistrationStatus.REJECTED.value}
    
    def escalate(self, msme_id: int, escalation_reason: str, assigned_to: str = None):
        """Escalate for manual review"""
        
        registration = self.db.query(self.MSMERegistration).filter_by(id=msme_id).first()
        if not registration:
            return {'success': False, 'error': 'Registration not found'}
        
        registration.status = RegistrationStatus.ESCALATED.value
        registration.escalation_reason = escalation_reason
        registration.escalated_at = datetime.utcnow()
        if assigned_to:
            registration.escalated_to = assigned_to
        
        self.db.commit()
        
        self.audit.log_action(
            AuditAction.ESCALATION_CREATED,
            msme_id,
            "SYSTEM",
            UserRole.NSIC_ADMIN,
            {'reason': escalation_reason, 'assigned_to': assigned_to},
        )
        
        logger.info(f"⚠ MSME {msme_id} ESCALATED: {escalation_reason}")
        
        return {'success': True, 'status': RegistrationStatus.ESCALATED.value}


class ComplianceValidator:
    """Validate registration against compliance rules"""
    
    @staticmethod
    def validate_registration(registration: Dict) -> Dict:
        """Validate registration data for compliance"""
        
        issues = []
        warnings = []
        
        # Required fields
        if not registration.get('business_name'):
            issues.append("Business name is required")
        
        if not registration.get('product_name'):
            issues.append("Product name is required")
        
        if not registration.get('location'):
            issues.append("Location is required")
        
        # Validation rules
        if registration.get('quantity', 0) <= 0:
            issues.append("Quantity must be greater than 0")
        
        if registration.get('years_experience', 0) < 0:
            issues.append("Years of experience cannot be negative")
        
        # Warnings
        if registration.get('quality_score', 0) < 2:
            warnings.append("Low quality score - may affect SNP matching")
        
        if not registration.get('compliance_certified'):
            warnings.append("Not compliance certified - consider getting certification")
        
        return {
            'is_valid': len(issues) == 0,
            'issues': issues,
            'warnings': warnings
        }


def initialize_governance(db):
    """Initialize governance system"""
    
    logger.info("Initializing governance system...")
    
    # Create tables if needed
    from models import Base
    Base.metadata.create_all(bind=db.get_bind())
    
    logger.info("✓ Governance system initialized")
    
    return {
        'audit': AuditLogger(db),
        'workflow': ApprovalWorkflow(db, AuditLogger(db)),
        'validator': ComplianceValidator(),
        'policy': GovernancePolicy()
    }
