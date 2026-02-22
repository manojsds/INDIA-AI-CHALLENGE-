"""
Custom Product Classifier Service
Uses the trained product_classifier.pkl model
Fast, lightweight, no internet required
"""

import pickle
import numpy as np
import os
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CustomProductClassifier:
    """Wrapper for trained custom classifier"""
    
    def __init__(self, model_path='models/product_classifier.pkl'):
        self.model_path = model_path
        self.scaler = None
        self.model = None
        self.category_map = {}
        self.reverse_category_map = {}
        self.categories = []
        self.feature_dim = 768
        self.is_loaded = False
        
        # Try to load model
        self.load_model()
    
    def load_model(self):
        """Load pre-trained model from pickle file"""
        if not os.path.exists(self.model_path):
            logger.error(f"❌ Trained model not found: {self.model_path}")
            logger.error("Please run: python train_product_classifier.py")
            return False
        
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.scaler = model_data['scaler']
            self.model = model_data['model']
            self.category_map = model_data['category_map']
            self.reverse_category_map = model_data['reverse_category_map']
            self.categories = model_data['categories']
            if hasattr(self.scaler, 'n_features_in_'):
                self.feature_dim = int(self.scaler.n_features_in_)
            else:
                self.feature_dim = int(model_data.get('feature_dim', 768))
            self.is_loaded = True
            
            logger.info(f"✅ Custom classifier loaded: {len(self.categories)} categories")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to load model: {e}")
            return False
    
    def get_simple_embeddings(self, text: str) -> np.ndarray:
        """Generate embeddings (same as training)"""
        stop_words = {'the', 'a', 'an', 'is', 'and', 'or', 'in', 'of', 'to', 'for', 'with', 'from'}
        words = [w.lower() for w in text.split() if w.lower() not in stop_words and len(w) > 2]
        
        features = []
        
        # Text length features
        features.append(len(text))
        features.append(len(words))
        features.append(len(text.split()))
        
        # Character features
        features.append(text.count(' '))
        features.append(text.count(','))
        features.append(text.count('-'))
        
        # Word features
        avg_word_len = np.mean([len(w) for w in words]) if words else 0
        features.append(avg_word_len)
        
        # Keyword-based features with WEIGHTED scoring
        # Higher weights for more specific categories
        category_keywords = {
            "Agricultural Products": (["crop", "farm", "agriculture", "produce", "grain", "rice", "wheat", "pulses", "potato", "onion", "vegetable", "veggie", "harvest"], 2.0),
            "Textiles & Apparel": (["fabric", "cloth", "saree", "shirt", "garment", "textile", "weaving", "cotton", "silk", "apparel", "garment"], 2.0),
            "Food & Beverages": (["food", "beverage", "drink", "spice", "honey", "ghee", "oil", "extract", "powder", "seasoning", "processed"], 1.5),
            "Manufacturing": (["manufacture", "produce", "industrial", "factory", "machine", "component", "production"], 1.5),
            "Electronics": (["electronic", "electric", "motor", "component", "device", "equipment", "circuit", "charger", "digital"], 1.5),
            "Handicrafts": (["handcraft", "handmade", "artisan", "art", "sculpture", "showpiece", "decorative", "craft", "carved"], 1.5),
            "Spices & Condiments": (["spice", "chilli", "pepper", "turmeric", "cumin", "cinnamon", "cardamom", "clove", "powder"], 2.5),
            "Leather & Leather Goods": (["leather", "shoe", "bag", "wallet", "belt", "tanning", "footwear", "jacket"], 2.0),
            "Pharmaceuticals": (["pharmaceutical", "tablet", "syrup", "medicine", "health", "supplement", "vitamin", "cream", "ointment"], 2.0),
            "Metal & Metal Products": (["metal", "steel", "iron", "aluminum", "galvanized", "utensil", "cookware", "stainless"], 1.5),
            "Ceramics & Pottery": (["ceramic", "pottery", "tile", "porcelain", "earthenware", "vase", "bowl", "pot", "terracotta"], 1.5),
            "Paper & Paper Products": (["paper", "cardboard", "carton", "box", "packaging", "wrap", "sheet", "pulp"], 1.5),
            "Plastics & Polymers": (["plastic", "polymer", "polyethylene", "pet", "bottle", "container", "bag", "polypropylene"], 1.5),
            "Furniture": (["furniture", "chair", "table", "sofa", "cabinet", "wardrobe", "bed", "stool"], 1.5),
            "Chemical Products": (["chemical", "acid", "base", "fertilizer", "pesticide", "cleaner", "polish", "solvent"], 1.5)
        }
        
        text_lower = text.lower()
        for category in self.categories:
            if category in category_keywords:
                keywords, weight = category_keywords[category]
                keyword_count = sum(weight for kw in keywords if kw in text_lower)
                features.append(keyword_count)
            else:
                features.append(0)
        
        # Pad or trim to expected feature dimension
        target_dim = self.feature_dim or 768
        while len(features) < target_dim:
            features.append(0)
        return np.array(features[:target_dim])
    
    def classify_product(self, product_description: str) -> Dict:
        """
        Classify product using trained model
        
        Returns:
            {
                "success": bool,
                "category": str,
                "confidence_score": float,
                "confidence_level": str,
                "alternative_category": str,
                "alternative_score": float,
                "model": "custom_trained"
            }
        """
        if not self.is_loaded:
            return {
                "success": False,
                "error": "Model not loaded",
                "category": None,
                "confidence_score": 0.0
            }
        
        if not product_description or len(product_description.strip()) == 0:
            return {
                "success": False,
                "error": "Empty product description",
                "category": None,
                "confidence_score": 0.0
            }
        
        try:
            # Generate embeddings
            embedding = self.get_simple_embeddings(product_description)
            
            # Normalize using saved scaler
            embedding_normalized = self.scaler.transform(embedding.reshape(1, -1))
            
            # Predict using kNN
            distances = np.linalg.norm(self.model['embeddings'] - embedding_normalized, axis=1)
            k = self.model['k']
            nearest_indices = np.argsort(distances)[:k]
            nearest_labels = self.model['labels'][nearest_indices]
            nearest_distances = distances[nearest_indices]
            
            # Vote with weighted confidence
            label_counts = np.bincount(nearest_labels)
            pred_label = label_counts.argmax()
            
            # Calculate confidence based on voting and distance
            vote_ratio = label_counts[pred_label] / k
            avg_distance = np.mean(nearest_distances[nearest_labels == pred_label])
            
            # Confidence score (higher vote ratio + lower distance = higher confidence)
            confidence_score = min(0.95, vote_ratio * (1.0 / (1.0 + avg_distance)))
            
            # Get category name
            category = self.reverse_category_map.get(pred_label, "Other")
            
            # Find alternative category (second most voted)
            label_counts[pred_label] = 0  # Zero out winner
            if label_counts.max() > 0:
                alt_label = label_counts.argmax()
                alt_category = self.reverse_category_map.get(alt_label, "Other")
                alt_score = label_counts[alt_label] / k
            else:
                alt_category = None
                alt_score = 0.0
            
            # Confidence level
            if confidence_score >= 0.75:
                confidence_level = "High"
            elif confidence_score >= 0.60:
                confidence_level = "Medium"
            else:
                confidence_level = "Low"
            
            return {
                "success": True,
                "category": category,
                "confidence_score": round(float(confidence_score), 3),
                "confidence_level": confidence_level,
                "alternative_category": alt_category,
                "alternative_score": round(float(alt_score), 3) if alt_score > 0 else 0.0,
                "model": "custom_trained_knn",
                "neighbors_used": k
            }
        
        except Exception as e:
            logger.error(f"Classification error: {e}")
            return {
                "success": False,
                "error": str(e),
                "category": None,
                "confidence_score": 0.0
            }
    
    def classify(self, product_description: str) -> Dict:
        """Alias for classify_product for backward compatibility"""
        return self.classify_product(product_description)

# Global instance
_classifier_instance = None

def get_classifier():
    """Get singleton classifier instance"""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = CustomProductClassifier()
    return _classifier_instance
