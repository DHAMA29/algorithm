import json
import os
from data_generator import HistoricalDataGenerator

# Generate sample data to get feature names
print("Generating sample data to extract feature names...")
generator = HistoricalDataGenerator(days=10)
generator.generate_realistic_ohlcv("BTCUSDT", start_price=50000)
generator.add_technical_indicators()

# Get all columns except OHLCV
features = [col for col in generator.df.columns if col not in ['open', 'high', 'low', 'close', 'volume']]

print(f"\n✅ Found {len(features)} technical indicators/features:")
for i, f in enumerate(features, 1):
    print(f"  {i}. {f}")

# Save to best_features.json
MODEL_PATH = 'ml_models'
os.makedirs(MODEL_PATH, exist_ok=True)

features_file = f'{MODEL_PATH}/best_features.json'
with open(features_file, 'w') as f:
    json.dump(features, f, indent=2)

print(f"\n✅ Saved to {features_file}")
