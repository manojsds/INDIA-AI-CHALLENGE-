"""
Capability Scoring System for MSE Assessment
Evaluates enterprise readiness, production capacity, and digital commerce maturity
"""
from typing import Dict, List
import json

class CapabilityScorer:
    def __init__(self):
        self.scoring_weights = {
            'production_capacity': 0.25,
            'digital_readiness': 0.20,
            'quality_certifications': 0.15,
            'financial_stability': 0.15,
            'logistics_capability': 0.15,
            'technology_adoption': 0.10
        }
    
    def score_production_capacity(self, data: Dict) -> Dict:
        """Score production capacity and scalability"""
        score = 0
        factors = []
        
        annual_turnover = data.get('annual_turnover_lakhs', 0)
        production_volume = data.get('monthly_production_volume', 0)
        employees = data.get('employee_count', 0)
        machinery = data.get('machinery_count', 0)
        
        # Turnover scoring (0-30 points)
        if annual_turnover >= 500:
            score += 30
            factors.append('High turnover (>5Cr)')
        elif annual_turnover >= 100:
            score += 20
            factors.append('Medium turnover (1-5Cr)')
        elif annual_turnover >= 10:
            score += 10
            factors.append('Low turnover (<1Cr)')
        
        # Production volume (0-30 points)
        if production_volume >= 10000:
            score += 30
            factors.append('Large scale production')
        elif production_volume >= 1000:
            score += 20
            factors.append('Medium scale production')
        elif production_volume > 0:
            score += 10
            factors.append('Small scale production')
        
        # Workforce (0-20 points)
        if employees >= 50:
            score += 20
            factors.append('Large workforce')
        elif employees >= 10:
            score += 15
            factors.append('Medium workforce')
        elif employees > 0:
            score += 10
            factors.append('Small workforce')
        
        # Machinery/Infrastructure (0-20 points)
        if machinery >= 10:
            score += 20
            factors.append('Well-equipped infrastructure')
        elif machinery >= 5:
            score += 10
            factors.append('Basic infrastructure')
        
        return {
            'score': score,
            'max_score': 100,
            'percentage': score,
            'factors': factors,
            'level': self._get_level(score)
        }
    
    def score_digital_readiness(self, data: Dict) -> Dict:
        """Score digital infrastructure and online presence"""
        score = 0
        factors = []
        
        website = data.get('has_website', False)
        ecommerce = data.get('sells_online', False)
        digital_payment = data.get('accepts_digital_payment', False)
        social_media = data.get('active_on_social_media', False)
        inventory_system = data.get('has_inventory_management', False)
        accounting_software = data.get('uses_accounting_software', False)
        
        if website:
            score += 20
            factors.append('Has business website')
        
        if ecommerce:
            score += 25
            factors.append('Online selling experience')
        
        if digital_payment:
            score += 20
            factors.append('Digital payment enabled')
        
        if social_media:
            score += 15
            factors.append('Active social media presence')
        
        if inventory_system:
            score += 10
            factors.append('Inventory management system')
        
        if accounting_software:
            score += 10
            factors.append('Digital accounting')
        
        return {
            'score': score,
            'max_score': 100,
            'percentage': score,
            'factors': factors,
            'level': self._get_level(score)
        }
    
    def score_quality_certifications(self, data: Dict) -> Dict:
        """Score quality certifications and standards compliance"""
        score = 0
        factors = []
        
        certifications = data.get('certifications', [])
        quality_system = data.get('has_quality_control', False)
        
        # Premium certifications (25 points each)
        premium_certs = ['ISO 9001', 'ISO 22000', 'HACCP', 'GMP', 'WHO-GMP', 'CE Mark']
        for cert in certifications:
            if cert in premium_certs:
                score += 25
                factors.append(f'{cert} certified')
        
        # Standard certifications (15 points each)
        standard_certs = ['FSSAI', 'BIS', 'ISI Mark', 'Organic', 'Handloom Mark', 'Leather Mark']
        for cert in certifications:
            if cert in standard_certs:
                score += 15
                factors.append(f'{cert} certified')
        
        # Quality control system
        if quality_system:
            score += 10
            factors.append('Quality control system in place')
        
        # Cap at 100
        score = min(100, score)
        
        return {
            'score': score,
            'max_score': 100,
            'percentage': score,
            'factors': factors,
            'level': self._get_level(score),
            'certification_count': len(certifications)
        }
    
    def score_financial_stability(self, data: Dict) -> Dict:
        """Score financial health and stability"""
        score = 0
        factors = []
        
        years_in_business = data.get('years_in_business', 0)
        profit_margin = data.get('profit_margin_percent', 0)
        credit_rating = data.get('credit_rating', 'NA')
        bank_loan_repayment = data.get('timely_loan_repayment', None)
        
        # Years in business (0-30 points)
        if years_in_business >= 5:
            score += 30
            factors.append('Established business (5+ years)')
        elif years_in_business >= 2:
            score += 20
            factors.append('Growing business (2-5 years)')
        elif years_in_business >= 1:
            score += 10
            factors.append('New business (1-2 years)')
        
        # Profit margin (0-30 points)
        if profit_margin >= 20:
            score += 30
            factors.append('High profit margin (>20%)')
        elif profit_margin >= 10:
            score += 20
            factors.append('Healthy profit margin (10-20%)')
        elif profit_margin > 0:
            score += 10
            factors.append('Positive profit margin')
        
        # Credit rating (0-25 points)
        rating_scores = {'AAA': 25, 'AA': 20, 'A': 15, 'BBB': 10, 'BB': 5}
        if credit_rating in rating_scores:
            score += rating_scores[credit_rating]
            factors.append(f'Credit rating: {credit_rating}')
        
        # Loan repayment (0-15 points)
        if bank_loan_repayment == True:
            score += 15
            factors.append('Good loan repayment history')
        elif bank_loan_repayment == False:
            score -= 10
            factors.append('Poor loan repayment history')
        
        return {
            'score': max(0, score),
            'max_score': 100,
            'percentage': max(0, score),
            'factors': factors,
            'level': self._get_level(max(0, score))
        }
    
    def score_logistics_capability(self, data: Dict) -> Dict:
        """Score logistics and distribution capabilities"""
        score = 0
        factors = []
        
        delivery_range = data.get('delivery_range', 'Local')
        has_warehouse = data.get('has_warehouse', False)
        cold_chain = data.get('cold_chain_facility', False)
        own_transport = data.get('owns_transport', False)
        packaging_facility = data.get('packaging_facility', False)
        
        # Delivery range (0-40 points)
        range_scores = {
            'International': 40,
            'National': 30,
            'Regional': 20,
            'Local': 10
        }
        score += range_scores.get(delivery_range, 10)
        factors.append(f'{delivery_range} delivery capability')
        
        if has_warehouse:
            score += 20
            factors.append('Warehouse facility available')
        
        if cold_chain:
            score += 15
            factors.append('Cold chain logistics')
        
        if own_transport:
            score += 15
            factors.append('Own transportation')
        
        if packaging_facility:
            score += 10
            factors.append('In-house packaging')
        
        return {
            'score': score,
            'max_score': 100,
            'percentage': score,
            'factors': factors,
            'level': self._get_level(score)
        }
    
    def score_technology_adoption(self, data: Dict) -> Dict:
        """Score technology adoption and innovation"""
        score = 0
        factors = []
        
        automation_level = data.get('automation_level', 'Manual')
        uses_erp = data.get('uses_erp', False)
        digital_catalog = data.get('has_digital_catalog', False)
        barcode_system = data.get('uses_barcode', False)
        data_analytics = data.get('uses_analytics', False)
        
        # Automation level (0-40 points)
        automation_scores = {
            'Fully Automated': 40,
            'Semi-Automated': 30,
            'Partially Automated': 20,
            'Manual': 10
        }
        score += automation_scores.get(automation_level, 10)
        factors.append(f'{automation_level} operations')
        
        if uses_erp:
            score += 20
            factors.append('ERP system implemented')
        
        if digital_catalog:
            score += 15
            factors.append('Digital product catalog')
        
        if barcode_system:
            score += 15
            factors.append('Barcode/RFID system')
        
        if data_analytics:
            score += 10
            factors.append('Data analytics tools')
        
        return {
            'score': score,
            'max_score': 100,
            'percentage': score,
            'factors': factors,
            'level': self._get_level(score)
        }
    
    def calculate_overall_capability(self, enterprise_data: Dict) -> Dict:
        """Calculate comprehensive capability score"""
        
        # Calculate individual component scores
        production = self.score_production_capacity(enterprise_data)
        digital = self.score_digital_readiness(enterprise_data)
        quality = self.score_quality_certifications(enterprise_data)
        financial = self.score_financial_stability(enterprise_data)
        logistics = self.score_logistics_capability(enterprise_data)
        technology = self.score_technology_adoption(enterprise_data)
        
        # Weighted average
        overall_score = (
            production['percentage'] * self.scoring_weights['production_capacity'] +
            digital['percentage'] * self.scoring_weights['digital_readiness'] +
            quality['percentage'] * self.scoring_weights['quality_certifications'] +
            financial['percentage'] * self.scoring_weights['financial_stability'] +
            logistics['percentage'] * self.scoring_weights['logistics_capability'] +
            technology['percentage'] * self.scoring_weights['technology_adoption']
        )
        
        overall_score = round(overall_score, 2)
        
        # Generate recommendations
        recommendations = self._generate_recommendations({
            'production': production,
            'digital': digital,
            'quality': quality,
            'financial': financial,
            'logistics': logistics,
            'technology': technology
        })
        
        # Determine ONDC readiness
        ondc_readiness = self._assess_ondc_readiness(overall_score, {
            'production': production,
            'digital': digital,
            'quality': quality,
            'financial': financial,
            'logistics': logistics,
            'technology': technology
        })
        
        return {
            'overall_score': overall_score,
            'grade': self._get_grade(overall_score),
            'ondc_readiness': ondc_readiness,
            'component_scores': {
                'production_capacity': production,
                'digital_readiness': digital,
                'quality_certifications': quality,
                'financial_stability': financial,
                'logistics_capability': logistics,
                'technology_adoption': technology
            },
            'strengths': self._identify_strengths({
                'production': production,
                'digital': digital,
                'quality': quality,
                'financial': financial,
                'logistics': logistics,
                'technology': technology
            }),
            'improvement_areas': recommendations
        }
    
    def _get_level(self, score: float) -> str:
        """Get capability level from score"""
        if score >= 80:
            return 'Excellent'
        elif score >= 60:
            return 'Good'
        elif score >= 40:
            return 'Average'
        else:
            return 'Needs Improvement'
    
    def _get_grade(self, score: float) -> str:
        """Get overall grade"""
        if score >= 90:
            return 'A+'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B+'
        elif score >= 60:
            return 'B'
        elif score >= 50:
            return 'C+'
        elif score >= 40:
            return 'C'
        else:
            return 'D'
    
    def _assess_ondc_readiness(self, overall_score: float, components: Dict) -> str:
        """Assess ONDC onboarding readiness"""
        digital_score = components['digital']['percentage']
        logistics_score = components['logistics']['percentage']
        
        if overall_score >= 70 and digital_score >= 60 and logistics_score >= 50:
            return 'READY'
        elif overall_score >= 50 and digital_score >= 40:
            return 'NEEDS_TRAINING'
        else:
            return 'NOT_READY'
    
    def _identify_strengths(self, components: Dict) -> List[str]:
        """Identify top strengths"""
        strengths = []
        for name, component in components.items():
            if component['percentage'] >= 70:
                strengths.append(f"{name.replace('_', ' ').title()}: {component['level']}")
        return strengths[:3] if strengths else ['Building capabilities']
    
    def _generate_recommendations(self, components: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        for name, component in components.items():
            if component['percentage'] < 60:
                rec = self._get_component_recommendation(name, component)
                if rec:
                    recommendations.append(rec)
        
        return recommendations[:5] if recommendations else ['Continue maintaining high standards']
    
    def _get_component_recommendation(self, component_name: str, component_data: Dict) -> str:
        """Get specific recommendation for component"""
        recommendations = {
            'production': 'Increase production capacity and workforce',
            'digital': 'Adopt digital tools: website, online payments, inventory system',
            'quality': 'Obtain quality certifications (ISO, FSSAI, BIS)',
            'financial': 'Improve financial documentation and credit rating',
            'logistics': 'Expand delivery range and warehouse facilities',
            'technology': 'Invest in automation and ERP systems'
        }
        return recommendations.get(component_name, '')
