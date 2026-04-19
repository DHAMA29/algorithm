from flask import Flask, request, jsonify, render_template, make_response
from flask_cors import CORS
from datetime import datetime
import json
import os
from dotenv import load_dotenv
from database import init_db, get_trades_history, get_daily_stats
from trading_engine import trading_engine
from ml_engine import learning_engine
from error_handler import parse_mexc_error, format_error_response
import threading
from advanced_ml_trainer import AdvancedMLTrainer

# Load environment variables
load_dotenv()

app = Flask(__name__)

# ═══════════════════════════════════════════════════════════════
# CACHE CONFIGURATION - FORCE TEMPLATE RELOAD
# ═══════════════════════════════════════════════════════════════
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['FLASK_ENV'] = 'development'

# Disable Jinja2 cache
app.jinja_env.cache = {}

# Setup CORS untuk all routes
CORS(app, 
     origins="*",
     allow_headers=["Content-Type", "Authorization"],
     methods=["GET", "POST", "OPTIONS"],
     supports_credentials=False)

# Initialize database
init_db()

# Initialize Advanced ML Trainer (global instance)
ml_trainer = AdvancedMLTrainer(model_name='production_trader')

# ═══════════════════════════════════════════════════════════════
# STATIC ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route('/', methods=['GET'])
def index():
    """Serve main page with auto-connect form"""
    response = make_response(render_template('index.html'))
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# ═══════════════════════════════════════════════════════════════
# MIDDLEWARE
# ═══════════════════════════════════════════════════════════════

@app.before_request
def handle_preflight():
    """Handle CORS preflight requests"""
    if request.method == "OPTIONS":
        response = jsonify({'status': 'ok'})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
        response.headers.add("Access-Control-Allow-Methods", "GET,PUT,POST,DELETE,OPTIONS")
        return response, 200

# ═══════════════════════════════════════════════════════════════
# AUTHENTICATION & CONNECTION
# ═══════════════════════════════════════════════════════════════

@app.route('/api/auto-connect', methods=['GET', 'POST'])
def auto_connect():
    """Auto-connect to MEXC using credentials from .env"""
    try:
        api_key = os.getenv('MEXC_API_KEY', '').strip()
        api_secret = os.getenv('MEXC_API_SECRET', '').strip()
        passphrase = os.getenv('MEXC_PASSPHRASE', '').strip()
        
        if not api_key or not api_secret:
            return jsonify({
                'success': False, 
                'error': '❌ API credentials not found in .env file!\n\nPlease set:\nMEXC_API_KEY=...\nMEXC_API_SECRET=...'
            }), 400
        
        # Validate format
        if len(api_key) < 10 or len(api_secret) < 10:
            return jsonify({
                'success': False, 
                'error': '❌ API key/secret format invalid in .env'
            }), 400
        
        # Connect trading engine
        print(f"\n[AUTO-CONNECT] Attempting connection from .env...")
        print(f"[AUTO-CONNECT] API Key: {api_key[:15]}...")
        connected = trading_engine.connect_to_mexc(api_key, api_secret, passphrase)
        
        if connected:
            # Start monitoring
            trading_engine.start_monitoring()
            
            # Get account info
            account_info = trading_engine.get_account_info()
            
            print(f"[AUTO-CONNECT] ✅ Success! Balance: {account_info.get('balance')}")
            return jsonify({
                'success': True,
                'message': '✅ Connected to MEXC from .env credentials',
                'account': account_info
            }), 200
        else:
            print(f"[AUTO-CONNECT] ❌ Failed - Invalid credentials in .env")
            return jsonify({
                'success': False, 
                'error': '''❌ Connection Failed

Possible issues:
1. ❌ API Key in .env incorrect
2. ❌ API Secret in .env incorrect
3. ❌ API Key not activated in MEXC
4. ❌ No Futures Trading permission
5. ❌ IP restricted - Disable IP whitelist in MEXC

Check console logs for exact error details.'''
            }), 401
    
    except Exception as e:
        error_str = str(e)
        print(f"[AUTO-CONNECT] ❌ Exception: {error_str[:200]}")
        
        error_info = parse_mexc_error(error_str)
        
        formatted_error = f"""❌ {error_info['message']} [{error_info['code']}]

Solutions:
{error_info['solution']}

If problem persists: Check console logs for full error"""
        
        return jsonify({'success': False, 'error': formatted_error}), 500

