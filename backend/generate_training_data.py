"""
ML Dataset Generator for SNP Matching
Creates 1000 synthetic but realistic MSME-SNP training samples
Based on your existing data patterns and TEAM initiative requirements
"""

import json
import random
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MSMETrainingDataGenerator:
    """Generate realistic MSME-SNP dataset for supervised learning"""
    
    def __init__(self):
        # Product taxonomy (from your classification.py)
        self.products = {
            "Agricultural Products": ["rice", "wheat", "millets", "pulses", "groundnut", "sugarcane", "cotton", "coconut"],
            "Spices & Condiments": ["chilli", "turmeric", "black pepper", "cumin", "coriander", "cardamom", "cinnamon"],
            "Food & Beverages": ["honey", "jaggery", "flour", "oil", "ghee", "dairy products", "pickles"],
            "Textiles & Apparel": ["cotton fabric", "silk saree", "wool sweater", "handloom cloth", "embroidered fabric"],
            "Handicrafts": ["wooden handicrafts", "metal crafts", "clay pottery", "reed work", "bamboo products"],
            "Manufacturing": ["machine parts", "automotive components", "electrical equipment", "pipes", "fasteners"],
            "Electronics": ["solar panels", "LED lights", "cables", "connectors", "electronic components"],
            "Leather & Leather Goods": ["leather bags", "leather belts", "leather jackets", "footwear"],
            "Ceramics & Pottery": ["ceramic tiles", "pottery items", "clay art", "decorative items"],
            "Furniture": ["wooden furniture", "metal furniture", "upholstered furniture", "kitchen furniture"]
        }
        
        # SNPs with specializations (from your snp_matching_service.py)
        self.snps = {
            "SNP001": {"name": "Agri Connect India", "specialization": ["Agricultural Products", "Spices & Condiments"], "region": ["South", "East"]},
            "SNP002": {"name": "Spice Route Traders", "specialization": ["Spices & Condiments", "Food & Beverages"], "region": ["South"]},
            "SNP003": {"name": "Textile Bridge", "specialization": ["Textiles & Apparel"], "region": ["North", "West"]},
            "SNP004": {"name": "Ceramic & Pottery Hub", "specialization": ["Ceramics & Pottery", "Handicrafts"], "region": ["West"]},
            "SNP005": {"name": "Metal Works Network", "specialization": ["Manufacturing"], "region": ["North", "Central"]},
            "SNP006": {"name": "Leather Goods Collective", "specialization": ["Leather & Leather Goods"], "region": ["South"]},
            "SNP007": {"name": "Electronics Hub", "specialization": ["Electronics"], "region": ["North", "West"]},
            "SNP008": {"name": "Furniture Mart", "specialization": ["Furniture"], "region": ["All"]}
        }
        
        self.regions = ["North", "South", "West", "East", "Central"]
    
    def generate_sample(self, sample_id: int) -> Dict:
        """Generate single realistic MSME sample"""
        
        # Select product category and product
        category = random.choice(list(self.products.keys()))
        product = random.choice(self.products[category])
        
        # Find suitable SNPs for this category
        suitable_snps = [snp_id for snp_id, snp_info in self.snps.items()
                        if category in snp_info['specialization']]
        
        # Best match (ground truth)
        best_snp = random.choice(suitable_snps) if suitable_snps else "SNP001"
        
        # MSME characteristics
        region = random.choice(self.regions)
        experience_years = random.randint(0, 20)
        employees = random.choice([5, 15, 30, 50, 75, 100, 150, 200, 250])
        annual_turnover_lakhs = random.randint(5, 500)
        quantity_kg = random.randint(10, 50000)
        quality_score = random.randint(2, 5) if experience_years > 5 else random.randint(1, 4)
        compliance_status = 1 if experience_years > 2 else random.randint(0, 1)
        digital_literacy = 2 if experience_years > 8 else (1 if experience_years > 3 else 0)
        
        # SNP matching outcome (success = 1, failure = 0)
        # Success rate increases with experience, compliance, digital literacy
        success_probability = 0.5
        success_probability += (experience_years / 20) * 0.2  # Experience helps
        success_probability += compliance_status * 0.15       # Compliance helps
        success_probability += (digital_literacy / 2) * 0.15  # Digital literacy helps
        
        # Make probability realistic
        success_probability = min(success_probability, 0.95)
        success = 1 if random.random() < success_probability else 0
        
        return {
            "msme_id": sample_id,
            "product_category": category,
            "product_name": product,
            "best_snp": best_snp,
            "success": success,
            "region": region,
            "years_experience": experience_years,
            "employee_count": employees,
            "annual_turnover_lakhs": annual_turnover_lakhs,
            "quantity_kg": quantity_kg,
            "quality_score": quality_score,
            "compliance_certified": compliance_status,
            "digital_literacy": digital_literacy,
            "created_at": (datetime.now() - timedelta(days=random.randint(1, 730))).isoformat()
        }
    
    def generate_dataset(self, size: int = 1000) -> List[Dict]:
        """Generate full dataset"""
        logger.info(f"Generating {size} MSME training samples...")
        
        dataset = []
        for i in range(1, size + 1):
            sample = self.generate_sample(i)
            dataset.append(sample)
            
            if i % 100 == 0:
                logger.info(f"  Generated {i}/{size} samples")
        
        logger.info(f"✅ Dataset generation complete: {size} samples")
        return dataset
    
    def analyze_and_save(self, dataset: List[Dict], output_file: str):
        """Analyze dataset and save to JSON"""
        
        logger.info("Analyzing dataset...")
        
        total = len(dataset)
        successful = sum(1 for d in dataset if d['success'] == 1)
        success_rate = (successful / total) * 100 if total > 0 else 0
        
        # Statistics
        categories = {}
        regions_count = {}
        for sample in dataset:
            cat = sample['product_category']
            categories[cat] = categories.get(cat, 0) + 1
            reg = sample['region']
            regions_count[reg] = regions_count.get(reg, 0) + 1
        
        avg_experience = np.mean([d['years_experience'] for d in dataset])
        avg_employees = np.mean([d['employee_count'] for d in dataset])
        avg_turnover = np.mean([d['annual_turnover_lakhs'] for d in dataset])
        
        analysis = {
            "total_samples": total,
            "successful_matches": successful,
            "failed_matches": total - successful,
            "success_rate_percent": round(success_rate, 2),
            "statistics": {
                "avg_years_experience": round(avg_experience, 2),
                "avg_employee_count": round(avg_employees, 1),
                "avg_annual_turnover_lakhs": round(avg_turnover, 2)
            },
            "category_distribution": categories,
            "regional_distribution": regions_count
        }
        
        # Save
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        output_data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "dataset_name": "MSME-SNP Matching Training Dataset",
                "purpose": "Train Random Forest model for SNP matching",
                "size": total,
                "analysis": analysis,
                "split_info": {
                    "total": total,
                    "train": int(total * 0.7),
                    "test": int(total * 0.3)
                }
            },
            "data": dataset
        }
        
        with open(output_file, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        logger.info(f"✅ Dataset saved to {output_file}")
        logger.info(f"\n📊 Dataset Analysis:")
        logger.info(f"   Total samples: {total}")
        logger.info(f"   Successful matches: {successful} ({success_rate:.1f}%)")
        logger.info(f"   Failed matches: {total - successful}")
        logger.info(f"   Avg experience: {avg_experience:.1f} years")
        logger.info(f"   Avg employees: {avg_employees:.0f}")
        logger.info(f"   Avg turnover: ₹{avg_turnover:.1f} lakhs")
        logger.info(f"\n📈 Category Distribution:")
        for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            logger.info(f"   {cat}: {count} samples")
        
        return analysis


def main():
    """Generate dataset"""
    generator = MSMETrainingDataGenerator()
    dataset = generator.generate_dataset(size=1000)
    analysis = generator.analyze_and_save(
        dataset,
        "backend/training_data/msme_snp_dataset.json"
    )


if __name__ == "__main__":
    main()
