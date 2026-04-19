# ✅ MEXC Trading Bot - Setup Checklist

## Phase 1: Verify Backend Setup ✅

- [ ] Python 3.12 installed (check: `python --version`)
- [ ] All pip packages installed (check: `pip list | findstr Flask`)
- [ ] Run `python app.py` - verify it starts without errors
- [ ] Should see:
  ```
  ✅ Starting Flask server...
  📍 Running on http://localhost:5000
  ```
- [ ] Keep terminal open with running backend

---

## Phase 2: Get MEXC API Credentials ⏳

### Create API Key in MEXC:

- [ ] Go to https://www.mexc.com and login
- [ ] Click Account (top right)
- [ ] Click API Management
- [ ] Click "Create New API"
- [ ] Set Label: "Trading Bot" (or any name)
- [ ] **✓ CHECK: Futures Trading** ← MOST IMPORTANT
- [ ] ☐ Leave all other permissions unchecked
- [ ] Leave "IP Whitelist" empty (for local testing)
- [ ] Click "Create API Key"
- [ ] **IMPORTANT**: Copy both values NOW (they only show once!)
  - [ ] API Key: `mx_xxxxxx...` (paste somewhere safe)
  - [ ] API Secret: `xxxxx...` (paste somewhere safe)
- [ ] Click "Confirm"

**⚠️ If you cannot see the values after creation:**

- Delete the API key
- Create a NEW one
- Copy the values BEFORE closing the modal

---

## Phase 3: Test Connection (Optional but Recommended) ✅

### Run Connection Test Script:

```bash
cd c:\Users\DELL\Documents\mexc-trading-bot
python check_connection.py "your_api_key" "your_api_secret"
```

- [ ] Script runs without errors
- [ ] Backend responds (status 200)
- [ ] CORS preflight passes
- [ ] Connection responds with API data

**If it fails:**

- [ ] Check backend is running (`python app.py`)
- [ ] Check API key/secret are pasted correctly
- [ ] Review error message carefully
- [ ] Consult `FIXES_AND_ERROR_HANDLING.md` for solutions

---

## Phase 4: Connect via Web UI ✅

### Open HTML UI:

- [ ] Open `futures-scanner (2).html` in your browser
- [ ] Page loads without errors
- [ ] You see the 🔌 button (top right area)
- [ ] Status indicator shows 🔴 (red/disconnected)

### Connect to MEXC:

- [ ] Click 🔌 button
- [ ] Modal appears: "Connect to MEXC"
- [ ] Paste API Key into first field
- [ ] Paste API Secret into second field
- [ ] Click "Connect"
- [ ] **Wait 3-5 seconds** for connection...

### Success Indicators:

- [ ] 🟢 Status changes to green (was 🔴)
- [ ] No error message appears
- [ ] "Connected to MEXC" shows in modal
- [ ] Account balance displays
- [ ] Modal closes automatically

**If connection fails:**

- [ ] Check error message in the modal
- [ ] Cross-reference with `FIXES_AND_ERROR_HANDLING.md`
- [ ] Most common: "No Futures Trading permission" → Need NEW API key
- [ ] Run `python check_connection.py` to diagnose

---

## Phase 5: Verify Connection Works ✅

### Check Dashboard:

- [ ] Account section shows your balance
- [ ] Risk status visible (Daily capital: $10, Leverage: 25x)
- [ ] Trades history visible (probably empty initially)
- [ ] ML status showing ("Not trained" initially)

### Check Backend Logs:

- [ ] Terminal with `python app.py` shows:
  ```
  [CONNECT] Attempting connection...
  [CONNECT] API Key: mx_abc123...
  [CONNECT] ✅ Success! Balance: $10.00
  ```

---

## Phase 6: Ready to Trade! 🚀

### What Happens Next:

- [ ] Bot monitors signals in real-time
- [ ] System automatically executes trades (up to 5 per day)
- [ ] Each trade tracked in database
- [ ] After 5 closed trades, ML model retrains
- [ ] Daily statistics updated automatically
- [ ] Account balance updated in real-time

### First Trade Expectations:

- [ ] Check trade date/time in history
- [ ] Verify position opened in MEXC account
- [ ] Monitor position SL/TP execution
- [ ] Track PnL and win rate

---

## 🐛 Troubleshooting Checklist

### "Backend not running"

