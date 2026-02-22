"""
SNP (Seller Network Participant) Matching Service
Matches MSMEs to suitable SNPs based on product category, region, and capacity
"""

from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SNPMatcher:
    """
    Matches MSMEs to appropriate Seller Network Participants (SNPs)
    based on product categories and business capabilities
    """
    
    def __init__(self):
        """Initialize with mock SNP database"""
        self.snps = [
            {
                "id": "SNP001",
                "name": "Agri Connect India",
                "specialization": ["Agricultural Products", "Spices & Condiments", "Food & Beverages"],
                "capacity": "High",
                "region": ["South India", "Kerala", "Tamil Nadu", "Karnataka"],
                "ondc_experience": "2 years",
                "active_msmes": 450,
                "rating": 4.5,
                "commission": "8%",
                "support_services": ["Cataloging", "Logistics", "Payment Gateway"]
            },
            {
                "id": "SNP002",
                "name": "Spice Route Traders",
                "specialization": ["Spices & Condiments", "Food & Beverages"],
                "capacity": "Medium",
                "region": ["Kerala", "Karnataka"],
                "ondc_experience": "1.5 years",
                "active_msmes": 180,
                "rating": 4.3,
                "commission": "10%",
                "support_services": ["Cataloging", "Marketing"]
            },
            {
                "id": "SNP003",
                "name": "Textile Bridge",
                "specialization": ["Textiles & Apparel", "Handicrafts"],
                "capacity": "High",
                "region": ["North India", "Gujarat", "Rajasthan"],
                "ondc_experience": "3 years",
                "active_msmes": 600,
                "rating": 4.7,
                "commission": "7%",
                "support_services": ["Cataloging", "Quality Check", "Logistics"]
            },
            {
                "id": "SNP004",
                "name": "Ceramic & Pottery Hub",
                "specialization": ["Ceramics & Pottery", "Handicrafts"],
                "capacity": "Medium",
                "region": ["West India", "Maharashtra"],
                "ondc_experience": "2 years",
                "active_msmes": 220,
                "rating": 4.4,
                "commission": "9%",
                "support_services": ["Cataloging", "Packaging"]
            },
            {
                "id": "SNP005",
                "name": "Metal Works Network",
                "specialization": ["Metal & Metal Products", "Manufacturing"],
                "capacity": "High",
                "region": ["North India", "Punjab", "Haryana"],
                "ondc_experience": "2.5 years",
                "active_msmes": 380,
                "rating": 4.6,
                "commission": "8.5%",
                "support_services": ["Cataloging", "Logistics", "Quality Certification"]
            },
            {
                "id": "SNP006",
                "name": "Leather Goods Collective",
                "specialization": ["Leather & Leather Goods", "Handicrafts"],
                "capacity": "Medium",
                "region": ["South India", "Tamil Nadu"],
                "ondc_experience": "1 year",
                "active_msmes": 150,
                "rating": 4.2,
                "commission": "11%",
                "support_services": ["Cataloging", "Marketing"]
            },
            {
                "id": "SNP007",
                "name": "Furniture Mart India",
                "specialization": ["Furniture", "Handicrafts"],
                "capacity": "High",
                "region": ["Pan India"],
                "ondc_experience": "3 years",
                "active_msmes": 520,
                "rating": 4.8,
                "commission": "7.5%",
                "support_services": ["Cataloging", "Logistics", "Installation"]
            },
            {
                "id": "SNP008",
                "name": "Electronics Trade Network",
                "specialization": ["Electronics", "Manufacturing"],
                "capacity": "High",
                "region": ["South India", "Karnataka", "Telangana"],
                "ondc_experience": "2 years",
                "active_msmes": 410,
                "rating": 4.6,
                "commission": "6%",
                "support_services": ["Cataloging", "Warranty Support", "Logistics"]
            },
            {
                "id": "SNP009",
                "name": "Pharma & Ayurveda Connect",
                "specialization": ["Pharmaceuticals", "Chemical Products"],
                "capacity": "Medium",
                "region": ["West India", "Gujarat", "Maharashtra"],
                "ondc_experience": "2.5 years",
                "active_msmes": 290,
                "rating": 4.5,
                "commission": "9%",
                "support_services": ["Cataloging", "Compliance Check", "Cold Chain"]
            },
            {
                "id": "SNP010",
                "name": "Plastic & Polymer Solutions",
                "specialization": ["Plastics & Polymers", "Manufacturing"],
                "capacity": "Medium",
                "region": ["North India", "Delhi NCR"],
                "ondc_experience": "1.5 years",
                "active_msmes": 200,
                "rating": 4.3,
                "commission": "8%",
                "support_services": ["Cataloging", "Logistics"]
            },
            {
                "id": "SNP011",
                "name": "Paper & Packaging Network",
                "specialization": ["Paper & Paper Products", "Plastics & Polymers"],
                "capacity": "High",
                "region": ["East India", "West Bengal"],
                "ondc_experience": "2 years",
                "active_msmes": 340,
                "rating": 4.4,
                "commission": "8.5%",
                "support_services": ["Cataloging", "Logistics", "Customization"]
            },
            {
                "id": "SNP012",
                "name": "Chemical Industry Alliance",
                "specialization": ["Chemical Products", "Pharmaceuticals"],
                "capacity": "Medium",
                "region": ["West India", "Gujarat"],
                "ondc_experience": "2 years",
                "active_msmes": 180,
                "rating": 4.3,
                "commission": "10%",
                "support_services": ["Cataloging", "Safety Compliance"]
            }
        ]
        
        logger.info(f"SNPMatcher initialized with {len(self.snps)} SNPs")
    
    def match_snp(
        self, 
        product_category: str, 
        region: str = None,
        min_rating: float = 0.0,
        max_results: int = 3
    ) -> List[Dict]:
        """
        Match MSMEs to suitable SNPs based on product category and preferences
        
        Args:
            product_category: MSME product category
            region: Optional region preference
            min_rating: Minimum SNP rating filter
            max_results: Maximum number of SNPs to return
            
        Returns:
            List of matched SNPs with match scores
        """
        
        if not product_category:
            logger.warning("Empty product category provided")
            return []
        
        matches = []
        product_category_lower = product_category.lower()
        
        for snp in self.snps:
            # Check if SNP specializes in this category (fuzzy match)
            category_match = False
            matched_specialization = None
            
            for spec in snp['specialization']:
                spec_lower = spec.lower()
                # Check for partial match in either direction
                if product_category_lower in spec_lower or spec_lower in product_category_lower:
                    category_match = True
                    matched_specialization = spec
                    break
            
            if category_match:
                match_score = 100  # Base score for category match
                
                # Boost score for regional match
                if region and region in snp['region']:
                    match_score += 20
                
                # Boost score based on rating
                match_score += snp['rating'] * 10
                
                # Boost score for high capacity
                if snp['capacity'] == 'High':
                    match_score += 15
                
                # Apply rating filter
                if snp['rating'] >= min_rating:
                    matches.append({
                        **snp,
                        'match_score': round(match_score, 2),
                        'matched_category': matched_specialization,
                        'match_reason': self._generate_match_reason(
                            snp, matched_specialization or product_category, region
                        )
                    })
        
        # Sort by match score (descending)
        matches = sorted(matches, key=lambda x: x['match_score'], reverse=True)
        
        # Return top N matches
        top_matches = matches[:max_results]
        
        logger.info(
            f"Found {len(matches)} SNPs for category '{product_category}', "
            f"returning top {len(top_matches)}"
        )
        
        return top_matches
    
    def _generate_match_reason(
        self, 
        snp: Dict, 
        category: str, 
        region: str = None
    ) -> str:
        """Generate human-readable match explanation"""
        
        reasons = [f"Specializes in {category}"]
        
        if region and region in snp['region']:
            reasons.append(f"operates in {region}")
        
        if snp['capacity'] == 'High':
            reasons.append("high fulfilment capacity")
        
        if snp['rating'] >= 4.5:
            reasons.append(f"excellent rating ({snp['rating']}/5)")
        
        return ", ".join(reasons)
    
    def get_snp_by_id(self, snp_id: str) -> Dict:
        """Get SNP details by ID"""
        for snp in self.snps:
            if snp['id'] == snp_id:
                return snp
        return None
    
    def get_all_snps(self) -> List[Dict]:
        """Get all available SNPs"""
        return self.snps
