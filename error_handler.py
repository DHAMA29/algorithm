"""
MEXC Error Code Handler & Translator
Based on: https://www.mexc.com/api-docs/futures/error-code
"""

# MEXC Error Code Dictionary
MEXC_ERRORS = {
    # 400 - Bad Request
    "400": "Bad Request - Request format invalid or API key not sent",
    "400001": "Invalid request body",
    "400002": "Missing required parameter",
    "400003": "Parameter error",
    "400004": "Invalid request method",
    "400_api_key": "API key required - X-MEXC-APIKEY header not sent",
    
    # 401 - Unauthorized
    "401": "Unauthorized - Authentication failed",
    "401001": "Missing API key",
    "401002": "Invalid API key",
    "401003": "API key expired",
    "401004": "API key IP restricted",
    "401005": "Invalid signature",
    "401006": "Missing signature",
    "401007": "API key permission denied",
    "401008": "Invalid passphrase",
    "401009": "API key deleted",
    
    # 403 - Forbidden
    "403": "Forbidden - Access denied",
    "403001": "Insufficient permissions",
    "403002": "Account restricted",
    "403003": "Trading disabled",
    "403004": "IP not whitelisted",
    
    # 404 - Not Found
    "404": "Not Found",
    "404001": "Endpoint not found",
    
    # 429 - Rate Limited
    "429": "Rate limit exceeded",
    "429001": "Too many requests",
    
    # 500 - Server Error
    "500": "Internal Server Error",
    "500001": "Service temporarily unavailable",
    "500002": "Service maintenance",
    
    # 503 - Service Unavailable
    "503": "Service Unavailable",
}

# Trading specific errors
TRADING_ERRORS = {
    "110001": "Order quantity invalid",
    "110002": "Order price invalid",
    "110003": "Insufficient balance",
    "110004": "Order already exists",
    "110005": "Leverage error",
    "110006": "Risk limit exceeded",
    "110007": "Position not exists",
    "110008": "Position amount invalid",
}

def parse_mexc_error(exception_str):
    """
    Parse MEXC exception and return detailed error info
    
    Returns: {
        'code': error_code,
        'status': http_status,
        'message': human_readable_message,
        'solution': suggested_solution,
        'full_error': original_error_string
    }
    """
    error_str = str(exception_str)
    result = {
        'code': 'UNKNOWN',
        'status': 'ERROR',
        'message': 'Unknown error',
        'solution': 'Check API key, secret, and connection',
        'full_error': error_str[:500]
    }
    
    # Parse different error formats from ccxt/MEXC
    
    # Format 1: "mexc GET https://... status 401 ... 'code': 401010, 'msg': 'Invalid API key'"
    if 'status' in error_str:
        if '400' in error_str and ('api key' in error_str.lower() or 'required' in error_str.lower()):
            result['status'] = '400'
            result['code'] = '400_API_KEY'
            result['message'] = 'API Key header not sent to MEXC'
            result['solution'] = '''The X-MEXC-APIKEY header is not reaching MEXC API.

Solutions:
1. Check network/internet connection
2. Verify API key is correct (no spaces/special chars)
3. Check if firewall/proxy is blocking headers
4. Verify computer clock is synchronized (timestamp mismatch)
5. Try: python test_header.py "key" "secret" to diagnose
6. Check if VPN is affecting the connection'''
            
        elif '401' in error_str:
            result['status'] = '401'
            result['code'] = '401002'
            result['message'] = 'Invalid API Key or Secret'
            result['solution'] = '1. Copy API key from MEXC again\n2. Ensure no spaces or special chars\n3. Regenerate API key if needed\n4. Check Futures Trading permission is enabled'
            
        elif '403' in error_str:
            result['status'] = '403'
            result['code'] = '403001'
            result['message'] = 'API permissions missing or IP restricted'
            result['solution'] = '1. Check API has Futures Trading permission\n2. Check IP whitelist settings\n3. Try disabling IP restriction'
            
        elif '429' in error_str:
            result['status'] = '429'
            result['code'] = '429001'
            result['message'] = 'Rate limit exceeded - too many requests'
            result['solution'] = 'Wait 1-2 minutes before retrying'
            
        elif '500' in error_str or '503' in error_str:
            result['status'] = '500'
            result['code'] = '500001'
            result['message'] = 'MEXC server error or maintenance'
            result['solution'] = 'Check MEXC status page and retry in 1 minute'
            
        return result
    
    # Format 2: "capital/config/getall"
    if 'capital' in error_str and 'getall' in error_str:
        result['code'] = '401005'
        result['message'] = 'Invalid API signature or authentication failed'
        result['solution'] = '''1. Verify API Key is correct
2. Verify API Secret is correct (should be long string)
3. Ensure no accidental spaces at start/end
4. Check system time is synchronized (NTP)
5. Regenerate API key from MEXC'''
        return result
    
    # Format 3: Direct error messages
    if 'signature' in error_str.lower():
        result['code'] = '401005'
        result['message'] = 'Invalid signature - authentication failed'
        result['solution'] = 'Verify API Secret is exactly correct'
        
    elif 'unauthorized' in error_str.lower():
        result['code'] = '401002'
        result['message'] = 'Unauthorized - API key invalid'
        result['solution'] = 'Check API Key from MEXC Account → API Management'
        
    elif 'forbidden' in error_str.lower():
        result['code'] = '403001'
        result['message'] = 'Forbidden - No Futures Trading permission'
        result['solution'] = 'Enable "Futures Trading" when creating API key'
        
    elif 'connect' in error_str.lower() or 'timeout' in error_str.lower():
        result['code'] = 'NETWORK'
        result['message'] = 'Network connection error'
        result['solution'] = '''1. Check internet connection
2. Check if MEXC is accessible
3. Check firewall/proxy settings
4. Try again in a few seconds'''
        
    return result

