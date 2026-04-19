@echo off
REM Start MEXC Trading Bot Backend

echo.
echo ███████████████████████████████████████████████
echo   MEXC TRADING BOT - BACKEND SERVER
echo ███████████████████████████████████████████████
echo.
echo 🚀 Starting Flask server...
echo.

REM Check if .env exists
if not exist .env (
    echo ❌ .env file not found!
    echo Copy .env.example ke .env dan isi dengan API key MEXC
    pause
    exit /b 1
)

REM Start server
python app.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ Server error
    echo Check .env file dan pastikan library sudah terinstall
    pause
    exit /b 1
)
