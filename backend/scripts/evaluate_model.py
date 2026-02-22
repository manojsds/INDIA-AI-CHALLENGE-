#!/usr/bin/env python3
"""
Evaluation script for ML Classification Model
Loads validation dataset and generates performance metrics (Accuracy, Precision, Recall, F1)
"""

import json
import os
import sys
from pathlib import Path
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import numpy as np

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add parent directory to path to import ml_classification_service
sys.path.insert(0, str(Path(__file__).parent.parent))

from ml_classification_service import ProductClassifier

# Load environment variables from .env
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.env')


def load_validation_dataset(dataset_path):
    """Load validation products dataset from JSON file"""
    try:
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        validation_data = data.get('validation_data', [])
        print(f"✓ Loaded {len(validation_data)} validation products")
        return validation_data
    except FileNotFoundError:
        print(f"✗ Dataset file not found: {dataset_path}")
        return []
    except json.JSONDecodeError:
        print(f"✗ Invalid JSON format in dataset file")
        return []


def run_evaluation():
    """Run full model evaluation on validation dataset"""
    
    # Initialize classifier
    api_key = os.getenv('HUGGINGFACE_API_KEY')
    if not api_key:
        print("✗ ERROR: HUGGINGFACE_API_KEY not found in .env file")
        return
    
    classifier = ProductClassifier(api_key)
    print(f"✓ Initialized ProductClassifier with model: {classifier.model_id}")
    
    # Load validation dataset
    dataset_path = Path(__file__).parent.parent / 'datasets' / 'validation_products.json'
    validation_data = load_validation_dataset(dataset_path)
    
    if not validation_data:
        print("✗ No validation data loaded")
        return
    
    # Extract descriptions and true categories
    descriptions = [item['description'] for item in validation_data]
    true_categories = [item['true_category'] for item in validation_data]
    
    print(f"\n{'='*70}")
    print(f"EVALUATION START - {len(descriptions)} PRODUCTS")
    print(f"{'='*70}\n")
    
    # Run batch classification
    predictions_raw = classifier.batch_classify(descriptions)
    predicted_categories = [pred['category'] for pred in predictions_raw]
    predicted_confidences = [pred['confidence_score'] for pred in predictions_raw]
    
    # Calculate metrics
    metrics = classifier.get_metrics_report(predictions_raw, true_categories)
    
    # Print detailed results
    print(f"\n{'='*70}")
    print("OVERALL PERFORMANCE METRICS")
    print(f"{'='*70}\n")
    
    print(f"Accuracy:     {metrics['overall_metrics']['accuracy']:.4f} ({metrics['overall_metrics']['accuracy']*100:.2f}%)")
    print(f"Precision:    {metrics['overall_metrics']['macro_precision']:.4f}")
    print(f"Recall:       {metrics['overall_metrics']['macro_recall']:.4f}")
    print(f"F1-Score:     {metrics['overall_metrics']['macro_f1']:.4f}")
    print(f"Total Samples: {metrics['overall_metrics']['total_samples']}")
    
    # Per-category performance
    print(f"\n{'='*70}")
    print("PER-CATEGORY PERFORMANCE")
    print(f"{'='*70}\n")
    
    category_metrics = metrics.get('per_category', {})
    for category in sorted(category_metrics.keys()):
        cat_data = category_metrics[category]
        print(f"{category:30} | P:{cat_data['precision']:.3f} | R:{cat_data['recall']:.3f} | F1:{cat_data['f1']:.3f} | Samples:{cat_data['count']}")
    
    # Confidence distribution
    print(f"\n{'='*70}")
    print("CONFIDENCE DISTRIBUTION")
    print(f"{'='*70}\n")
    
    high_conf = sum(1 for c in predicted_confidences if c > 0.7)
    med_conf = sum(1 for c in predicted_confidences if 0.6 <= c <= 0.7)
    low_conf = sum(1 for c in predicted_confidences if c < 0.6)
    
    print(f"High Confidence (>0.7):   {high_conf:3d} ({high_conf/len(predicted_confidences)*100:.1f}%)")
    print(f"Medium Confidence (0.6-0.7): {med_conf:3d} ({med_conf/len(predicted_confidences)*100:.1f}%)")
    print(f"Low Confidence (<0.6):    {low_conf:3d} ({low_conf/len(predicted_confidences)*100:.1f}%)")
    print(f"Average Confidence:       {np.mean(predicted_confidences):.4f}")
    
    # Detailed sample results
    print(f"\n{'='*70}")
    print("DETAILED PREDICTION RESULTS (First 15 samples)")
    print(f"{'='*70}\n")
    
    for i in range(min(15, len(validation_data))):
        expected = true_categories[i]
        predicted = predicted_categories[i]
        confidence = predicted_confidences[i]
        description = descriptions[i][:60] + "..." if len(descriptions[i]) > 60 else descriptions[i]
        
        status = "✓" if predicted == expected else "✗"
        print(f"{status} [{i+1:2d}] {description}")
        print(f"      Expected: {expected:25} | Predicted: {predicted:25} | Confidence: {confidence:.3f}")
        print()
    
    # Save metrics report
    report_path = Path(__file__).parent.parent / 'evaluation_report.json'
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✓ EVALUATION COMPLETE")
    print(f"Metrics report saved to: evaluation_report.json")
    print(f"{'='*70}\n")
    
    # Return comprehensive metrics dictionary
    return {
        'status': 'success',
        'accuracy': metrics['overall_metrics']['accuracy'],
        'precision': metrics['overall_metrics']['macro_precision'],
        'recall': metrics['overall_metrics']['macro_recall'],
        'f1_score': metrics['overall_metrics']['macro_f1'],
        'total_samples': metrics['overall_metrics']['total_samples'],
        'per_category': category_metrics,
        'predictions': [{
            'description': descriptions[i][:100],
            'true_category': true_categories[i],
            'predicted_category': predicted_categories[i],
            'confidence': predicted_confidences[i],
            'correct': true_categories[i] == predicted_categories[i]
        } for i in range(len(descriptions))]
    }


if __name__ == "__main__":
    print("\n" + "="*70)
    print("INDIAAI MSME AI CLASSIFICATION MODEL EVALUATION")
    print("="*70 + "\n")
    
    result = run_evaluation()
    
    if result and result['status'] == 'success':
        print(f"\n✓ Evaluation successful!")
        print(f"  - Accuracy: {result['accuracy']*100:.2f}%")
        print(f"  - Avg F1-Score: {result['f1_score']:.4f}")
        print(f"  - Total Products Evaluated: {result['total_samples']}")
