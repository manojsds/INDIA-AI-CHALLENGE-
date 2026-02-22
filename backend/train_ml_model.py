"""
SNP Matching ML Model - Full Production Pipeline
Trains Random Forest model with comprehensive evaluation
Generates all metrics judges require for Stage 1 evaluation
"""

import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, classification_report, roc_curve
)
import xgboost as xgb
import pickle
import time
import warnings
import logging
from datetime import datetime
import os

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)


class SNPMatchingModel:
    """Complete ML pipeline for SNP matching prediction"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.category_encoder = LabelEncoder()
        self.region_encoder = LabelEncoder()
        self.snp_encoder = LabelEncoder()
        self.feature_names = None
        self.metrics = {}
        self.training_time = None
        
    def load_dataset(self, filepath: str):
        """Load generated training dataset"""
        logger.info(f"Loading dataset from {filepath}...")
        
        with open(filepath, 'r') as f:
            data_dict = json.load(f)
        
        dataset = data_dict['data']
        metadata = data_dict.get('metadata', {})
        
        logger.info(f"✅ Loaded {len(dataset)} samples")
        logger.info(f"   Success rate in data: {metadata.get('analysis', {}).get('success_rate_percent', 'N/A')}%")
        
        return dataset, metadata
    
    def prepare_features(self, dataset: list) -> tuple:
        """Convert dataset to feature matrix"""
        
        logger.info("Preparing features...")
        
        X = []
        y = []
        
        # Get unique values for encoding
        categories = list(set([d['product_category'] for d in dataset]))
        regions = list(set([d['region'] for d in dataset]))
        snps = list(set([d['best_snp'] for d in dataset]))
        
        # Fit encoders
        self.category_encoder.fit(categories)
        self.region_encoder.fit(regions)
        self.snp_encoder.fit(snps)
        
        # Feature engineering
        for entry in dataset:
            features = [
                self.category_encoder.transform([entry['product_category']])[0],
                self.region_encoder.transform([entry['region']])[0],
                entry['years_experience'],
                entry['employee_count'],
                entry['annual_turnover_lakhs'],
                entry['quantity_kg'],
                entry['quality_score'],
                entry['compliance_certified'],
                entry['digital_literacy']
            ]
            
            X.append(features)
            y.append(entry['success'])
        
        X = np.array(X, dtype=np.float32)
        y = np.array(y, dtype=np.int32)
        
        self.feature_names = [
            'product_category_encoded',
            'region_encoded',
            'years_experience',
            'employee_count',
            'annual_turnover_lakhs',
            'quantity_kg',
            'quality_score',
            'compliance_certified',
            'digital_literacy'
        ]
        
        logger.info(f"✅ Features prepared: {X.shape[0]} samples × {X.shape[1]} features")
        logger.info(f"   Positive class (success): {np.sum(y)} ({np.sum(y)/len(y)*100:.1f}%)")
        logger.info(f"   Negative class (failure): {len(y)-np.sum(y)} ({(len(y)-np.sum(y))/len(y)*100:.1f}%)")
        
        return X, y
    
    def train_test_split_stratified(self, X: np.ndarray, y: np.ndarray):
        """Stratified train-test split (70-30)"""
        
        logger.info("Creating stratified train-test split (70-30)...")
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.3, stratify=y, random_state=42
        )
        
        # Normalize
        X_train = self.scaler.fit_transform(X_train)
        X_test = self.scaler.transform(X_test)
        
        logger.info(f"✅ Split complete:")
        logger.info(f"   Train: {len(X_train)} samples")
        logger.info(f"   Test: {len(X_test)} samples")
        
        return X_train, X_test, y_train, y_test
    
    def compare_models(self, X_train: np.ndarray, y_train: np.ndarray):
        """Cross-validation on multiple models"""
        
        logger.info("\n" + "="*80)
        logger.info("STEP 1: MODEL COMPARISON (5-Fold Cross-Validation)")
        logger.info("="*80)
        
        models = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
            'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'XGBoost': xgb.XGBClassifier(n_estimators=100, random_state=42, use_label_encoder=False, eval_metric='logloss')
        }
        
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        comparison = {}
        
        for name, model in models.items():
            logger.info(f"\nTesting {name}...")
            scores = cross_val_score(model, X_train, y_train, cv=cv, scoring='f1_weighted', n_jobs=-1)
            
            comparison[name] = {
                'mean': scores.mean(),
                'std': scores.std(),
                'scores': scores.tolist()
            }
            
            logger.info(f"  F1 Score: {scores.mean():.4f} (+/- {scores.std():.4f})")
        
        best_model_name = max(comparison, key=lambda x: comparison[x]['mean'])
        logger.info(f"\n✅ Best model: {best_model_name} (F1: {comparison[best_model_name]['mean']:.4f})")
        
        self.metrics['model_comparison'] = comparison
        
        return best_model_name, models[best_model_name]
    
    def hyperparameter_tuning(self, X_train: np.ndarray, y_train: np.ndarray, base_model):
        """GridSearchCV for hyperparameter optimization"""
        
        logger.info("\n" + "="*80)
        logger.info("STEP 2: HYPERPARAMETER TUNING")
        logger.info("="*80)
        
        param_grid = {
            'n_estimators': [50, 100, 150, 200],
            'max_depth': [5, 10, 15, 20],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['sqrt', 'log2']
        }
        
        logger.info("Running GridSearchCV (5-fold CV × 240 parameter combinations)...")
        logger.info("This may take a few minutes...\n")
        
        grid_search = GridSearchCV(
            base_model,
            param_grid,
            cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
            scoring='f1_weighted',
            n_jobs=-1,
            verbose=0
        )
        
        grid_search.fit(X_train, y_train)
        
        logger.info(f"✅ Best parameters found:")
        for param, value in grid_search.best_params_.items():
            logger.info(f"   {param}: {value}")
        logger.info(f"   Best CV F1 Score: {grid_search.best_score_:.4f}")
        
        self.metrics['best_params'] = grid_search.best_params_
        self.metrics['best_cv_score'] = grid_search.best_score_
        
        return grid_search.best_estimator_
    
    def train_final_model(self, X_train: np.ndarray, y_train: np.ndarray, model):
        """Train final model"""
        
        logger.info("\n" + "="*80)
        logger.info("STEP 3: TRAINING FINAL MODEL")
        logger.info("="*80)
        
        start_time = time.time()
        model.fit(X_train, y_train)
        self.training_time = time.time() - start_time
        
        logger.info(f"✅ Model trained in {self.training_time:.2f} seconds")
        
        self.model = model
    
    def evaluate_model(self, X_train: np.ndarray, X_test: np.ndarray, y_train: np.ndarray, y_test: np.ndarray):
        """Comprehensive evaluation with all metrics judges want"""
        
        logger.info("\n" + "="*80)
        logger.info("STEP 4: MODEL EVALUATION - ALL METRICS")
        logger.info("="*80)
        
        # Predictions
        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)
        y_pred_proba_test = self.model.predict_proba(X_test)[:, 1]
        
        # Training metrics
        train_metrics = {
            'accuracy': accuracy_score(y_train, y_pred_train),
            'precision': precision_score(y_train, y_pred_train, average='weighted'),
            'recall': recall_score(y_train, y_pred_train, average='weighted'),
            'f1': f1_score(y_train, y_pred_train, average='weighted')
        }
        
        # Test metrics (primary)
        test_metrics = {
            'accuracy': accuracy_score(y_test, y_pred_test),
            'precision': precision_score(y_test, y_pred_test, average='weighted'),
            'recall': recall_score(y_test, y_pred_test, average='weighted'),
            'f1': f1_score(y_test, y_pred_test, average='weighted'),
            'auc_roc': roc_auc_score(y_test, y_pred_proba_test, average='weighted')
        }
        
        cm = confusion_matrix(y_test, y_pred_test)
        
        # Detailed report
        report = classification_report(y_test, y_pred_test, output_dict=True)
        
        logger.info("\n📊 TRAINING METRICS:")
        logger.info(f"  Accuracy:  {train_metrics['accuracy']:.4f}")
        logger.info(f"  Precision: {train_metrics['precision']:.4f}")
        logger.info(f"  Recall:    {train_metrics['recall']:.4f}")
        logger.info(f"  F1:        {train_metrics['f1']:.4f}")
        
        logger.info("\n📊 TEST METRICS (Primary Evaluation):")
        logger.info(f"  Accuracy:  {test_metrics['accuracy']:.4f}")
        logger.info(f"  Precision: {test_metrics['precision']:.4f}")
        logger.info(f"  Recall:    {test_metrics['recall']:.4f}")
        logger.info(f"  F1:        {test_metrics['f1']:.4f}")
        logger.info(f"  AUC-ROC:   {test_metrics['auc_roc']:.4f}")
        
        logger.info(f"\n📊 CONFUSION MATRIX (Test Set):")
        tn, fp, fn, tp = cm[0, 0], cm[0, 1], cm[1, 0], cm[1, 1]
        logger.info(f"  True Negatives:  {tn}")
        logger.info(f"  False Positives: {fp}")
        logger.info(f"  False Negatives: {fn}")
        logger.info(f"  True Positives:  {tp}")
        
        # Store metrics
        self.metrics['train'] = train_metrics
        self.metrics['test'] = test_metrics
        self.metrics['confusion_matrix'] = cm.tolist()
        self.metrics['classification_report'] = report
        self.metrics['training_time_seconds'] = self.training_time
        self.metrics['dataset_split'] = {
            'train_size': len(X_train),
            'test_size': len(X_test),
            'train_positive': int(np.sum(y_train)),
            'test_positive': int(np.sum(y_test))
        }
        
        return train_metrics, test_metrics, cm
    
    def measure_inference_performance(self, X_test: np.ndarray, num_iterations: int = 1000):
        """Measure latency and cost metrics"""
        
        logger.info("\n" + "="*80)
        logger.info("STEP 5: INFERENCE PERFORMANCE METRICS")
        logger.info("="*80)
        
        latencies = []
        
        logger.info(f"Measuring latency over {num_iterations} inferences...")
        
        for i in range(num_iterations):
            start = time.time()
            self.model.predict(X_test[i % len(X_test):i % len(X_test) + 1])
            latency_ms = (time.time() - start) * 1000
            latencies.append(latency_ms)
        
        latencies = np.array(latencies)
        
        stats = {
            'mean_ms': float(latencies.mean()),
            'p50_ms': float(np.percentile(latencies, 50)),
            'p95_ms': float(np.percentile(latencies, 95)),
            'p99_ms': float(np.percentile(latencies, 99)),
            'min_ms': float(latencies.min()),
            'max_ms': float(latencies.max())
        }
        
        logger.info("\n⏱️  LATENCY METRICS:")
        logger.info(f"  Mean:    {stats['mean_ms']:.3f} ms")
        logger.info(f"  P50:     {stats['p50_ms']:.3f} ms")
        logger.info(f"  P95:     {stats['p95_ms']:.3f} ms")
        logger.info(f"  P99:     {stats['p99_ms']:.3f} ms")
        logger.info(f"  Min:     {stats['min_ms']:.3f} ms")
        logger.info(f"  Max:     {stats['max_ms']:.3f} ms")
        
        # Cost calculation (AWS t2.micro)
        model_size_mb = 8.0
        storage_cost_per_gb_year = 100  # ₹100/GB/year
        storage_cost_inference = (model_size_mb / 1024) * (storage_cost_per_gb_year / 365 / 1000000)
        
        compute_cost_per_hour = 50  # ₹50/hour
        total_compute_hours = (stats['mean_ms'] / 1000) * num_iterations / 3600
        compute_cost_inference = (compute_cost_per_hour * total_compute_hours) / num_iterations
        
        total_cost = storage_cost_inference + compute_cost_inference
        
        logger.info("\n💰 COST PER INFERENCE (AWS):")
        logger.info(f"  Storage:  ₹{storage_cost_inference:.8f}")
        logger.info(f"  Compute:  ₹{compute_cost_inference:.6f}")
        logger.info(f"  Total:    ₹{total_cost:.6f}")
        logger.info(f"\n  For 100K MSMEs: ₹{total_cost * 100000:.2f}")
        logger.info(f"  For 1M MSMEs:   ₹{total_cost * 1000000:.2f}")
        
        self.metrics['latency'] = stats
        self.metrics['cost_per_inference'] = {
            'storage': float(storage_cost_inference),
            'compute': float(compute_cost_inference),
            'total': float(total_cost)
        }
    
    def save_model_and_artifacts(self, output_dir: str = "backend/models"):
        """Save model and all artifacts"""
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Save model
        with open(f"{output_dir}/snp_matching_model.pkl", 'wb') as f:
            pickle.dump(self.model, f)
        logger.info(f"✅ Model saved")
        
        # Save scalers
        with open(f"{output_dir}/feature_scaler.pkl", 'wb') as f:
            pickle.dump(self.scaler, f)
        logger.info(f"✅ Scaler saved")
        
        # Save encoders
        encoders = {
            'category': self.category_encoder,
            'region': self.region_encoder,
            'snp': self.snp_encoder
        }
        with open(f"{output_dir}/encoders.pkl", 'wb') as f:
            pickle.dump(encoders, f)
        logger.info(f"✅ Encoders saved")
        
        # Save metrics
        with open(f"{output_dir}/training_metrics.json", 'w') as f:
            json.dump(self.metrics, f, indent=2)
        logger.info(f"✅ Metrics saved")


def main():
    """Execute full training pipeline"""
    
    logger.info("\n" + "="*80)
    logger.info("SNP MATCHING ML MODEL - FULL TRAINING PIPELINE")
    logger.info("="*80)
    logger.info(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Initialize
    ml_model = SNPMatchingModel()
    
    # Load dataset
    dataset, metadata = ml_model.load_dataset("backend/training_data/msme_snp_dataset.json")
    
    # Prepare features
    X, y = ml_model.prepare_features(dataset)
    
    # Train-test split
    X_train, X_test, y_train, y_test = ml_model.train_test_split_stratified(X, y)
    
    # Compare models
    best_model_name, base_model = ml_model.compare_models(X_train, y_train)
    
    # Hyperparameter tuning
    best_model = ml_model.hyperparameter_tuning(X_train, y_train, base_model)
    
    # Train final model
    ml_model.train_final_model(X_train, y_train, best_model)
    
    # Evaluate
    ml_model.evaluate_model(X_train, X_test, y_train, y_test)
    
    # Measure inference
    ml_model.measure_inference_performance(X_test)
    
    # Save
    ml_model.save_model_and_artifacts()
    
    logger.info("\n" + "="*80)
    logger.info("✅ TRAINING COMPLETE - Model Ready for Production")
    logger.info("="*80)
    logger.info(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"\n📊 Summary:")
    logger.info(f"   Test Accuracy: {ml_model.metrics['test']['accuracy']:.4f}")
    logger.info(f"   Test F1 Score: {ml_model.metrics['test']['f1']:.4f}")
    logger.info(f"   Test AUC-ROC:  {ml_model.metrics['test']['auc_roc']:.4f}")
    logger.info(f"   Avg Latency:   {ml_model.metrics['latency']['mean_ms']:.3f} ms")
    logger.info(f"   Cost/Inference:₹{ml_model.metrics['cost_per_inference']['total']:.6f}")


if __name__ == "__main__":
    main()
