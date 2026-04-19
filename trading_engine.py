import threading
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import ccxt
import json
from database import log_trade, close_trade, get_daily_stats, get_trades_history
from ml_engine import learning_engine
import os
from dotenv import load_dotenv
from mexc_api_client import MEXCSpotClient, MEXCFuturesClient

load_dotenv()

class RiskManager:
    """Risk management for auto trading"""
    
    def __init__(self, daily_capital=10, leverage=25, max_daily_trades=5):
        self.daily_capital = daily_capital
        self.leverage = leverage
        self.max_daily_trades = max_daily_trades
        self.risk_per_trade = daily_capital * 0.02  # 2% risk per trade
        self.trades_today = 0
        self.pnl_today = 0
        self.last_reset = datetime.now().date()
        
    def can_trade(self, signal_score, confluence, ml_probability):
        """Check if trade meets criteria"""
        # Risk checks
        if self.trades_today >= self.max_daily_trades:
            return False, "Max daily trades reached"
        
        if self.pnl_today < -self.daily_capital * 0.1:  # -10% loss
            return False, "Daily loss limit reached"
        
        # Signal checks
        if signal_score < 72:
            return False, "Signal score too low"
        
        if confluence < 5:
            return False, "Confluence too low"
        
        # ML probability check
        if ml_probability < 0.58:  # 58% minimum win probability
            return False, f"ML probability too low ({ml_probability:.1%})"
        
        return True, "All checks passed"
    
    def calculate_position_size(self, entry_price, stop_loss_pct):
        """Calculate position size based on risk management"""
        # Risk per trade: $10 * 0.02 = $0.20
        risk_amount = self.risk_per_trade
        
        # Position size in notional value
        notional = (risk_amount / stop_loss_pct) * 100
        
        # Apply leverage
        actual_size = notional / self.leverage
        
        return {
            'notional_value': notional,
            'position_size_usd': actual_size,
            'risk_amount': risk_amount,
            'leverage': self.leverage
        }
    
    def reset_daily_counters(self):
        """Reset daily counters"""
        today = datetime.now().date()
        if today > self.last_reset:
            self.trades_today = 0
            self.pnl_today = 0
            self.last_reset = today
    
    def record_trade(self, pnl):
        """Record trade result"""
        self.trades_today += 1
        self.pnl_today += pnl


