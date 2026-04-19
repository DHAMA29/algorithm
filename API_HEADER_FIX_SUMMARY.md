# 🔍 API Key Header Issue - Complete Analysis

## Problem Statement

**Error**: `{"code":400,"msg":"api key required"}`

**What This Means**: MEXC API received your request but the `X-MEXC-APIKEY` header was missing or not sent correctly.

---

## Root Cause

From MEXC API documentation (like shown in your screenshots), **all requests require**:

```
Header: X-MEXC-APIKEY = [your-api-key]
Content-Type: application/json
Signature: [HMAC-SHA256 of query string]
```

**The Problem**: ccxt library (used by original `trading_engine.py`) might not format or send this header correctly for MEXC.

---

## Solution Implemented

### 1. **Custom MEXC API Client** → `mexc_api_client.py`

- ✅ Directly handles HTTP requests
- ✅ Explicitly sets `X-MEXC-APIKEY` header in requests
- ✅ Properly signs requests with HMAC-SHA256
- ✅ Better error reporting
- ✅ Supports both Spot and Futures APIs

### 2. **Header Test Script** → `test_header.py`

- ✅ Tests if headers are sent to MEXC
- ✅ Diagnostic output showing exact problems
- ✅ Can run with your real credentials
- ✅ Safe - only reads account info (no trading)

### 3. **Documentation** → `HEADER_INVESTIGATION.md`

- ✅ Explains the header problem
- ✅ Debugging steps
- ✅ Solutions for common issues

---

## How to Test

### TEST 1: Test Custom Client with Headers

```bash
cd c:\Users\DELL\Documents\mexc-trading-bot
python test_header.py "your_api_key" "your_api_secret"
```

**If working** (✅ SUCCESS):

```
✅ SUCCESS!
   API: FUTURES
   Balance: $10.00
   Message: Connected to MEXC Futures API
```

**If failing** (❌ FAILED):

```
❌ FAILED!
   Error Code: 400
   Error: api key required

⚠️  ERROR: API key header not being sent correctly!
```

### TEST 2: Verify Credentials First

1. Go to https://www.mexc.com → Account → API Management
2. Check your API Key:
   - Should start with `mx_`
   - 30-50 characters long
   - No spaces before/after
3. Check permissions:
   - ✓ Must have "Futures Trading" enabled
   - Cannot have Withdrawal/Transfer permissions
4. Check IP Whitelist:
   - Should be empty (for local testing)
   - Or add your IP address

### TEST 3: Check System Time

```
Windows Terminal:
w32tm /resync

Should show: "The command completed successfully"
```

Time mismatch causes API signature failure!

---

## Why This Happens

The MEXC error code 400 "api key required" doesn't always mean your credentials are wrong!

**Common reasons**:

1. **Header Not Sent** (MOST COMMON)
   - `X-MEXC-APIKEY` header missing from request
   - ccxt might not support MEXC futures correctly
   - Network/firewall stripping headers

2. **Signature Invalid**
   - Computer time not synced with MEXC servers
   - API Secret format wrong
   - Timestamp too old

3. **API Key Format**
   - Spaces before/after key
   - Mixed case issues
   - Truncated key

4. **Permissions**
   - API key created without "Futures Trading"
   - Account has trading restrictions

---

## Files & What They Do

### `mexc_api_client.py` (Custom Client)

**Purpose**: Direct MEXC API integration with proper headers

**Classes**:

- `MEXCSpotClient` - For Spot trading
- `MEXCFuturesClient` - For Futures trading

**Key Feature**: Explicitly sends header in session setup:

```python
self.session.headers.update({
    'Content-Type': 'application/json',
    'X-MEXC-APIKEY': self.api_key  # ← Explicitly set
})
```

### `test_header.py` (Diagnostic Tool)

**Purpose**: Test if custom client can connect

**Usage**:

```bash
python test_header.py "key" "secret"
```

**Output**: Clear success/failure with debugging info

### `HEADER_INVESTIGATION.md` (Documentation)

**Sections**:

