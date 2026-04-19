#!/usr/bin/env python
"""
Manual ML model training script
"""

import sys
from database import init_db, get_trades_history
from ml_engine import learning_engine

def main():
    print("\n" + "="*50)
    print("  MEXC TRADING BOT - ML MODEL TRAINER")
    print("="*50 + "\n")
    
    # Initialize DB
    try:
        init_db()
        print("✅ Database initialized\n")
    except Exception as e:
        print(f"❌ Database error: {e}")
        return
    
    # Get stats
    trades = get_trades_history()
    print(f"📊 Total trades in database: {len(trades)}")
    print(f"   Minimum for training: 20 trades\n")
    
    if len(trades) < 20:
        print("⚠️  Not enough trades for meaningful training")
        print("   Continue trading and try again later\n")
        return
    
    # Train model
    print("🤖 Training ML model...")
    success = learning_engine.ml_model.train_model()
    
    if success:
        print("\n✅ Model training completed!\n")
        
        # Get report
        report = learning_engine.get_learning_report()
        
        if report:
            print("📈 LEARNING REPORT:")
            print(f"   Total trades: {report['total_trades']}")
            print(f"   Wins: {report['wins']} | Losses: {report['losses']}")
            print(f"   Win rate: {report['win_rate']}")
            print(f"   Total PnL: {report['total_pnl']}")
            print(f"   Avg PnL/trade: {report['avg_pnl_per_trade']}")
            print(f"   Best trade: {report['best_trade']}")
            print(f"   Worst trade: {report['worst_trade']}\n")
            
            if report['feature_importance']:
                print("🎯 Feature Importance:")
                for feature, importance in sorted(
                    report['feature_importance'].items(), 
                    key=lambda x: x[1], 
                    reverse=True
                ):
                    print(f"   {feature}: {importance:.3f}")
                print()
            
            if report['signal_analysis']:
                print("📊 Best Signal Patterns:")
                patterns = sorted(
                    report['signal_analysis'].items(),
                    key=lambda x: x[1]['win_rate'],
                    reverse=True
                )[:3]
                
                for signal, stats in patterns:
                    print(f"   {signal}")
                    print(f"      Win rate: {stats['win_rate']:.1f}% ({stats['wins']}/{stats['total']})")
                    print(f"      Avg PnL: {stats['avg_pnl']:.2f}")
                print()
    else:
        print("❌ Training failed - check logs\n")

if __name__ == '__main__':
    main()
    print("Press Enter to exit...")
    input()
