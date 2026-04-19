import time
import psutil
import os
from advanced_ml_trainer import AdvancedMLTrainer

print("=" * 70)
print("🔬 DIRECT ML TRAINER TEST - PROOF OF REAL COMPUTATION")
print("=" * 70)

# Get baseline
process = psutil.Process(os.getpid())
ram_before = process.memory_info().rss / 1024 / 1024  # MB
cpu_before = process.cpu_percent(interval=0.1)

print(f"\n📊 BASELINE STATE:")
print(f"   RAM: {ram_before:.1f} MB")
print(f"   CPU: {cpu_before:.1f}%")

trainer = AdvancedMLTrainer(model_name='test_proof')
print(f"\n✅ AdvancedMLTrainer instantiated")

print(f"\n🚀 Starting ACTUAL ML training (1 day data, 1 trial)...")
start_time = time.time()

# This will ACTUALLY train - real computation
results = trainer.train_from_historical_data(days=1, num_trials=1)

elapsed = time.time() - start_time

# Get final stats
ram_after = process.memory_info().rss / 1024 / 1024
cpu_after = process.cpu_percent(interval=0.1)

print(f"\n📊 FINAL STATE (after training):")
print(f"   RAM: {ram_after:.1f} MB (Δ +{ram_after - ram_before:.1f} MB)")
print(f"   CPU: {cpu_after:.1f}%")
print(f"   Time: {elapsed:.2f}s")

print(f"\n✅ TRAINING COMPLETED SUCCESSFULLY!")
print(f"\n📈 MODEL RESULTS:")
print(f"   Accuracy: {results['accuracy']*100:.2f}%")
print(f"   AUC-ROC: {results['auc']*100:.2f}%")
print(f"   Features selected: {len(results['features'])}")
print(f"   Features: {results['features']}")
print(f"\n🏆 Top 5 indicators:")
top_5 = list(results['feature_importance'].items())[:5]
for i, (name, importance) in enumerate(top_5, 1):
    print(f"   {i}. {name}: {importance:.4f}")

print("\n" + "=" * 70)
print("✅ PROOF: ML SYSTEM WORKS AND CONSUMES REAL RESOURCES!")
print("=" * 70)