def format_error_response(exception_str, include_raw=True):
    """Format error untuk send ke frontend"""
    error_info = parse_mexc_error(exception_str)
    
    formatted = f"""❌ Connection Error [{error_info['code']}]

Message: {error_info['message']}

Solutions:
{error_info['solution']}"""
    
    if include_raw:
        formatted += f"\n\nRaw Error: {error_info['full_error']}"
    
    return formatted, error_info

def print_error_details(exception_str):
    """Print detailed error info to console/logs"""
    error_info = parse_mexc_error(exception_str)
    
    print(f"\n{'='*70}")
    print(f"MEXC ERROR DETAILS")
    print(f"{'='*70}")
    print(f"Code: {error_info['code']}")
    print(f"Status: {error_info['status']}")
    print(f"Message: {error_info['message']}")
    print(f"\nSolution:")
    for line in error_info['solution'].split('\n'):
        if line.strip():
            print(f"  {line}")
    print(f"\nFull Error: {error_info['full_error']}")
    print(f"{'='*70}\n")

# Common solution messages
SOLUTIONS = {
    'invalid_api_key': '''
❌ Invalid API Key

Solutions:
1. Copy API Key from MEXC:
   - Login to https://www.mexc.com
   - Go to Account → API Management
   - Check your Active API Key
   - Make sure to copy the FULL key, no truncation

2. Check format:
   - Should start with "mx_"
   - Should be ~30-50 characters
   - No spaces at start/end

3. If lost, regenerate:
   - Delete old API key
   - Create new one
   - Make sure permission "Futures Trading" is ✓ checked
''',
    
    'api_key_not_sent': '''
❌ API Key Header Not Sent

This means the X-MEXC-APIKEY header is not reaching MEXC API.

Solutions:
1. Check Internet Connection
   - Verify you can access https://www.mexc.com
   - Check if internet is working

2. Check Network/Firewall
   - Some corporate networks block API requests
   - Try a different network (home WiFi vs office)
   - Check if VPN is enabled and blocking

3. Check Computer Clock
   - Timestamp mismatch causes API rejection
   - Sync your system time: Settings → Time & Language → Sync Now
   - In terminal: `w32tm /resync`

4. Test with Diagnostic Script
   - Run: python test_header.py "your_key" "your_secret"
   - This shows exact error from MEXC

5. If Still Failing
   - Regenerate API key in MEXC
   - Try different API key with "Futures Trading" permission
   - Contact MEXC support
''',
    
    'invalid_secret': '''
❌ Invalid API Secret

Solutions:
1. API Secret is shown ONLY ONCE when created
   - You cannot view it again!
   - Must have copied it at creation time

2. If lost, you MUST:
   - Delete the API key
   - Create a NEW API key
   - Copy both Key and Secret immediately

3. When copying secret:
   - Copy the FULL string
   - Ensure NO spaces before/after
   - Paste exactly without modification
''',
    
    'no_permission': '''
❌ API Key has no Futures Trading Permission

Solutions:
When creating API key in MEXC:
1. Go to Account → API Management
2. Click Create New API
3. SET PERMISSIONS:
   ☑️ Futures Trading ← MUST CHECK THIS
   ☐ Spot Trading (optional)
   ☐ Margin Trading (optional)
4. DO NOT check: Withdrawals, Transfer

If existing key has no Futures permission:
- Delete the key
- Create NEW key with Futures Trading enabled
''',
    
    'ip_restricted': '''
❌ API Key IP Restricted

Solutions:
Option 1: Disable IP restriction
1. Go to MEXC Account → API Management
2. Edit the API Key
3. Set "IP Whitelist" to EMPTY or "0.0.0.0"

Option 2: Add your IP
1. Go to MEXC Account → API Management
2. Edit the API Key
3. Add your laptop IP in whitelist
4. To find your IP: Visit whatismyipaddress.com
''',
    
    'network_error': '''
❌ Network Connection Error

Solutions:
1. Check internet connection
2. Try another network
3. Check if MEXC is accessible:
   - Open https://www.mexc.com in browser
   - Should load normally
4. Check firewall/VPN
5. Try again in 1 minute
''',
}
