@echo off
REM Setup script untuk MEXC Trading Bot

echo.
echo ███████████████████████████████████████████████
echo   MEXC TRADING BOT - SETUP
echo ███████████████████████████████████████████████
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python tidak terinstall!
    echo Silakan install Python dari https://python.org
    pause
    exit /b 1
)

echo ✅ Python terdeteksi

REM Upgrade pip first
echo.
echo [1/4] Upgrading pip, setuptools, wheel...
python -m pip install --upgrade pip setuptools wheel --quiet
if %errorlevel% neq 0 (
    echo ⚠️  Warning: pip upgrade had issues, continuing...
)
echo ✅ Pip upgraded

REM Install dependencies
echo.
echo [2/4] Installing dependencies (this may take a minute)...
pip install -r requirements.txt --upgrade
if %errorlevel% neq 0 (
    echo ⚠️  Trying alternative install method...
    pip install -r requirements.txt --no-cache-dir
    if %errorlevel% neq 0 (
        echo ❌ Failed to install dependencies
        echo.
        echo Troubleshooting:
        echo 1. Check internet connection
        echo 2. Try: pip install Flask Flask-CORS python-dotenv requests cryptography
        echo 3. If still fails, manual install each package
        pause
        exit /b 1
    )
)

echo ✅ Dependencies installed

REM Create .env file
echo.
echo [3/4] Setting up environment...

if not exist .env (
    copy .env.example .env
    echo ✅ Created .env file (EDIT dengan API key MEXC Anda)
) else (
    echo ℹ️  .env sudah ada
)

REM Initialize database
echo.
echo [4/4] Initializing database...
python -c "from database import init_db; init_db(); print('✅ Database initialized')" >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  Database init warning (will be created on first run)
)

echo.
echo ███████████████████████████████████████████████
echo   SETUP SELESAI!
echo ███████████████████████████████████████████████
echo.
echo ✅ Setup complete! Next steps:
echo.
echo 1. Edit .env dengan MEXC API key Anda
echo    - MEXC_API_KEY=your_key
echo    - MEXC_API_SECRET=your_secret
echo.
echo 2. Jalankan backend server:
echo    - start.bat
echo.
echo 3. Buka HTML di browser:
echo    - futures-scanner (2).html
echo.
echo 4. Klik tombol "MEXC" untuk connect
echo.
pause
