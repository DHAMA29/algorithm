from advanced_ml_trainer import AdvancedMLTrainer
import pandas as pd
import numpy as np

trainer = AdvancedMLTrainer()
if trainer.ensemble_model and trainer.best_features:
    print(f'Model loaded. Testing {len(trainer.best_features)} features...')
    
    # Create sample features
    sample_features = {f: np.random.random() * 100 for f in trainer.best_features}
    sample_features['rsi'] = 45
    sample_features['momentum'] = 0.01
    
    # Make 10 predictions
    print('\nMaking 10 predictions on random data:')
    buy_count = 0
    sell_count = 0
    
    for i in range(10):
        pred = trainer.predict(sample_features)
        prediction_val = pred['prediction']
        confidence = pred['confidence']
        
        if prediction_val == 1:
            buy_count += 1
            print(f'  {i+1}. BUY (conf: {confidence*100:.1f}%)')
        else:
            sell_count += 1
            print(f'  {i+1}. SELL (conf: {confidence*100:.1f}%)')
    
    print(f'\n📊 BUY: {buy_count}  /  SELL: {sell_count}')
    if buy_count == 0:
        print('❌ Model predicts ONLY SELL signals!')
        print('\nThis explains why there are 0 trades.')
else:
    print('❌ Model not loaded properly')
