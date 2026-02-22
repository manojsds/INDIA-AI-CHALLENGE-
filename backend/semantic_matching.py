"""
Semantic Similarity Matching Service
Uses sentence-transformers for embedding-based MSE-SNP matching
Lightweight multilingual model for production deployment
"""

import numpy as np
from typing import List, Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import sentence-transformers
try:
    from sentence_transformers import SentenceTransformer
    TRANSFORMERS_AVAILABLE = True
    logger.info("✅ sentence-transformers library available")
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("⚠️ sentence-transformers not installed. Install with: pip install sentence-transformers")


class SemanticMatcher:
    """
    Semantic similarity matching using sentence embeddings
    Model: paraphrase-multilingual-MiniLM-L12-v2 (420MB, supports 50+ languages)
    """
    
    def __init__(self, model_name='paraphrase-multilingual-MiniLM-L12-v2'):
        """
        Initialize semantic matcher
        
        Args:
            model_name: HuggingFace model identifier
        """
        self.model_name = model_name
        self.model = None
        self.is_loaded = False
        
        if TRANSFORMERS_AVAILABLE:
            self._load_model()
    
    def _load_model(self):
        """Load pre-trained sentence transformer model"""
        try:
            logger.info(f"Loading semantic model: {self.model_name}...")
            self.model = SentenceTransformer(self.model_name)
            self.is_loaded = True
            logger.info(f"✅ Semantic model loaded successfully (384-dim embeddings)")
        except Exception as e:
            logger.error(f"❌ Failed to load semantic model: {e}")
            self.is_loaded = False
    
    def get_embedding(self, text: str) -> np.ndarray:
        """
        Generate semantic embedding for text
        
        Args:
            text: Input text
            
        Returns:
            384-dimensional embedding vector
        """
        if not self.is_loaded:
            logger.warning("Semantic model not loaded, returning zero vector")
            return np.zeros(384)
        
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            return np.zeros(384)
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Similarity score (0-1, where 1 is identical)
        """
        # Normalize vectors
        vec1_norm = vec1 / (np.linalg.norm(vec1) + 1e-10)
        vec2_norm = vec2 / (np.linalg.norm(vec2) + 1e-10)
        
        # Calculate cosine similarity
        similarity = np.dot(vec1_norm, vec2_norm)
        
        # Clip to [0, 1] range
        similarity = max(0.0, min(1.0, float(similarity)))
        
        return similarity
    
    def match_mse_to_snps(
        self,
        mse_product_description: str,
        snp_candidates: List[Dict]
    ) -> List[Tuple[Dict, float]]:
        """
        Match MSE product to SNP candidates using semantic similarity
        
        Args:
            mse_product_description: MSE product description text
            snp_candidates: List of SNP dictionaries with 'name', 'category_supported', etc.
            
        Returns:
            List of (snp_dict, semantic_score) tuples, sorted by similarity
        """
        if not self.is_loaded:
            logger.warning("Semantic matching unavailable - returning empty results")
            return [(snp, 0.0) for snp in snp_candidates]
        
        # Generate MSE embedding
        mse_embedding = self.get_embedding(mse_product_description)
        
        # Calculate similarity with each SNP
        results = []
        for snp in snp_candidates:
            # Create SNP capability description from available fields
            snp_description = self._create_snp_description(snp)
            snp_embedding = self.get_embedding(snp_description)
            
            # Calculate similarity
            similarity = self.cosine_similarity(mse_embedding, snp_embedding)
            
            results.append((snp, similarity))
        
        # Sort by similarity (descending)
        results.sort(key=lambda x: x[1], reverse=True)
        
        return results
    
    def _create_snp_description(self, snp: Dict) -> str:
        """
        Create a text description of SNP capabilities for embedding
        
        Args:
            snp: SNP dictionary
            
        Returns:
            Text description
        """
        parts = []
        
        # Add SNP name
        if snp.get('name'):
            parts.append(snp['name'])
        
        # Add category support
        if snp.get('category_supported'):
            parts.append(f"Specializes in {snp['category_supported']}")
        
        # Add location
        if snp.get('location'):
            parts.append(f"Located in {snp['location']}")
        
        if snp.get('state'):
            parts.append(snp['state'])
        
        # Join all parts
        description = " ".join(parts)
        
        return description if description else "General marketplace"
    
    def calculate_semantic_score(
        self,
        mse_product: str,
        mse_category: str,
        snp_name: str,
        snp_category: str,
        snp_location: str = ""
    ) -> Dict:
        """
        Calculate semantic similarity score between MSE and SNP
        
        Args:
            mse_product: MSE product description
            mse_category: MSE product category
            snp_name: SNP name
            snp_category: SNP category specialization
            snp_location: SNP location
            
        Returns:
            Dictionary with semantic_score and details
        """
        if not self.is_loaded:
            return {
                'semantic_score': 0.0,
                'semantic_available': False,
                'reason': 'Semantic model not loaded'
            }
        
        # Create descriptions
        mse_text = f"{mse_product} in {mse_category} category"
        snp_text = f"{snp_name} specializes in {snp_category}"
        if snp_location:
            snp_text += f" located in {snp_location}"
        
        # Generate embeddings
        mse_emb = self.get_embedding(mse_text)
        snp_emb = self.get_embedding(snp_text)
        
        # Calculate similarity
        similarity = self.cosine_similarity(mse_emb, snp_emb)
        
        return {
            'semantic_score': round(similarity, 4),
            'semantic_available': True,
            'confidence_level': 'High' if similarity > 0.8 else 'Medium' if similarity > 0.6 else 'Low'
        }


# Global instance
semantic_matcher = SemanticMatcher()


def get_semantic_matcher() -> SemanticMatcher:
    """Get global semantic matcher instance"""
    return semantic_matcher


# Convenience function for direct use
def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate semantic similarity between two texts
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score (0-1)
    """
    matcher = get_semantic_matcher()
    if not matcher.is_loaded:
        return 0.0
    
    emb1 = matcher.get_embedding(text1)
    emb2 = matcher.get_embedding(text2)
    
    return matcher.cosine_similarity(emb1, emb2)
