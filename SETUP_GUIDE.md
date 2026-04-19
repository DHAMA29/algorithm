# 🚀 SETUP GUIDE - MEXC TRADING BOT

## Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] MEXC Futures Account (dengan balance/modal minimal $10)
- [ ] MEXC API Key created
- [ ] MEXC API Secret noted
- [ ] MEXC Passphrase (jika diperlukan)
- [ ] Browser modern (Chrome/Firefox/Edge)
- [ ] Laptop yang bisa hidup 24/7 (atau VPS)

---

## Step 1: Get MEXC API Credentials

### Cara mendapatkan API Key dari MEXC:

1. Login ke MEXC (https://www.mexc.com)
2. Klik **Account** → **API Management**
3. Klik **Create New API**
4. Atur settings:
   - **Permission**: Futures Trading
   - **Restrict IP**: (optional, lebih aman)
5. **Copy API Key & API Secret** (Secret hanya muncul 1x!)
6. **Passphrase**: Jika diminta, catat juga
7. **Jangan share** API key/secret dengan siapapun!

---

## Step 2: Setup Project

### Option A: Automated Setup (Recommended)

#### Windows:

```bash
cd c:\Users\DELL\Documents\mexc-trading-bot
setup.bat
```

Ini akan:

- ✅ Check Python installation
- ✅ Install semua dependencies
- ✅ Create .env file
- ✅ Initialize database

#### Mac/Linux:

```bash
cd ~/Documents/mexc-trading-bot
chmod +x setup.sh
./setup.sh
```

### Option B: Manual Setup

1. **Install dependencies**:

```bash
pip install -r requirements.txt
```

2. **Create .env file**:

```bash
copy .env.example .env
```

3. **Edit .env** dengan text editor:

```env
MEXC_API_KEY=your_api_key_here
MEXC_API_SECRET=your_api_secret_here
MEXC_PASSPHRASE=your_passphrase_here
```

4. **Initialize database**:

```bash
python -c "from database import init_db; init_db()"
```

---

## Step 3: Start Backend Server

### Windows:

```bash
start.bat
```

### Mac/Linux:

```bash
python app.py
```

**Expected output:**

```
🚀 MEXC Trading Bot Backend
==================================================
Starting Flask server on http://localhost:5000
==================================================
```

✅ Server ready on `http://localhost:5000`

---

## Step 4: Open Frontend

1. Open file: `c:\Users\DELL\Downloads\futures-scanner (2).html`
2. Browser akan load aplikasi
3. Klik tombol **🔌 MEXC** di header
4. Isi API Key & Secret
5. Klik **Hubungkan & Test**

**Status akan berubah menjadi:**

```
🟢 MEXC Live | $10.00 | 150ms
```

---

## Step 5: Configure Trading Parameters

### Default Settings (untuk $10 modal):

```
Daily Capital: $10
Leverage: 25x per trade
Risk per trade: $0.20 (2%)
Max daily trades: 5
Daily loss limit: $1.00 (10%)

Min requirements untuk trade:
- Signal score: ≥ 72
- Confluence: ≥ 5/8
- ML Probability: ≥ 58%
```

Edit di `trading_engine.py` jika mau ubah:

```python
self.risk_manager = RiskManager(
    daily_capital=10,      # USD
    leverage=25,           # multiplier
    max_daily_trades=5     # per day
)
```

---

## Step 6: Test Trading (Paper Mode Dulu!)

1. Klik **Mulai Scan** untuk jalankan algoritma
2. Tunggu selesai
3. Lihat signals yang muncul
4. **Jangan** langsung execute ke MEXC
5. Gunakan **Paper Trading** mode untuk test (existing feature)
6. Lihat historical performance
7. Confirm algorithm profitable sebelum live

---

## Step 7: Enable Live Trading

Setelah yakin dengan performance:

1. Klik tombol signal dengan score tinggi
2. Jika connected ke MEXC, akan ada opsi **"Execute to MEXC"**
3. Confirm order
4. Monitor di panel **Posisi Aktif**
5. AI akan auto-close pada SL/TP

---

## 🔍 Troubleshooting

### Backend tidak connect

```
❌ Error: Connection refused
```

**Solution:**

- Pastikan setup.bat sudah dijalankan
- Check .env file ada
- Confirm Python terinstall: `python --version`

### API Key error

```
❌ Invalid API credentials
```

**Solution:**

- Double-check API Key & Secret dari MEXC
- Pastikan API Key punya permission untuk Futures Trading
- Cek IP restriction di MEXC API settings

### Latency tinggi (>500ms)

```
⚠️  Latency: 800ms
```

**Solution:**

- Check internet connection
- MEXC server mungkin sedang lag
- Gunakan VPS di region yang lebih dekat dengan MEXC servers

### Database error

```
❌ Database error: no such table
```

**Solution:**

```bash
python -c "from database import init_db; init_db()"
```

### Model training error

```
⚠️  Insufficient data for training
```

**Solution:**

- Model butuh minimal 20 trades sebelum training
- Tunggu sampai ada cukup trading history

---

## 📊 Monitoring & Maintenance

### Daily Checklist:

- [ ] Backend server running (check status di header)
- [ ] Balance > $10 (untuk modal trading)
- [ ] Max 5 trades executed today
- [ ] Monitor open positions
- [ ] Check PnL sebelum tidur

### Weekly Tasks:

- [ ] Review trades history
- [ ] Check win rate trend
- [ ] Retrain ML model: `python train_model.py`
- [ ] Backup database: `cp trading_bot.db trading_bot.db.backup`

### Monthly Review:

- [ ] Analyze signal performance
- [ ] Adjust signal parameters jika perlu
- [ ] Check feature importance dari ML model
- [ ] Plan untuk next month

---

## ⚠️ Risk Disclaimers

1. **Ini bukan financial advice** - trade dengan risiko Anda sendiri
2. **Backtesting ≠ Live trading** - performance bisa berbeda
3. **Latency risk** - SL/TP tidak 100% guaranteed
4. **API risk** - API bisa down atau rate-limited
5. **Leverage risk** - 25x leverage bisa liquidate dengan cepat
6. **Mulai kecil** - test dengan $10 dulu sebelum scale up

---

## 📞 Support & Debugging

### Check logs:

```bash
tail -f trading_bot.db  # View database
python train_model.py   # View model performance
curl http://localhost:5000/api/health  # Check backend
```

### API testing via curl:

```bash
# Test connection
curl http://localhost:5000/api/health

# Get trades
curl http://localhost:5000/api/trades?limit=10

# Get ML report
curl http://localhost:5000/api/ml/report

# Get risk status
curl http://localhost:5000/api/risk-status
```

---

## 🎯 Next Steps

1. ✅ Complete setup (Step 1-3)
2. ✅ Connect ke MEXC (Step 4)
3. ✅ Test dengan paper trading (Step 6)
4. ✅ Analyze performance minimal 50 trades
5. ✅ Review ML learning report
6. ✅ Enable live trading (Step 7)
7. ✅ Monitor 24/7
8. ✅ Compound profits atau adjust strategy

---

**Last Updated**: April 14, 2026  
**Status**: Production Ready ✅
