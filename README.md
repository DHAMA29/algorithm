# 🤖 MEXC Trading Bot - Live Auto Trading

Backend service untuk automated trading pada MEXC Futures dengan pembelajaran mesin real-time.

## 📋 Fitur

- ✅ **Live Trading** - Eksekusi order otomatis ke MEXC
- 🤖 **ML Learning** - Belajar dari history trades setiap trade ditutup
- 📊 **Risk Management** - $10 modal, 25x leverage, max 5 trades/hari
- 🛡️ **Soft Stop Loss** - SL di backend, bukan hard SL MEXC
- ⚡ **Real-time Monitoring** - Monitor posisi setiap 5 detik
- 📈 **Signal Analysis** - Analisis pattern dari semua trades
- 🎯 **Selective Trading** - Hanya ambil signal dengan probabilitas tinggi

## 📦 Requirements

- Python 3.8+
- MEXC Futures Account
- API Key + Secret dari MEXC

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd c:\Users\DELL\Documents\mexc-trading-bot
pip install -r requirements.txt
```

### 2. Setup Environment

Rename `.env.example` ke `.env` dan isi credentials:

```env
MEXC_API_KEY=your_key_here
MEXC_API_SECRET=your_secret_here
MEXC_PASSPHRASE=your_passphrase_here
```

### 3. Start Backend Server

```bash
python app.py
```

Server akan berjalan di `http://localhost:5000`

### 4. Hubungkan dari HTML Frontend

Buka `futures-scanner (2).html` di browser, klik tombol "Hubungkan MEXC" yang akan ditambahkan.

## 🔌 API Endpoints

### Connection

- `POST /api/connect` - Connect ke MEXC
- `POST /api/disconnect` - Disconnect
- `GET /api/status` - Check status

### Trading

- `POST /api/execute-trade` - Execute trade dari signal
- `GET /api/trades` - Get trades history
- `GET /api/daily-stats` - Get daily statistics

### ML & Analytics

- `POST /api/ml/predict` - Predict win probability
- `POST /api/ml/train` - Manual train model
- `GET /api/ml/report` - Get learning report
- `GET /api/ml/signals-analysis` - Signal pattern analysis

### Risk Management

- `GET /api/risk-status` - Get risk status

## 💾 Database

SQLite database (`trading_bot.db`) dengan tables:

- `trades` - All executed trades
- `ml_performance` - ML model performance history
- `signal_stats` - Signal pattern statistics
- `daily_stats` - Daily trading statistics

## 🤖 ML Learning

Sistem pembelajaran otomatis:

1. **Setiap trade ditutup** → Data disimpan ke DB
2. **Setiap 5 trades** → ML model di-retrain
3. **Model learns dari**:
   - Win rate per signal type
   - Confluence level effectiveness
   - RSI, MACD, Volume patterns
   - Risk/Reward ratio performance

4. **Output**: Probabilitas win prediksi untuk setiap signal baru

## ⚙️ Risk Management

```
Daily Capital: $10
Leverage: 25x
Risk per trade: $0.20 (2%)
Max trades/hari: 5
Daily loss limit: $1.00 (10%)

Min requirements untuk trade:
- Signal score: ≥ 72
- Confluence: ≥ 5/8
- ML Probability: ≥ 58%
```

## 📊 Monitoring

Sistem monitor open positions setiap 5 detik:

- Update current price
- Check Stop Loss
- Check Take Profit 1
- Auto-close jika SL/TP hit
- Log PnL ke database
- Trigger ML retraining

## 🔍 Debugging

### Check connection

```bash
curl http://localhost:5000/api/health
```

### Check account

```bash
curl http://localhost:5000/api/status
```

### Get trades

```bash
curl http://localhost:5000/api/trades?limit=10
```

### Get ML report

```bash
curl http://localhost:5000/api/ml/report
```

## ⚠️ Important Notes

1. **API Key Security**:
   - Jangan share API key
   - Gunakan read-only API key jika ada opsi
   - Store di `.env` file (di .gitignore)

2. **Trading Risks**:
   - Ini bukan financial advice
   - Backtesting != Live trading
   - Mulai dengan modal kecil
   - Monitor regularly

3. **Latency**:
   - Network latency bisa mempengaruhi execution
   - SL/TP tidak 100% guaranteed
   - Scalp trading tidak recommended

## 📝 Logs

Logs disimpan di:

- `trading_bot.db` - Database logs
- Console output - Real-time status

## 🤝 Support

Untuk masalah:

1. Check API key & secret
2. Verify MEXC account settings
3. Check network connection
4. Review logs di console

---

**Last Updated**: April 14, 2026
**Status**: Beta Testing
