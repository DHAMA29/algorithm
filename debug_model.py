from advanced_ml_trainer import AdvancedMLTrainer
import pandas as pd
import numpy as np

trainer = AdvancedMLTrainer()
print(f'Model: {trainer.ensemble_model is not None}')
print(f'Best features: {trainer.best_features}')
print(f'Scaler: {trainer.scaler is not None}')

if trainer.ensemble_model:
    # Use generic features if best_features not available
    if trainer.best_features is None:
        print('\n⚠️  best_features not loaded. Using default features...')
        # Try to infer from model input shape
        try:
            n_features = trainer.ensemble_model.n_features_in_
            print(f'Model expects {n_features} features')
            sample_features = {f'feature_{i}': 0.5 for i in range(n_features)}
        except:
            print('Cannot determine feature count')
            sample_features = None
    else:
        sample_features = {f: 0.5 for f in trainer.best_features}
    
    if sample_features:
        try:
            result = trainer.predict(sample_features)
            print(f'Prediction test: {result}')
        except Exception as e:
            print(f'Error: {e}')