@app.route('/api/connect', methods=['POST'])
def connect_mexc():
    """Connect to MEXC with credentials"""
    try:
        data = request.json
        api_key = data.get('api_key', '').strip()
        api_secret = data.get('api_secret', '').strip()
        passphrase = data.get('passphrase', '').strip()
        
        if not api_key or not api_secret:
            return jsonify({'success': False, 'error': 'API key and secret required'}), 400
        
        # Quick validation format
        if len(api_key) < 10 or len(api_secret) < 10:
            return jsonify({'success': False, 'error': 'API key/secret format invalid'}), 400
        
        # Connect trading engine
        print(f"\n[CONNECT] Attempting connection...")
        print(f"[CONNECT] API Key: {api_key[:15]}...")
        connected = trading_engine.connect_to_mexc(api_key, api_secret, passphrase)
        
        if connected:
            # Start monitoring
            trading_engine.start_monitoring()
            
            # Get account info
            account_info = trading_engine.get_account_info()
            
            print(f"[CONNECT] ✅ Success! Balance: {account_info.get('balance')}")
            return jsonify({
                'success': True,
                'message': 'Connected to MEXC',
                'account': account_info
            }), 200
        else:
            print(f"[CONNECT] ❌ Failed - Invalid credentials")
            error_msg = '''❌ Connection Failed

Possible issues:
1. ❌ API Key incorrect - Copy from MEXC → Account → API Management
2. ❌ API Secret incorrect - Check it matches exactly
3. ❌ No Futures Trading permission - Create new API key with this enabled
4. ❌ IP restricted - Disable IP whitelist or add your IP
5. ❌ Account restrictions - Check MEXC Account Status

Check app.py console logs for exact error details.'''
            return jsonify({'success': False, 'error': error_msg}), 401
    
    except Exception as e:
        error_str = str(e)
        print(f"[CONNECT] ❌ Exception: {error_str[:200]}")
        
        # Parse MEXC error
        error_info = parse_mexc_error(error_str)
        
        formatted_error = f"""❌ {error_info['message']} [{error_info['code']}]

Solutions:
{error_info['solution']}

If problem persists:
- Check backend console for full error
- Verify your internet connection
- Try again in 1 minute"""
        
        return jsonify({'success': False, 'error': formatted_error}), 500

