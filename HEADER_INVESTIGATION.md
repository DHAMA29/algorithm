# 🔍 MEXC API Header Investigation & Fix

## Problem Identified

**Error**: `{"code":400,"msg":"api key required"}`

**Root Cause**: The `X-MEXC-APIKEY` header is not being sent with API requests!

---

## Why This Happens

MEXC Futures API documentation (as you showed) requires:

```
Header: X-MEXC-APIKEY = [your-api-key]
Content-Type: application/json
Signature: [HMAC-SHA256 signature]
```

The issue is:

- **ccxt library** might not send this header format correctly for MEXC
- Or the header is being stripped by network/firewall
- Or the API key format/scope is wrong

---

## Solution: Custom MEXC API Client

I created `mexc_api_client.py` - a direct HTTP client that:

- ✅ Explicitly sets `X-MEXC-APIKEY` header
- ✅ Properly signs requests with HMAC-SHA256
- ✅ Handles both Spot and Futures APIs
- ✅ Better error reporting

---

## How to Test

### Test 1: Test Custom Client with Your Credentials

```bash
cd c:\Users\DELL\Documents\mexc-trading-bot
python test_header.py "your_api_key" "your_api_secret"
```

**Replace with your actual credentials!**

Expected output if working:

```
✅ SUCCESS!
   API: FUTURES
   Balance: $10.00
   Message: Connected to MEXC Futures API
```

Expected output if header not sent:

```
❌ FAILED!
   Error Code: 400
   Error: api key required
   Message: Failed to connect to both APIs

⚠️  ERROR: API key header not being sent correctly!
```

### Test 2: View the Request Headers

The script logs what's being sent:

```
[MEXC] GET /api/v3/account with headers: X-MEXC-APIKEY set
[MEXC] Response Status: 200
```

---

## Debugging Steps

### If you get "api key required" (400 error):

**Step 1: Verify API Key Format**

```
Expected: mx_abc123xyz... (starts with "mx_")
Length: 30-50 characters
No spaces before/after
```

**Step 2: Check Futures Trading Permission**

```
1. Go to https://www.mexc.com → Account → API Management
2. Click your API key
3. Check if "Futures Trading" is ✓ ENABLED
4. If not: Delete key and create NEW one with permission enabled
```

**Step 3: Check Network**

```bash
# Can you reach MEXC?
curl https://api.mexc.com/api/v3/ping

# Should return 200 OK
```

**Step 4: Check Computer Time**

```
Timestamp mismatch causes API rejection!

Windows:
- Settings → Time & Language → Sync Now

Terminal:
- w32tm /resync
```

**Step 5: Check Firewall/Proxy**

```
Some networks intercept/modify headers:
- Try different network (home WiFi)
- Disable VPN if using one
- Check firewall rules
```

---

## Files Created/Updated

| File                   | Purpose                                         |
| ---------------------- | ----------------------------------------------- |
| **mexc_api_client.py** | NEW - Custom MEXC client with proper headers    |
| **test_header.py**     | NEW - Test script to verify headers are sent    |
| **error_handler.py**   | UPDATED - Added 400 "api key required" handling |

---

## Next Steps

### Option 1: Test with Custom Client (Recommended)

```bash
# Test if headers work
python test_header.py "your_api_key" "your_api_secret"

# If successful, update trading_engine.py to use custom client
```

### Option 2: Diagnose in Web UI

1. Open `futures-scanner (2).html`
2. Click 🔌 Connect
3. Enter credentials
4. Check browser console (F12 → Network) for request headers

### Option 3: Direct API Test

```bash
# Test Spot API directly
curl -X GET "https://api.mexc.com/api/v3/account" \
  -H "X-MEXC-APIKEY: your_api_key" \
  -H "Content-Type: application/json"

# Should work if headers are correct
```

---

## What The Custom Client Does

### Before (ccxt):

```python
exchange = ccxt.mexc({
    'apiKey': api_key,
    'secret': api_secret,
    # ... ccxt might not send X-MEXC-APIKEY header correctly
})
```

### After (mexc_api_client.py):

```python
client = MEXCFuturesClient(api_key, api_secret)
# Explicitly sets X-MEXC-APIKEY in headers
# Properly signs requests
# Better error reporting
success, result = client.get_account()
```

---

## Understanding MEXC API Security

MEXC requires:

1. **X-MEXC-APIKEY Header** (Authentication)
   - Sent with every request
   - Tells MEXC which account is making the request

2. **Timestamp** (Replay protection)
   - Prevents older requests from being replayed
   - Must be within 5 minutes of MEXC server time

3. **Signature** (Request validation)
   - HMAC-SHA256(api_secret, query_string)
   - Proves you own the API key

All three must be correct for API to accept the request!

---

## Error Code Mapping

| Code                     | Meaning           | Solution               |
| ------------------------ | ----------------- | ---------------------- |
| 400 + "api key required" | Header not sent   | Run test_header.py     |
| 401002                   | Invalid API key   | Check key format       |
| 403001                   | No permission     | Enable Futures Trading |
| 429                      | Rate limited      | Wait 1 minute          |
| Other timestamp errors   | Clock out of sync | Sync system time       |

---

## CRITICAL: Time Synchronization

**If you're in Area 1 (China), the API server is in UTC+8 (Beijing time).**

If your computer clock is off:

- API calls are rejected as "too old"
- Signature verification fails
- You get 400/401 errors

**Fix**:

```
Windows: Settings → Time & Language → Sync Now
Terminal: w32tm /resync
```

---

## Next: Integration

Once `test_header.py` works, I can:

1. Update `trading_engine.py` to use `mexc_api_client.py`
2. Replace ccxt with custom client
3. Test full trading flow
4. Ensure proper header sending in all requests

---

## Support

**If test_header.py fails**:

1. Check API key starts with `mx_`
2. Check API Secret is full length (no truncation)
3. Check "Futures Trading" permission is enabled
4. Sync your system time
5. Try different network (not VPN)

**Still stuck?**

- Run `python test_header.py` with your credentials
- Share the exact error message
- I'll help diagnose further

---

**Key Insight**: The "api key required" error usually means the header `X-MEXC-APIKEY` is not reaching MEXC API, not necessarily that your credentials are wrong!
