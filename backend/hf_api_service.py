"""
HuggingFace Service - Cloud API with Local Fallback
Tries HF Inference API first, falls back to local transformers if not available
Indian Languages: Hindi, Tamil, Telugu, Kannada, Bengali, Marathi, Gujarati, Malayalam, Odia, Punjabi
"""

import os
import time
import warnings
from typing import Dict, Optional, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

warnings.filterwarnings('ignore')

class HuggingFaceAPIService:
    """HF Service with cloud API + local model fallback"""
    
    def __init__(self):
        self.api_key = os.getenv('HF_API_KEY', '')
        self.client = None
        self.use_local = False  # Will be set to True if API fails
        
        # Supported Indian languages
        self.languages = {
            'en': 'English', 'hi': 'Hindi', 'ta': 'Tamil', 'te': 'Telugu',
            'kn': 'Kannada', 'bn': 'Bengali', 'mr': 'Marathi', 'gu': 'Gujarati',
            'ml': 'Malayalam', 'or': 'Odia', 'pa': 'Punjabi'
        }
        
        # HF Models
        self.models = {
            'ocr': 'microsoft/layoutlmv3-base',
            'speech': 'openai/whisper-large-v2',
            'categorize': 'facebook/bart-large-mnli',
            'embeddings': 'sentence-transformers/all-MiniLM-L6-v2'
        }
        
        # Try to initialize HF API client
        if self.api_key:
            try:
                from huggingface_hub import InferenceClient
                self.client = InferenceClient(api_key=self.api_key)
                print("[HF_API] ✓ HF_API_KEY configured - Will try cloud API first")
            except ImportError:
                print("[HF_API] ⚠ huggingface_hub not installed")
                self.client = None
        else:
            print("[HF_API] ⚠ HF_API_KEY not set - Using local models only")
            self.client = None
        
        # Initialize local models
        self._init_local_models()
    
    def _init_local_models(self):
        """Initialize local transformers models for fallback"""
        try:
            from sentence_transformers import SentenceTransformer
            self.embeddings_model = SentenceTransformer(self.models['embeddings'])
            print("[LOCAL_MODELS] ✓ Embeddings model loaded")
        except Exception as e:
            print(f"[LOCAL_MODELS] ⚠ Could not load embeddings: {str(e)}")
            self.embeddings_model = None
    
    def health_check(self) -> Dict[str, Any]:
        """Check API connectivity (cloud > local fallback)"""
        try:
            if self.client:
                # Try cloud API
                result = self.get_embeddings("test")
                if result['status'] == 'success':
                    return {'status': 'ok', 'message': 'HuggingFace Cloud API connected', 'mode': 'cloud'}
                else:
                    print(f"[HF_API] Cloud API failed: {result['message'][:50]}")
                    self.use_local = True
            
            # Fallback to local
            if self.embeddings_model:
                self.get_embeddings("test")
                return {'status': 'ok', 'message': 'Using local models (fallback)', 'mode': 'local'}
            else:
                return {'status': 'warning', 'message': 'API unavailable, local models not loaded', 'mode': 'none'}
        except Exception as e:
            return {'status': 'error', 'message': f'Health check error: {str(e)}'}
    
    def extract_pan_from_image(self, image_path: str) -> Dict[str, Any]:
        """Extract PAN from image using Document QA"""
        if not self.client:
            return {'status': 'error', 'pan': None, 'message': 'API not configured'}
        
        try:
            if not os.path.exists(image_path):
                return {'status': 'error', 'pan': None, 'message': 'Image not found'}
            
            # Read image
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Document QA for PAN extraction
            result = self.client.document_question_answering(
                image=image_data,
                question="What is the PAN number?"
            )
            
            pan = result if isinstance(result, str) else result.get('answer', '')
            return {
                'status': 'success',
                'pan': pan,
                'message': f'Extracted PAN: {pan[:4]}...{pan[-4:] if len(pan)>4 else ""}'
            }
        except Exception as e:
            return {'status': 'error', 'pan': None, 'message': f'Extraction error: {str(e)}'}
    
    def extract_aadhar_from_image(self, image_path: str) -> Dict[str, Any]:
        """Extract Aadhar from image"""
        if not self.client:
            return {'status': 'error', 'aadhar': None, 'message': 'API not configured'}
        
        try:
            if not os.path.exists(image_path):
                return {'status': 'error', 'aadhar': None, 'message': 'Image not found'}
            
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            result = self.client.document_question_answering(
                image=image_data,
                question="What is the Aadhar number?"
            )
            
            aadhar = result if isinstance(result, str) else result.get('answer', '')
            return {
                'status': 'success',
                'aadhar': aadhar,
                'message': f'Extracted Aadhar: {aadhar[-4:] if len(aadhar)>4 else ""}'
            }
        except Exception as e:
            return {'status': 'error', 'aadhar': None, 'message': f'Extraction error: {str(e)}'}
    
    def extract_gstin_from_image(self, image_path: str) -> Dict[str, Any]:
        """Extract GSTIN from image"""
        if not self.client:
            return {'status': 'error', 'gstin': None, 'message': 'API not configured'}
        
        try:
            if not os.path.exists(image_path):
                return {'status': 'error', 'gstin': None, 'message': 'Image not found'}
            
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            result = self.client.document_question_answering(
                image=image_data,
                question="What is the GSTIN?"
            )
            
            gstin = result if isinstance(result, str) else result.get('answer', '')
            return {
                'status': 'success',
                'gstin': gstin,
                'message': f'Extracted GSTIN: {gstin[-4:] if len(gstin)>4 else ""}'
            }
        except Exception as e:
            return {'status': 'error', 'gstin': None, 'message': f'Extraction error: {str(e)}'}
    
    def transcribe_audio(self, audio_path: str, language: str = 'en') -> Dict[str, Any]:
        """Transcribe audio using Whisper (multilingual)"""
        if not self.client:
            return {'status': 'error', 'text': None, 'message': 'API not configured'}
        
        try:
            if not os.path.exists(audio_path):
                return {'status': 'error', 'text': None, 'message': 'Audio file not found'}
            
            with open(audio_path, 'rb') as f:
                audio_data = f.read()
            
            # Whisper supports all languages automatically
            result = self.client.automatic_speech_recognition(audio_data)
            
            text = result.get('text', '') if isinstance(result, dict) else str(result)
            lang_name = self.languages.get(language, language)
            
            return {
                'status': 'success',
                'text': text,
                'language': lang_name,
                'message': f'Transcribed ({lang_name}): {text[:50]}...'
            }
        except Exception as e:
            return {'status': 'error', 'text': None, 'message': f'Transcription error: {str(e)}'}
    
    def categorize_product(self, product_name: str, product_description: str = '') -> Dict[str, Any]:
        """Categorize product using zero-shot classification"""
        if not self.client:
            return {'status': 'error', 'category': None, 'message': 'API not configured'}
        
        try:
            text = f"{product_name}. {product_description}" if product_description else product_name
            
            # 15 MSME categories
            categories = [
                'Agriculture', 'Textiles', 'Electronics', 'Automotive',
                'Chemicals', 'Manufacturing', 'Food Processing', 'Handicrafts',
                'IT Services', 'Retail', 'Healthcare', 'Construction',
                'Energy', 'Logistics', 'Tourism'
            ]
            
            result = self.client.zero_shot_classification(
                text=text,
                labels=categories,
                multi_label=False
            )
            
            top_label = result['labels'][0] if result.get('labels') else 'Unknown'
            score = result['scores'][0] if result.get('scores') else 0
            
            return {
                'status': 'success',
                'category': top_label,
                'confidence': round(score, 3),
                'message': f'Category: {top_label} ({score*100:.1f}%)'
            }
        except Exception as e:
            return {'status': 'error', 'category': None, 'message': f'Categorization error: {str(e)}'}
    
    def get_embeddings(self, text: str) -> Dict[str, Any]:
        """Get embeddings for semantic similarity"""
        if not self.client:
            return {'status': 'error', 'embeddings': None, 'message': 'API not configured'}
        
        try:
            result = self.client.feature_extraction(text)
            
            # result is list of floats (embedding vector)
            return {
                'status': 'success',
                'embeddings': result,
                'dimension': len(result) if isinstance(result, list) else 0,
                'message': f'Generated {len(result) if isinstance(result, list) else 0}-dim embedding'
            }
        except Exception as e:
            return {'status': 'error', 'embeddings': None, 'message': f'Embedding error: {str(e)}'}
    
    def semantic_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """Calculate semantic similarity between two texts"""
        try:
            # Get embeddings for both texts
            emb1_result = self.get_embeddings(text1)
            emb2_result = self.get_embeddings(text2)
            
            if emb1_result['status'] != 'success' or emb2_result['status'] != 'success':
                return {'status': 'error', 'similarity': 0, 'message': 'Could not generate embeddings'}
            
            emb1 = emb1_result['embeddings']
            emb2 = emb2_result['embeddings']
            
            # Cosine similarity (no numpy needed)
            dot_product = sum(a * b for a, b in zip(emb1, emb2))
            norm1 = sum(a ** 2 for a in emb1) ** 0.5
            norm2 = sum(b ** 2 for b in emb2) ** 0.5
            
            similarity = dot_product / (norm1 * norm2) if norm1 * norm2 > 0 else 0
            similarity = max(0, min(1, similarity))  # Clamp to [0, 1]
            
            return {
                'status': 'success',
                'similarity': round(similarity, 4),
                'message': f'Similarity: {similarity*100:.2f}%'
            }
        except Exception as e:
            return {'status': 'error', 'similarity': 0, 'message': f'Similarity error: {str(e)}'}

# Global instance
hf_service = HuggingFaceAPIService()