- Problem explanation
- Root cause analysis
- How to test
- Debugging steps
- Time sync issues
- Network issues

---

## Integration Path

### Current Status:

- ✅ Custom client created (`mexc_api_client.py`)
- ✅ Test script ready (`test_header.py`)
- ✅ Error handling updated for 400 errors

### Next Steps:

1. You test with `python test_header.py "key" "secret"`
2. If passes → update `trading_engine.py` to use custom client
3. If fails → diagnose using `HEADER_INVESTIGATION.md`

---

## Understanding MEXC Security

MEXC uses three-layer security:

### Layer 1: API Key Authentication

```
Header: X-MEXC-APIKEY = [key]
Purpose: Identifies which account is making the request
Where it goes: HTTP header (not URL/body)
```

### Layer 2: Timestamp

```
Parameter: timestamp = [milliseconds]
Purpose: Prevents replay attacks
Requirement: Must be ±5 min from MEXC server time
```

### Layer 3: Signature

```
Signature = HMAC-SHA256(api_secret, query_string)
Purpose: Proves you own the API key
Protects against: Man-in-the-middle attacks
```

**All three must be correct at the same time!**

---

## Common Issues & Fixes

| Issue            | Symptom                       | Fix                                    |
| ---------------- | ----------------------------- | -------------------------------------- |
| Header not sent  | Error 400 "api key required"  | Use `mexc_api_client.py`               |
| Wrong API key    | Error 401 "Invalid API key"   | Check format `mx_xxx`                  |
| No permission    | Error 403 "Forbidden"         | Delete & create NEW key with Futures ✓ |
| Time out of sync | Error 400 "Invalid timestamp" | Run `w32tm /resync`                    |
| Rate limited     | Error 429                     | Wait 1 minute, retry                   |
| Network blocked  | Timeout / No response         | Check firewall/VPN                     |

---

## Verification Checklist

Before running `test_header.py`:

- [ ] API key starts with `mx_`
- [ ] API key is full length (30-50 chars)
- [ ] No spaces before/after key
- [ ] API Secret is full length (long string)
- [ ] "Futures Trading" permission is ✓ enabled in MEXC
- [ ] IP Whitelist is empty (for local testing)
- [ ] System time is synchronized
- [ ] Internet connection working
- [ ] No active VPN

---

## If test_header.py Still Fails

1. **Check credentials format**:

   ```bash
   # Make sure no typos
   echo "Key: your_key_here"
   echo "Secret: your_secret_here"
   ```

2. **Sync system time**:

   ```bash
   w32tm /resync
   ```

3. **Test internet connectivity**:

   ```bash
   curl https://api.mexc.com/api/v3/ping
   # Should return: {"data":"pong"}
   ```

4. **Check MEXC status**:
   - Can you access https://www.mexc.com in browser?
   - Is MEXC API responding?

5. **Debug with verbose output**:
   - `test_header.py` prints detailed connection info
   - Check what exact error MEXC returns
   - Share that error for further diagnosis

---

## Why Custom Client Over ccxt?

| Feature              | ccxt      | Custom Client  |
| -------------------- | --------- | -------------- |
| Header control       | Limited   | Full control ✓ |
| Error messages       | Generic   | Detailed       |
| Request debugging    | Difficult | Easy ✓         |
| MEXC futures support | Partial   | Full ✓         |
| Header visibility    | Hidden    | Explicit       |
| Signature control    | Automatic | Full control ✓ |

---

## Next: Update trading_engine.py

Once `test_header.py` works, I can:

1. Update `MEXCTrader.connect()` to use custom client
2. Replace ccxt with `mexc_api_client.py`
3. Keep all existing functionality
4. Get proper headers in all requests

---

## Key Takeaway

**Error 400 "api key required" usually means:**
❌ Not that your credentials are wrong  
❌ But that the header `X-MEXC-APIKEY` is not being sent

Use `test_header.py` to verify headers are sent correctly before trying web UI connection!

---

**Test Command**:

```bash
python test_header.py "mx_..." "secret_..."
```

**Then**: Check `HEADER_INVESTIGATION.md` for next steps based on result!
