"""
AI Product Classification Service
Uses HuggingFace zero-shot classification for MSME product categorization
Model: facebook/bart-large-mnli (1.52GB local cache)
Stage 1 PoC Implementation - LOCAL MODEL PRIORITIZED
"""

import json
from typing import Dict, List
from datetime import datetime
import logging
import os
import sys

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import transformers directly - this is REQUIRED for zero-shot classification
try:
    from transformers import pipeline
    logger.info("✓ Transformers library loaded successfully")
except ImportError as e:
    logger.error(f"✗ CRITICAL: Transformers not installed. Run: pip install transformers torch")
    sys.exit(1)

class ProductClassifier:
    """
    Product classification using local HuggingFace BART-Large-MNLI model
    Pre-trained on Natural Language Inference, uses zero-shot classification
    Model loaded from local cache (~1.52GB)
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize classifier with LOCAL PRETRAINED model
        Model folder: ~/.cache/huggingface/hub/models--facebook--bart-large-mnli
        
        Args:
            api_key: (deprecated, not used - local model always available)
        """
        self.api_key = api_key
        self.model_id = "facebook/bart-large-mnli"
        self.use_local = True
        self.classifier = None
        
        logger.info(f"[INIT] Loading local pretrained model: {self.model_id}")
        try:
            # Load local model from cache
            # HuggingFace automatically uses ~/.cache/huggingface/hub/
            self.classifier = pipeline(
                "zero-shot-classification", 
                model=self.model_id,
                device=-1  # CPU mode (-1 = CPU, 0+ = GPU index)
            )
            logger.info(f"✓ Successfully loaded local model: {self.model_id}")
            logger.info(f"✓ Model location: {os.path.expanduser('~')}/.cache/huggingface/hub/models--facebook--bart-large-mnli")
        except Exception as e:
            logger.error(f"✗ FAILED to load local model: {e}")
            logger.error("Please ensure transformers and torch are installed: pip install transformers torch")
            self.classifier = None
            raise
        
        # MSME Product Categories (15 categories from TEAM initiative)
        self.categories = [
            "Agricultural Products",
            "Textiles & Apparel",
            "Food & Beverages",
            "Manufacturing",
            "Electronics",
            "Handicrafts",
            "Spices & Condiments",
            "Leather & Leather Goods",
            "Pharmaceuticals",
            "Metal & Metal Products",
            "Ceramics & Pottery",
            "Paper & Paper Products",
            "Furniture",
            "Plastics & Polymers",
            "Chemical Products"
        ]
        
        logger.info(f"✓ ProductClassifier ready with {len(self.categories)} categories")
    
    def classify_product(
        self, 
        product_description: str,
        multi_class: bool = False
    ) -> Dict:
        """
        Classify a product description into 15 MSME categories using LOCAL MODEL
        
        Args:
            product_description: Text description of the product
            multi_class: If True, return multiple classifications
            
        Returns:
            Dict with classification results, confidence score, and explanation
        """
        
        if not product_description or len(product_description.strip()) == 0:
            return {
                "success": False,
                "error": "Empty product description",
                "category": None,
                "confidence_score": 0.0
            }
        
        if not self.classifier:
            return {
                "success": False,
                "error": "Model not loaded",
                "category": None,
                "confidence_score": 0.0
            }
        
        try:
            logger.info(f"[CLASSIFY] Processing: {product_description[:60]}...")
            
            # Run zero-shot classification using LOCAL model
            result = self.classifier(
                product_description,
                candidate_labels=self.categories,
                hypothesis_template="This product belongs to the {} category."
            )
            
            labels = result.get("labels", [])
            scores = result.get("scores", [])
            
            if not labels or not scores:
                logger.error("Invalid classification result")
                return {
                    "success": False,
                    "error": "Invalid classification result",
                    "category": None,
                    "confidence_score": 0.0
                }
            
            # Extract primary and secondary predictions
            top_category = labels[0]
            top_score = float(scores[0])
            secondary_category = labels[1] if len(labels) > 1 else None
            secondary_score = float(scores[1]) if len(scores) > 1 else 0.0
            
            # Determine confidence level
            if top_score >= 0.7:
                confidence_level = "High"
            elif top_score >= 0.6:
                confidence_level = "Medium"
            else:
                confidence_level = "Low"
            
            # Build explanation
            keywords = self._extract_keywords(product_description, top_category)
            explanation = f"Product identified as {top_category} with {confidence_level.lower()} confidence ({top_score*100:.1f}%) based on keywords: {keywords}"
            
            logger.info(f"✓ Classification: {top_category} ({top_score:.3f})")
            
            return {
                "success": True,
                "category": top_category,
                "confidence_score": top_score,
                "confidence_level": confidence_level,
                "alternative_category": secondary_category,
                "alternative_score": secondary_score,
                "explanation": explanation,
                "all_scores": {label: float(score) for label, score in zip(labels, scores)},
                "model": "facebook/bart-large-mnli (local)",
                "timestamp": datetime.now().isoformat(),
                "model_type": "zero-shot-classification"
            }
        
        except Exception as e:
            logger.error(f"✗ Classification error: {str(e)}")
            return {
                "success": False,
                "error": f"Classification failed: {str(e)}",
                "category": None,
                "confidence_score": 0.0
            }
    
            if top_score > 0.8:
                confidence_level = "High"
            elif top_score > 0.6:
                confidence_level = "Medium"
            else:
                confidence_level = "Low"
            
            # Build response
    
    def _extract_keywords(self, text: str, category: str) -> str:
        """Extract relevant keywords from product description"""
        text_lower = text.lower()
        keywords = []
        
        # Category-specific keywords for better explanation
        category_keywords = {
            "Agricultural Products": ["crop", "farm", "agriculture", "grain", "rice", "wheat", "pulses"],
            "Textiles & Apparel": ["fabric", "cloth", "saree", "garment", "textile", "cotton", "silk"],
            "Food & Beverages": ["food", "beverage", "drink", "honey", "ghee", "oil", "extract"],
            "Manufacturing": ["manufacture", "produce", "industrial", "factory", "component"],
            "Electronics": ["electronic", "electric", "motor", "device", "equipment", "circuit"],
            "Handicrafts": ["handcraft", "handmade", "artisan", "art", "sculpture", "decorative"],
            "Spices & Condiments": ["spice", "chilli", "pepper", "turmeric", "cumin", "cinnamon"],
            "Leather & Leather Goods": ["leather", "shoe", "bag", "wallet", "belt", "footwear"],
            "Pharmaceuticals": ["pharmaceutical", "tablet", "medicine", "health", "supplement", "vitamin"],
            "Metal & Metal Products": ["metal", "steel", "iron", "aluminum", "utensil", "cookware"],
            "Ceramics & Pottery": ["ceramic", "pottery", "tile", "porcelain", "vase", "bowl"],
            "Paper & Paper Products": ["paper", "cardboard", "carton", "box", "packaging"],
            "Furniture": ["furniture", "chair", "table", "sofa", "cabinet", "bed", "stool"],
            "Plastics & Polymers": ["plastic", "polymer", "bottle", "container", "bag"],
            "Chemical Products": ["chemical", "acid", "fertilizer", "pesticide", "cleaner"]
        }
        
        kw_list = category_keywords.get(category, [])
        for kw in kw_list:
            if kw in text_lower:
                keywords.append(kw)
        
        return ", ".join(keywords[:3]) if keywords else "description analysis"
    
    def batch_classify(self, descriptions: List[str]) -> List[Dict]:
        """
        Classify multiple products (for evaluation/metrics)
        
        Args:
            descriptions: List of product descriptions
            
        Returns:
            List of classification results
        """
        results = []
        for i, desc in enumerate(descriptions):
            result = self.classify_product(desc)
            results.append(result)
            if (i + 1) % 10 == 0:
                logger.info(f"[BATCH] Processed {i + 1}/{len(descriptions)} products")
        return results
    
    def get_metrics_report(self, predictions: List[Dict], ground_truth: List[str]) -> Dict:
        """
        Calculate evaluation metrics (Accuracy, Precision, Recall, F1)
        
        Args:
            predictions: List of predictions from classify_product
            ground_truth: List of ground truth categories
            
        Returns:
            Metrics dictionary with overall_metrics and per_category
        """
        
        if len(predictions) != len(ground_truth):
            raise ValueError("Predictions and ground truth must have same length")
        
        # Extract predicted categories
        predicted_categories = [p.get("category") for p in predictions]
        
        # Calculate overall metrics
        correct = sum(1 for pred, true in zip(predicted_categories, ground_truth) if pred == true)
        accuracy = correct / len(ground_truth) if len(ground_truth) > 0 else 0
        
        # Per-category metrics
        category_metrics = {}
        for category in self.categories:
            tp = sum(1 for pred, true in zip(predicted_categories, ground_truth) 
                    if pred == category and true == category)
            fp = sum(1 for pred, true in zip(predicted_categories, ground_truth) 
                    if pred == category and true != category)
            fn = sum(1 for pred, true in zip(predicted_categories, ground_truth) 
                    if pred != category and true == category)
            
            count = sum(1 for true in ground_truth if true == category)
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            category_metrics[category] = {
                "true_positives": tp,
                "false_positives": fp,
                "false_negatives": fn,
                "count": count,
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1": round(f1, 4)
            }
        
        # Macro-averaged metrics (only for classes that appear in ground truth)
        active_categories = [cat for cat in self.categories if category_metrics[cat]["count"] > 0]
        precisions = [category_metrics[cat]["precision"] for cat in active_categories]
        recalls = [category_metrics[cat]["recall"] for cat in active_categories]
        f1_scores = [category_metrics[cat]["f1"] for cat in active_categories]
        
        macro_precision = sum(precisions) / len(precisions) if precisions else 0
        macro_recall = sum(recalls) / len(recalls) if recalls else 0
        macro_f1 = sum(f1_scores) / len(f1_scores) if f1_scores else 0
        
        return {
            "overall_metrics": {
                "accuracy": round(accuracy, 4),
                "macro_precision": round(macro_precision, 4),
                "macro_recall": round(macro_recall, 4),
                "macro_f1": round(macro_f1, 4),
                "total_samples": len(ground_truth),
                "correct_predictions": correct
            },
            "per_category": category_metrics
        }
