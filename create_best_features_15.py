import json
import os

# The scaler was trained with 15 features
# Use the most important ones from technical indicators

best_15_features = [
    'rsi',
    'macd',
    'macd_signal',
    'macd_histogram',
    'bb_position',
    'atr',
    'volume_ma_ratio',
    'momentum_5',
    'momentum_10',
    'stoch_k',
    'stoch_d',
    'cci',
    'adx',
    'roc',
    'obv'
]

# Save to best_features.json
MODEL_PATH = 'ml_models'
os.makedirs(MODEL_PATH, exist_ok=True)

features_file = f'{MODEL_PATH}/best_features.json'
with open(features_file, 'w') as f:
    json.dump(best_15_features, f, indent=2)

print(f"✅ Saved {len(best_15_features)} best_features to {features_file}")
for i, f in enumerate(best_15_features, 1):
    print(f"  {i}. {f}")
