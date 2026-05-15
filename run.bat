@echo off
REM Script chạy nhanh cho Windows

echo ========================================
echo   TIKTOK AUTOMATION BOT
echo ========================================
echo.

REM Kích hoạt virtual environment
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
    echo [OK] Virtual environment activated
) else (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Kiểm tra file urls.txt
if not exist urls.txt (
    echo [WARNING] urls.txt not found!
    echo Creating empty urls.txt...
    type nul > urls.txt
    echo Please add video URLs to urls.txt
    pause
    exit /b 1
)

REM Đếm số URLs
for /f %%A in ('type urls.txt ^| find /c /v ""') do set count=%%A
echo [*] Found %count% URLs in urls.txt
echo.

if %count% EQU 0 (
    echo [ERROR] urls.txt is empty!
    echo Please add video URLs to urls.txt
    pause
    exit /b 1
)

REM Chạy bot
echo [*] Starting bot...
echo.
python src/main.py

echo.
echo ========================================
echo   Bot finished!
echo ========================================
pause