class MEXCTrader:
    """MEXC trading integration"""
    
    def __init__(self, api_key=None, api_secret=None, passphrase=None):
        self.api_key = api_key or os.getenv('MEXC_API_KEY')
        self.api_secret = api_secret or os.getenv('MEXC_API_SECRET')
        self.passphrase = passphrase or os.getenv('MEXC_PASSPHRASE')
        self.spot_client = None
        self.futures_client = None
        self.exchange = None  # Keep for compatibility
        self.connected = False
        
    def connect(self):
        """Connect to MEXC using custom client"""
        try:
            print("[TRADER] Testing MEXC connection with custom client...")
            
            # Initialize custom clients
            self.spot_client = MEXCSpotClient(self.api_key, self.api_secret)
            self.futures_client = MEXCFuturesClient(self.api_key, self.api_secret)
            
            # Test spot connection first
            success, result = self.spot_client.get_balance()
            
            if success:
                usdt_balance = 0
                if isinstance(result, dict) and 'balances' in result:
                    for b in result.get('balances', []):
                        if b.get('asset') == 'USDT':
                            usdt_balance = float(b.get('free', 0))
                            break
                
                self.connected = True
                print(f"[TRADER] ✅ Connected to MEXC Spot API. Balance: ${usdt_balance:.2f}")
                return True
            else:
                error_msg = result.get('error', 'Connection failed')
                print(f"[TRADER] ❌ Failed to connect: {error_msg}")
                return False
                
        except Exception as e:
            self.connected = False
            error_msg = str(e)
            print(f"[TRADER] ❌ Exception during connection: {error_msg[:200]}")
            return False
    
    def test_latency(self):
        """Test connection latency"""
        try:
            if not self.spot_client:
                return None
            
            start = time.time()
            success, result = self.spot_client.get_balance()
            latency = (time.time() - start) * 1000
            return round(latency, 2) if success else None
        except Exception as e:
            print(f"[TRADER] Latency test error: {e}")
            return None
    
    def get_balance(self):
        """Get account balance"""
        try:
            if not self.spot_client:
                return 0
            
            success, result = self.spot_client.get_balance()
            if success and isinstance(result, dict) and 'balances' in result:
                for b in result.get('balances', []):
                    if b.get('asset') == 'USDT':
                        return float(b.get('free', 0))
            
            return 0
        except Exception as e:
            print(f"[TRADER] Error fetching balance: {e}")
            return 0
    
    def place_order(self, symbol, trade_type, amount, price=None, leverage=25):
        """Place order on MEXC"""
        try:
            if trade_type.upper() == 'LONG':
                order_type = 'buy'
            else:
                order_type = 'sell'
            
            # Set leverage
            self.exchange.set_leverage(leverage, symbol)
            
            # Place market order
            order = self.exchange.create_market_order(
                symbol,
                order_type,
                amount
            )
            
            return order
        except Exception as e:
            print(f"Error placing order: {e}")
            return None
    
    def close_position(self, symbol, trade_type):
        """Close position"""
        try:
            if trade_type.upper() == 'LONG':
                order_type = 'sell'
            else:
                order_type = 'buy'
            
            # Get position
            positions = self.exchange.fetch_positions([symbol])
            if not positions:
                return None
            
            amount = abs(positions[0]['contracts'])
            
            # Close position
            order = self.exchange.create_market_order(
                symbol,
                order_type,
                amount
            )
            
            return order
        except Exception as e:
            print(f"Error closing position: {e}")
            return None
    
    def get_current_price(self, symbol):
        """Get current price"""
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return ticker['last']
        except Exception as e:
            print(f"Error fetching price: {e}")
            return None


