from advanced_ml_trainer import AdvancedMLTrainer
import time

trainer = AdvancedMLTrainer()
if trainer.ensemble_model:
    print('Testing with VERY RELAXED filters...')
    start = time.time()
    result = trainer.run_backtest(days=100, verbose=False)
    elapsed = time.time() - start
    print(f'\n✅ Backtest completed in {elapsed:.1f}s')
    print(f'📊 TRADES: {result.get("total_trades")}')
    print(f'🎯 Wins: {result.get("wins")}, Losses: {result.get("losses")}')
    print(f'💰 P&L: {result.get("total_pnl")}')
else:
    print('❌ Model not loaded')