- [ ] Open PowerShell/Terminal
- [ ] Navigate to: `cd c:\Users\DELL\Documents\mexc-trading-bot`
- [ ] Run: `python app.py`
- [ ] Wait for: "Running on http://localhost:5000"

### "Connection failed [401]"

- [ ] Check API key is copied exactly (no spaces)
- [ ] Check API Secret is full length
- [ ] Verify "Futures Trading" permission in MEXC

### "Connection failed [403]"

- [ ] "Futures Trading" permission not enabled!
- [ ] **Action**: Delete API key, create NEW one
- [ ] Make sure ✓ is checked for "Futures Trading"

### "Connection timeout"

- [ ] Check internet connection
- [ ] Verify you can access https://www.mexc.com
- [ ] Try connecting again in 1 minute
- [ ] Check MEXC status page

### "Backend shows error about modules"

- [ ] Run: `pip install -r requirements.txt`
- [ ] Check Python version: `python --version` (must be 3.12+)
- [ ] Try: `python -c "from app import app; print('OK')"`

---

## 📊 System Requirements Verification

- [ ] Python 3.12+ installed
- [ ] Flask 3.0.0
- [ ] pandas
- [ ] scikit-learn
- [ ] ccxt (for MEXC API)
- [ ] requests
- [ ] flask-cors
- [ ] numpy

**Check all installed:**

```bash
pip list | findstr "Flask pandas scikit ccxt requests"
```

---

## 🎯 Success Criteria

**Connection is successful when:**

1. ✅ Backend running on localhost:5000
2. ✅ HTML UI loads without JS errors
3. ✅ Status indicator is 🟢 green
4. ✅ Account balance displays
5. ✅ No error messages in modal or browser console
6. ✅ Backend console shows: `[CONNECT] ✅ Success!`

---

## 📝 Important Notes

- **API Key**: Keeps connection to MEXC alive
- **API Secret**: Proves you own the account (keep secret!)
- **Futures Trading**: Required for perpetual trading
- **$10 Limit**: Protects you while testing
- **25x Leverage**: Can amplify wins but also losses
- **5 Trades/Day**: Prevents over-trading

---

## ⏱️ Expected Timeline

| Task                       | Time               |
| -------------------------- | ------------------ |
| Get MEXC credentials       | 5-10 min           |
| Test connection (optional) | 2-3 min            |
| Connect via UI             | 1-2 min            |
| First trade execution      | Depends on signals |
| **Total Setup**            | **~10-15 minutes** |

---

## 🎁 Files Available

| File                          | Purpose                      |
| ----------------------------- | ---------------------------- |
| `app.py`                      | Backend API (localhost:5000) |
| `futures-scanner (2).html`    | Web UI for connections       |
| `check_connection.py`         | Diagnostic tool              |
| `COMPLETION_SUMMARY.md`       | What was fixed               |
| `FIXES_AND_ERROR_HANDLING.md` | Error code reference         |
| `AFTER_FIXES_QUICK_START.md`  | Quick start guide            |
| `SETUP_CHECKLIST.md`          | **This file**                |

---

## ✨ Next Actions

1. **Right now**:
   - [ ] Make sure `python app.py` is running
   - [ ] Keep that terminal open

2. **Next 5 minutes**:
   - [ ] Get MEXC API credentials
   - [ ] Ensure "Futures Trading" ✓ is checked

3. **Next 10 minutes**:
   - [ ] Open `futures-scanner (2).html`
   - [ ] Click 🔌 and connect

4. **Then**:
   - [ ] Watch for first signal
   - [ ] See first trade execute
   - [ ] Monitor ML learning

---

## 🆘 Emergency?

1. Check `FIXES_AND_ERROR_HANDLING.md` for your specific error
2. Run `python check_connection.py` with real credentials
3. Look at backend console for debug messages
4. Check browser console (F12 → Console) for JS errors
5. Verify API key still exists in MEXC (not deleted/revoked)

---

**Status**: 🟢 Ready to connect!
**Last Updated**: After app.py fixes  
**Estimated Time to First Trade**: 15-30 minutes (including getting credentials)

---

## 🎉 Celebrate When:

- [ ] Backend starts without errors
- [ ] 🟢 Green status indicator appears
- [ ] Account balance shows
- [ ] First trade executes
- [ ] PnL tracking works
- [ ] Daily stats update

**You did it! 🚀**