class TradingEngine:
    """Main trading engine with auto trading"""
    
    def __init__(self, ml_enabled=True):
        self.risk_manager = RiskManager(daily_capital=10, leverage=25, max_daily_trades=5)
        self.trader = MEXCTrader()
        self.ml_enabled = ml_enabled
        self.open_positions = {}  # {trade_id: position_data}
        self.trading_thread = None
        self.running = False
        self.monitoring_thread = None
        
    def connect_to_mexc(self, api_key, api_secret, passphrase=None):
        """Connect trading engine to MEXC"""
        self.trader.api_key = api_key
        self.trader.api_secret = api_secret
        self.trader.passphrase = passphrase
        return self.trader.connect()
    
    def get_account_info(self):
        """Get account information"""
        if not self.trader.connected:
            return None
        
        try:
            balance = self.trader.get_balance()
            latency = self.trader.test_latency()
            
            return {
                'balance': balance,
                'latency_ms': latency,
                'connected': True
            }
        except Exception as e:
            return {'error': str(e)}
    
    def evaluate_signal(self, signal):
        """Evaluate if signal should trigger trade"""
        ml_prob = learning_engine.ml_model.predict_win_probability(signal)
        signal['ml_probability'] = ml_prob
        
        can_trade, reason = self.risk_manager.can_trade(
            signal['score'],
            signal['confluence'],
            ml_prob
        )
        
        return can_trade, reason, ml_prob
    
    def execute_trade(self, signal, mexc_symbol):
        """Execute trade"""
        can_trade, reason, ml_prob = self.evaluate_signal(signal)
        
        if not can_trade:
            return {
                'success': False,
                'reason': reason
            }
        
        if not self.trader.connected:
            return {
                'success': False,
                'reason': 'Not connected to MEXC'
            }
        
        try:
            # Reset daily counters if needed
            self.risk_manager.reset_daily_counters()
            
            # Get current price
            current_price = self.trader.get_current_price(mexc_symbol)
            if not current_price:
                return {'success': False, 'reason': 'Could not get price'}
            
            # Calculate position
            entry_price = current_price
            direction = signal['signal']
            
            # SL/TP from signal
            sltp = signal.get('sltp', {})
            stop_loss_pct = sltp.get('slPct', 1.5)
            
            pos_size = self.risk_manager.calculate_position_size(entry_price, stop_loss_pct / 100)
            
            # Place order
            order = self.trader.place_order(
                mexc_symbol,
                direction,
                pos_size['notional_value'] / entry_price,
                leverage=25
            )
            
            if not order:
                return {'success': False, 'reason': 'Order placement failed'}
            
            # Log trade
            trade_data = {
                'pair': signal['symbol'],
                'direction': direction,
                'entry_price': entry_price,
                'entry_time': datetime.now().isoformat(),
                'leverage': 25,
                'capital': 10,
                'rsi': signal.get('rsi'),
                'macd_histogram': signal.get('mc', {}).get('h'),
                'volume_spike': signal.get('volSpike'),
                'confluence': signal.get('confScore'),
                'score': signal.get('score'),
                'signal_strength': ml_prob,
                'ml_probability': ml_prob
            }
            
            trade_id = log_trade(trade_data)
            
            # Store open position
            self.open_positions[trade_id] = {
                'pair': signal['symbol'],
                'mexc_symbol': mexc_symbol,
                'direction': direction,
                'entry_price': entry_price,
                'entry_time': datetime.now(),
                'stop_loss': sltp.get('sl', entry_price - (entry_price * stop_loss_pct / 100)),
                'take_profit_1': sltp.get('tp1', entry_price + (entry_price * sltp.get('tp1Pct', 2.0) / 100)),
                'trade_id': trade_id
            }
            
            self.risk_manager.trades_today += 1
            
            # Trigger learning if needed
            learning_engine.on_trade_closed(None)  # Check if retraining is needed
            
            return {
                'success': True,
                'trade_id': trade_id,
                'entry_price': entry_price,
                'order': order
            }
        
        except Exception as e:
            return {
                'success': False,
                'reason': str(e)
            }
    
    def monitor_positions(self):
        """Monitor open positions and close on SL/TP"""
        while self.running:
            try:
                for trade_id, pos in list(self.open_positions.items()):
                    if not self.trader.connected:
                        time.sleep(5)
                        continue
                    
                    current_price = self.trader.get_current_price(pos['mexc_symbol'])
                    
                    if not current_price:
                        continue
                    
                    # Check SL/TP
                    should_close = False
                    reason = None
                    
                    if pos['direction'] == 'BUY':
                        if current_price <= pos['stop_loss']:
                            should_close = True
                            reason = 'SL'
                        elif current_price >= pos['take_profit_1']:
                            should_close = True
                            reason = 'TP1'
                    else:  # SHORT
                        if current_price >= pos['stop_loss']:
                            should_close = True
                            reason = 'SL'
                        elif current_price <= pos['take_profit_1']:
                            should_close = True
                            reason = 'TP1'
                    
                    # Close position if needed
                    if should_close:
                        close_order = self.trader.close_position(pos['mexc_symbol'], pos['direction'])
                        
                        if close_order:
                            exit_data = {
                                'exit_price': current_price,
                                'exit_time': datetime.now().isoformat(),
                                'reason': reason,
                                'pnl': 0,  # Calculate actual PnL
                                'pnl_percent': 0
                            }
                            
                            close_trade(trade_id, exit_data)
                            del self.open_positions[trade_id]
                            
                            # Trigger learning
                            learning_engine.on_trade_closed(trade_id)
                
                time.sleep(5)  # Check every 5 seconds
            
            except Exception as e:
                print(f"Error monitoring positions: {e}")
                time.sleep(10)
    
    def start_monitoring(self):
        """Start position monitoring thread"""
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            return
        
        self.running = True
        self.monitoring_thread = threading.Thread(target=self.monitor_positions, daemon=True)
        self.monitoring_thread.start()
    
    def stop_monitoring(self):
        """Stop position monitoring"""
        self.running = False


# Global instance
trading_engine = TradingEngine()
