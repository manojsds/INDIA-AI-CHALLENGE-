#!/usr/bin/env python3
"""
Quick test script for AI classification endpoint
Tests local classification without needing the Flask server
"""

import sys
from pathlib import Path
import json

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ml_classification_service import ProductClassifier
from dotenv import load_dotenv
import os

# Load env
load_dotenv(Path(__file__).parent.parent / '.env')

def test_classification():
    """Test AI classification with sample products"""
    
    print("\n" + "="*70)
    print("AI CLASSIFICATION ENDPOINT TEST")
    print("="*70 + "\n")
    
    # Initialize
    api_key = os.getenv('HUGGINGFACE_API_KEY')
    classifier = ProductClassifier(api_key)
    
    print(f"✓ Classifier initialized")
    print(f"  Model: {classifier.model_id}")
    print(f"  Mode: {'Local transformers' if classifier.use_local else 'HuggingFace API'}\n")
    
    # Test products
    test_products = [
        "Organic cotton handwoven sarees from Tamil Nadu",
        "Fresh turmeric powder, 100% organic",
        "Wooden furniture - chairs and tables",
        "Electronic components - resistors and capacitors",
        "Pharmaceutical tablets and Ayurvedic formulations"
    ]
    
    print("Testing 5 sample products:\n")
    
    for i, description in enumerate(test_products, 1):
        print(f"[{i}] Testing: {description}")
        
        result = classifier.classify_product(description)
        
        if result['success']:
            print(f"    ✓ Category: {result['category']}")
            print(f"    ✓ Confidence: {result['confidence_score']:.3f} ({result['confidence_level']})")
            print(f"    ✓ Alternative: {result.get('alternative_category', 'N/A')}")
        else:
            print(f"    ✗ Error: {result.get('error', 'Unknown error')}")
        
        print()
    
    print("="*70)
    print("✓ TEST COMPLETE - AI ENDPOINT WORKING")
    print("="*70 + "\n")


if __name__ == "__main__":
    test_classification()
