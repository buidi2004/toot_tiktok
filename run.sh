#!/bin/bash
# Script chạy nhanh cho Linux/Mac

echo "========================================"
echo "  TIKTOK AUTOMATION BOT"
echo "========================================"
echo ""

# Kích hoạt virtual environment
if [ -f .venv/bin/activate ]; then
    source .venv/bin/activate
    echo "[OK] Virtual environment activated"
else
    echo "[ERROR] Virtual environment not found!"
    echo "Please run: python3 -m venv .venv"
    exit 1
fi

# Kiểm tra file urls.txt
if [ ! -f urls.txt ]; then
    echo "[WARNING] urls.txt not found!"
    echo "Creating empty urls.txt..."
    touch urls.txt
    echo "Please add video URLs to urls.txt"
    exit 1
fi

# Đếm số URLs
count=$(grep -c . urls.txt)
echo "[*] Found $count URLs in urls.txt"
echo ""

if [ $count -eq 0 ]; then
    echo "[ERROR] urls.txt is empty!"
    echo "Please add video URLs to urls.txt"
    exit 1
fi

# Chạy bot
echo "[*] Starting bot..."
echo ""
python src/main.py

echo ""
echo "========================================"
echo "  Bot finished!"
echo "========================================"