@app.route('/api/disconnect', methods=['POST'])
def disconnect_mexc():
    """Disconnect from MEXC"""
    try:
        trading_engine.stop_monitoring()
        trading_engine.trader.connected = False
        
        return jsonify({
            'success': True,
            'message': 'Disconnected from MEXC'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get connection status"""
    try:
        if not trading_engine.trader.connected:
            return jsonify({'connected': False}), 200
        
        account_info = trading_engine.get_account_info()
        return jsonify({
            'connected': True,
            'account': account_info
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ═══════════════════════════════════════════════════════════════
# HEALTH CHECK
# ═══════════════════════════════════════════════════════════════

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'connected': trading_engine.trader.connected,
        'monitoring': trading_engine.running
    }), 200

# ═══════════════════════════════════════════════════════════════
# TRADING
# ═══════════════════════════════════════════════════════════════

@app.route('/api/execute-trade', methods=['POST'])
def execute_trade():
    """Execute a trade from signal"""
    try:
        data = request.json
        signal = data.get('signal')
        
        if not signal:
            return jsonify({'success': False, 'error': 'Signal required'}), 400
        
        # Convert to MEXC symbol format
        mexc_symbol = signal['symbol'].replace('USDT', '/USDT')
        
        # Execute trade
        result = trading_engine.execute_trade(signal, mexc_symbol)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/trades', methods=['GET'])
def get_trades():
    """Get trades history"""
    try:
        limit = request.args.get('limit', 50, type=int)
        status = request.args.get('status')
        
        trades = get_trades_history(limit=limit, status=status)
        
        return jsonify({
            'success': True,
            'count': len(trades),
            'trades': trades
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/daily-stats', methods=['GET'])
def get_daily_statistics():
    """Get daily statistics"""
    try:
        date = request.args.get('date')
        stats = get_daily_stats(date)
        
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ═══════════════════════════════════════════════════════════════
# MACHINE LEARNING & ANALYTICS
# ═══════════════════════════════════════════════════════════════

@app.route('/api/ml/predict', methods=['POST'])
def ml_predict():
    """Predict win probability for a signal"""
    try:
        data = request.json
        signal = data.get('signal')
        
        if not signal:
            return jsonify({'success': False, 'error': 'Signal required'}), 400
        
        prob = learning_engine.ml_model.predict_win_probability(signal)
        
        return jsonify({
            'success': True,
            'probability': float(prob),
            'percentage': f"{prob*100:.1f}%"
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/ml/train', methods=['POST'])
def ml_train():
    """Train ML model"""
    try:
        trained = learning_engine.ml_model.train_model()
        
        if trained:
            return jsonify({
                'success': True,
                'message': 'Model trained successfully',
                'version': learning_engine.ml_model.model_version
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Insufficient data for training'
            }), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/ml/report', methods=['GET'])
def ml_report():
    """Get ML learning report"""
    try:
        report = learning_engine.get_learning_report()
        
        if not report:
            return jsonify({'success': False, 'message': 'No trading data yet'}), 400
        
        return jsonify({
            'success': True,
            'report': report
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/ml/signals-analysis', methods=['GET'])
def signals_analysis():
    """Get analysis of signal patterns"""
    try:
        analysis = learning_engine.ml_model.analyze_signals()
        
        if not analysis:
            return jsonify({'success': False, 'message': 'No trading data yet'}), 400
        
        return jsonify({
            'success': True,
            'signals': analysis
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ═══════════════════════════════════════════════════════════════
# RISK MANAGEMENT
# ═══════════════════════════════════════════════════════════════

@app.route('/api/risk-status', methods=['GET'])
def risk_status():
    """Get risk management status"""
    try:
        rm = trading_engine.risk_manager
        
        return jsonify({
            'success': True,
            'daily_capital': rm.daily_capital,
            'leverage': rm.leverage,
            'max_daily_trades': rm.max_daily_trades,
            'trades_today': rm.trades_today,
            'pnl_today': rm.pnl_today,
            'risk_per_trade': rm.risk_per_trade,
            'remaining_trades': rm.max_daily_trades - rm.trades_today,
            'loss_limit': rm.daily_capital * 0.1
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ═══════════════════════════════════════════════════════════════
# ENGINE MONITORING & TESTING
# ═══════════════════════════════════════════════════════════════

@app.route('/api/engine/stats', methods=['GET'])
def engine_stats():
    """Get comprehensive engine monitoring stats"""
    try:
        import psutil
        
        try:
            # CPU & Memory
            process = psutil.Process(os.getpid())
            cpu_percent = process.cpu_percent(interval=0.1)
            memory_mb = process.memory_info().rss / 1024 / 1024
        except:
            cpu_percent = 0
            memory_mb = 0
        
        # Trading metrics
        try:
            rm = trading_engine.risk_manager if hasattr(trading_engine, 'risk_manager') else None
        except:
            rm = None
            
        trades = get_trades_history(limit=100) or []
        
        # Calculate win rate
        total_trades = len(trades)
        winning_trades = sum(1 for t in trades if t.get('pnl', 0) > 0) if trades else 0
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # Calculate avg P&L
        avg_pnl = sum(t.get('pnl', 0) for t in trades) / total_trades if total_trades > 0 else 0
        
        # Latency test
        latency = 0
        try:
            if hasattr(trading_engine, 'trader') and hasattr(trading_engine.trader, 'connected'):
                if trading_engine.trader.connected and hasattr(trading_engine.trader, 'test_latency'):
                    latency = trading_engine.trader.test_latency() or 0
        except:
            latency = 0
        
        # Safe get from risk_manager
        trades_today = 0
        pnl_today = 0
        if rm:
            try:
                trades_today = getattr(rm, 'trades_today', 0)
                pnl_today = getattr(rm, 'pnl_today', 0)
            except:
                pass
        
        return jsonify({
            'success': True,
            'mexc_connected': getattr(trading_engine.trader, 'connected', False) if hasattr(trading_engine, 'trader') else False,
            'api_endpoint': 'MEXC Futures',
            'latency_ms': latency,
            'balance': 0,  # Not connected by default
            'total_trades': total_trades,
            'wins': winning_trades,
            'losses': total_trades - winning_trades if total_trades > 0 else 0,
            'win_rate': round(win_rate, 2) if win_rate else 0,
            'total_training_samples': ml_trainer.total_training_samples,
            'total_test_samples': ml_trainer.total_test_samples,
            'training_runs': ml_trainer.training_runs,
            'backtest_trades': ml_trainer.backtest_trades,
            'backtest_winrate': round(ml_trainer.backtest_winrate, 2),
            'backtest_pnl': round(ml_trainer.backtest_pnl, 2),
            'engine_health': ml_trainer.get_engine_health(total_trades, win_rate),
            'cpu_percent': round(cpu_percent, 2) if cpu_percent else 0,
            'memory_mb': round(memory_mb, 2) if memory_mb else 0,
            'model_status': 'Ready',
            'model_version': 'v2-trend-filtered',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        import traceback
        print(f"Error in engine_stats: {str(e)}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/engine/test-connection', methods=['POST'])
def test_connection():
    """Test MEXC connection"""
    try:
        if not trading_engine.trader.connected:
            return jsonify({
                'success': False,
                'error': 'Not connected to MEXC'
            }), 400
        
        # Test latency
        latency = trading_engine.trader.test_latency()
        
        # Test balance fetch
        balance = trading_engine.trader.get_balance()
        
        return jsonify({
            'success': True,
            'message': '✅ MEXC connection OK',
            'latency_ms': latency,
            'balance': balance,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/engine/test-prediction', methods=['POST'])
def test_prediction():
    """Test ML model prediction"""
    try:
        if ml_trainer.ensemble_model is None:
            return jsonify({
                'success': False,
                'error': 'ML model not trained yet. Click Train Model first.'
            }), 400
        
        # Create sample features for testing (using best indicators)
        test_features = {
            'rsi': 65,
            'macd': 0.5,
            'macd_histogram': 0.5,
            'bb_position': 0.7,
            'volume_ma_ratio': 1.2,
            'momentum_5': 2.5,
            'momentum_10': 1.8,
            'momentum_20': 0.5,
            'stoch_k': 75,
            'stoch_d': 70,
            'cci': 50,
            'adx': 25,
            'roc': 2.0,
            'obv': 100000,
            'ad_line': 50000
        }
        
        # Get prediction
        prediction = ml_trainer.predict(test_features)
        
        return jsonify({
            'success': True,
            'message': '✅ ML prediction test OK',
            'prediction': prediction['prediction'],
            'buy_probability': round(prediction['buy_probability'], 4),
            'confidence': round(prediction['confidence'], 4),
            'recommendation': '✅ BUY SIGNAL' if prediction['prediction'] == 1 else '❌ SKIP SIGNAL',
            'confidence_percent': round(prediction['confidence'] * 100, 2),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/engine/test-trade', methods=['POST'])
def test_trade():
    """Test simulated trade"""
    try:
        # Simulated trade parameters
        test_trade = {
            'symbol': 'BTC/USDT',
            'direction': 'LONG',
            'entry_price': 42500,
            'quantity': 0.1,
            'leverage': 25,
            'capital': 100
        }
        
        entry = test_trade['entry_price']
        sl = 42000
        tp = 43500
        
        loss_per_pip = abs(entry - sl)
        gain_per_pip = abs(tp - entry)
        
        position_size = test_trade['capital'] * test_trade['leverage']
        max_loss = (loss_per_pip / entry) * position_size
        max_gain = (gain_per_pip / entry) * position_size
        
        return jsonify({
            'success': True,
            'message': '✅ Trade test OK',
            'test_trade': test_trade,
            'calculations': {
                'position_size': round(position_size, 2),
                'max_loss_usd': round(max_loss, 2),
                'max_gain_usd': round(max_gain, 2),
                'risk_reward_ratio': round(max_gain / max_loss, 2) if max_loss > 0 else 0
            },
            'recommendation': '✅ GOOD RATIO' if max_gain / max_loss >= 2 else '⚠️ RISKY',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/engine/train', methods=['POST'])
def train_engine():
    """Train ML model from historical data (NO MEXC required)"""
    try:
        data = request.get_json(force=False, silent=True) or {}
        days = data.get('days', 1095)  # Default 3 years
        num_trials = data.get('trials', 3)
        
        # Train using advanced trainer
        results = ml_trainer.train_from_historical_data(days=days, num_trials=num_trials)
        
        return jsonify({
            'success': True,
            'message': '✅ Advanced ML training completed (No MEXC needed)',
            'status': 'Ready for live predictions',
            'training_data_samples': days * 24,  # Hourly data
            'accuracy': round(results['accuracy'] * 100, 2),
            'auc_roc': round(results['auc'] * 100, 2),
            'features_used': len(results['features']),
            'best_features': results['features'][:5],
            'model_version': ml_trainer.model_version,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        import traceback
        print(f"Training error: {str(e)}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/engine/train-standalone', methods=['POST'])
def train_standalone():
    """Advanced training endpoint - train from historical data with auto feature selection"""
    try:
        # Parameters from request
        params = request.json or {}
        days = params.get('days', 1095)  # Default 3 years
        num_trials = params.get('trials', 3)
        
        # Start training
        print(f"\n[ROCKET] Starting standalone ML training (days={days})...")
        results = ml_trainer.train_from_historical_data(days=days, num_trials=num_trials)
        
        # Get top features
        top_features = list(results['feature_importance'].items())[:10]
        
        return jsonify({
            'success': True,
            'message': '✅ Standalone ML training completed successfully',
            'training_samples': days * 24,
            'training_period_years': days / 365,
            'model_accuracy': round(results['accuracy'] * 100, 2),
            'model_auc_roc': round(results['auc'] * 100, 2),
            'features_selected': len(results['features']),
            'features': results['features'],
            'top_indicators': [(f, round(i, 4)) for f, i in top_features],
            'ready_for_trading': True,
            'requires_mexc': False,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        import traceback
        print(f"Standalone training error: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/engine/train-multi-pair', methods=['POST'])
def train_multi_pair_endpoint():
    """Multi-pair futures training endpoint - BTCUSDT, ETHUSDT, BNBUSDT synchronized"""
    try:
        # Parameters from request
        params = request.json or {}
        days = params.get('days', 1095)  # Default 3 years
        num_trials = params.get('trials', 3)
        symbols = params.get('symbols', ["BTCUSDT", "ETHUSDT", "BNBUSDT"])
        
        # Validate symbols
        if not isinstance(symbols, list) or len(symbols) < 2:
            return jsonify({
                'success': False,
                'error': 'Requires at least 2 symbols in list'
            }), 400
        
        print(f"\n[ROCKET] Starting multi-pair ML training (symbols={symbols}, days={days})...")
        results = ml_trainer.train_multi_pair(days=days, num_trials=num_trials, symbols=symbols)
        
        # Get top features
        top_features = list(results['feature_importance'].items())[:10]
        
        # Auto-run backtest after training
        print(f"\n[AUTO] Running backtest after training...")
        def run_backtest_async():
            try:
                ml_trainer.run_backtest(days=days)
            except Exception as e:
                print(f"[AUTO-BACKTEST] Error: {e}")
        
        backtest_thread = threading.Thread(target=run_backtest_async, daemon=True)
        backtest_thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Multi-pair ML training completed successfully',
            'symbols': symbols,
            'training_samples': results.get('training_samples', days * 24),
            'training_period_years': days / 365,
            'model_accuracy': round(results['accuracy'] * 100, 2),
            'model_auc_roc': round(results['auc'] * 100, 2),
            'features_selected': len(results['features']),
            'features': results['features'],
            'top_indicators': [(f, round(i, 4)) for f, i in top_features],
            'ready_for_trading': True,
            'backtest_started': True,
            'requires_mexc': False,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        import traceback
        print(f"Multi-pair training error: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/engine/run-backtest', methods=['POST'])
def run_backtest_endpoint():
    """Run backtest on the trained model"""
    try:
        params = request.json or {}
        days = params.get('days', 1095)
        
        if ml_trainer.ensemble_model is None:
            return jsonify({
                'success': False,
                'error': 'Model not trained yet. Please train model first.'
            }), 400
        
        print(f"\n[BACKTEST-API] Starting backtest simulation (days={days})...")
        results = ml_trainer.run_backtest(days=days)
        
        if results['success']:
            return jsonify({
                'success': True,
                'message': '✅ Backtest completed successfully',
                'backtest_trades': results['total_trades'],
                'backtest_wins': results['wins'],
                'backtest_losses': results['losses'],
                'backtest_winrate': results['win_rate'],
                'total_pnl': results['total_pnl'],
                'avg_pnl': results['avg_pnl'],
                'trades': results.get('trades', [])[:100],  # Limit to first 100 trades
                'timestamp': results.get('timestamp')
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': results.get('error', 'Backtest failed')
            }), 500
    
    except Exception as e:
        import traceback
        print(f"Backtest error: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/engine/analyze-backtest', methods=['POST'])
def analyze_backtest_endpoint():
    """Analyze backtest results to extract insights for continuous learning"""
    try:
        if ml_trainer.backtest_trades == 0:
            return jsonify({
                'success': False,
                'error': 'No backtest results to analyze. Run backtest first.'
            }), 400
        
        print(f"\n[ANALYSIS-API] Analyzing backtest results...")
        insights = ml_trainer.analyze_backtest()
        
        if insights:
            return jsonify({
                'success': True,
                'message': '✅ Backtest analysis completed',
                'analysis': insights,
                'timestamp': datetime.now().isoformat()
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to analyze backtest'
            }), 500
    
    except Exception as e:
        import traceback
        print(f"Analysis error: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/engine/retrain-improved', methods=['POST'])
def retrain_improved_endpoint():
    """Retrain model with improvements from backtest insights (Continuous Learning)"""
    try:
        params = request.json or {}
        days = params.get('days', 1095)
        
        if ml_trainer.backtest_trades == 0:
            return jsonify({
                'success': False,
                'error': 'No backtest to learn from. Run backtest first.'
            }), 400
        
        print(f"\n[RETRAIN-API] Starting improved model training...")
        
        # Get insights from backtest first
        insights = ml_trainer.analyze_backtest()
        
        # Retrain with improvements
        def retrain_async():
            try:
                result = ml_trainer.retrain_improved_model(insights=insights, days=days, num_trials=2)
                print(f"[RETRAIN-ASYNC] Result: {result}")
            except Exception as e:
                print(f"[RETRAIN-ASYNC] Error: {e}")
        
        # Run retrain in background thread
        retrain_thread = threading.Thread(target=retrain_async, daemon=True)
        retrain_thread.start()
        
        return jsonify({
            'success': True,
            'message': '✅ Improved training started in background',
            'status': 'training',
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        import traceback
        print(f"Retrain error: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/engine/full-pipeline', methods=['POST'])
def full_pipeline_endpoint():
    """Complete pipeline: Backtest → Analyze → Retrain (all in one)"""
    try:
        params = request.get_json(force=False, silent=True) or {}
        days = params.get('days', 365)  # Reduced from 1095 to 365 for faster execution (avoid timeout)
        
        if ml_trainer.ensemble_model is None:
            return jsonify({
                'success': False,
                'error': 'Model not trained yet. Please train model first.',
                'stage': 'initialization'
            }), 400
        
        print(f"\n{'='*60}")
        print(f"🔄 [FULL-PIPELINE] Starting complete learning cycle...")
        print(f"{'='*60}\n")
        
        # ═══ STAGE 1: RUN BACKTEST ═══
        print(f"[STAGE 1/3] Running backtest simulation (days={days})...")
        backtest_results = ml_trainer.run_backtest(days=days)
        
        if not backtest_results['success']:
            return jsonify({
                'success': False,
                'error': backtest_results.get('error', 'Backtest failed'),
                'stage': 'backtest',
                'timestamp': datetime.now().isoformat()
            }), 500
        
        print(f"✅ [STAGE 1 COMPLETE] Backtest: {backtest_results['total_trades']} trades, {backtest_results['win_rate']:.1f}% win rate, P&L: {backtest_results['total_pnl']:.2f}\n")
        
        # ═══ STAGE 2: ANALYZE RESULTS ═══
        print(f"[STAGE 2/3] Analyzing backtest insights...")
        insights = ml_trainer.analyze_backtest()
        
        if not insights:
            return jsonify({
                'success': False,
                'error': 'Failed to analyze backtest',
                'stage': 'analysis',
                'backtest': backtest_results,
                'timestamp': datetime.now().isoformat()
            }), 500
        
        print(f"✅ [STAGE 2 COMPLETE] Insights: {len(insights.get('recommendations', []))} recommendations, {len(insights.get('top_features', []))} top features\n")
        
        # ═══ STAGE 3: RETRAIN WITH IMPROVEMENTS ═══
        print(f"[STAGE 3/3] Retraining model with improvements (async)...")
        
        def retrain_async():
            try:
                result = ml_trainer.retrain_improved_model(insights=insights, days=days, num_trials=2)
                print(f"✅ [STAGE 3 COMPLETE] Retrain: Model version {result.get('model_version')}, Accuracy: {result.get('accuracy'):.2f}%\n")
                print(f"{'='*60}")
                print(f"🎉 [FULL-PIPELINE] Complete! Ready for live trading")
                print(f"{'='*60}\n")
            except Exception as e:
                print(f"❌ [STAGE 3 ERROR] Retrain failed: {str(e)}")
        
        # Run retrain in background thread
        retrain_thread = threading.Thread(target=retrain_async, daemon=True)
        retrain_thread.start()
        
        return jsonify({
            'success': True,
            'message': '✅ Complete learning cycle started!',
            'status': 'pipeline_running',
            'stages': {
                'backtest': {
                    'status': 'completed',
                    'trades': backtest_results['total_trades'],
                    'wins': backtest_results['wins'],
                    'losses': backtest_results['losses'],
                    'win_rate': backtest_results['win_rate'],
                    'total_pnl': backtest_results['total_pnl'],
                    'avg_pnl': backtest_results['avg_pnl']
                },
                'analysis': {
                    'status': 'completed',
                    'recommendations_count': len(insights.get('recommendations', [])),
                    'top_features': len(insights.get('top_features', []))
                },
                'retrain': {
                    'status': 'in_progress',
                    'message': 'Retraining with improvements in background...'
                }
            },
            'next_step': 'Check Engine Monitor for updated model version and metrics',
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        import traceback
        print(f"\n❌ [FULL-PIPELINE ERROR] {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'stage': 'unknown',
            'timestamp': datetime.now().isoformat()
        }), 500

# ═══════════════════════════════════════════════════════════════
# ERROR HANDLERS
# ═══════════════════════════════════════════════════════════════

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  🚀 MEXC TRADING BOT BACKEND")
    print("="*60)
    print("\n✅ Starting Flask server...")
    print(f"📍 Running on http://localhost:5000")
    print(f"📊 Database: trading_bot.db")
    print(f"🔧 Debug: OFF (production mode)\n")
    print("="*60)
    
    app.run(debug=False, host='localhost', port=5000, threaded=True)
