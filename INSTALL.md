# 📦 Hướng dẫn cài đặt chi tiết

## 🪟 Windows

### Bước 1: Cài Python
1. Tải Python 3.8+ từ: https://www.python.org/downloads/
2. ✅ Tick "Add Python to PATH" khi cài
3. Kiểm tra: `python --version`

### Bước 2: Cài FFmpeg
**Cách 1: Dùng winget (Khuyến nghị)**
```bash
winget install ffmpeg
```

**Cách 2: Cài thủ công**
1. Tải từ: https://www.gyan.dev/ffmpeg/builds/
2. Chọn: `ffmpeg-release-essentials.zip`
3. Giải nén vào `C:\ffmpeg`
4. Thêm vào PATH:
   - Mở "Environment Variables"
   - Thêm `C:\ffmpeg\bin` vào PATH
5. Kiểm tra: `ffmpeg -version`

### Bước 3: Clone project
```bash
git clone <repo-url>
cd tiktok-automation-bot
```

### Bước 4: Tạo virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate
```

### Bước 5: Cài dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### Bước 6: Cấu hình
1. Copy `.env.example` thành `.env`
2. Điền API keys vào `.env`
3. Cấu hình accounts trong `src/config.py`

### Bước 7: Kiểm tra
```bash
python setup.py
```

---

## 🍎 macOS

### Bước 1: Cài Homebrew (nếu chưa có)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Bước 2: Cài Python & FFmpeg
```bash
brew install python@3.11 ffmpeg
```

### Bước 3: Clone & Setup
```bash
git clone <repo-url>
cd tiktok-automation-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### Bước 4: Cấu hình
```bash
cp .env.example .env
nano .env  # Điền API keys
```

### Bước 5: Kiểm tra
```bash
python setup.py
```

---

## 🐧 Linux (Ubuntu/Debian)

### Bước 1: Cài dependencies hệ thống
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv ffmpeg git
```

### Bước 2: Clone & Setup
```bash
git clone <repo-url>
cd tiktok-automation-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
playwright install-deps  # Cài thêm system dependencies cho Playwright
```

### Bước 3: Cấu hình
```bash
cp .env.example .env
nano .env  # Điền API keys
```

### Bước 4: Kiểm tra
```bash
python setup.py
```

---

## 🔑 Lấy API Keys

### OpenAI API Key
1. Truy cập: https://platform.openai.com/api-keys
2. Đăng nhập/Đăng ký
3. Click "Create new secret key"
4. Copy key (bắt đầu bằng `sk-...`)
5. Nạp tiền vào account: https://platform.openai.com/billing

### Telegram Bot Token
1. Mở Telegram, tìm `@BotFather`
2. Gửi: `/newbot`
3. Đặt tên bot
4. Copy token (dạng: `123456:ABC-DEF...`)

### Telegram Chat ID
1. Tìm `@userinfobot` trên Telegram
2. Gửi: `/start`
3. Copy Chat ID (dạng: `123456789`)

### AdsPower Profile ID
1. Mở AdsPower
2. Tạo profile mới cho mỗi TikTok account
3. Click vào profile → Copy "User ID"
4. Paste vào `src/config.py`

---

## 🧪 Test cài đặt

### Test từng module:
```bash
# Test AI
python src/services/ai_service.py

# Test TTS
python src/services/tts_service.py

# Test Telegram
python src/services/notifier.py

# Test Editor (cần có video trong data/raw/)
python src/editor/editor.py
```

### Test toàn bộ:
```bash
python scratch/verify_features.py
```

---

## ❓ Troubleshooting

### Python không tìm thấy module 'src'
```bash
# Thêm vào đầu file test:
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
```

### FFmpeg không hoạt động
```bash
# Kiểm tra PATH
echo $PATH  # Linux/Mac
echo %PATH%  # Windows

# Test FFmpeg
ffmpeg -version
```

### Playwright lỗi browser
```bash
# Cài lại browser
playwright install chromium

# Linux: Cài thêm dependencies
playwright install-deps
```

### AdsPower không kết nối được
- Đảm bảo AdsPower đang chạy
- Kiểm tra port: http://local.adspower.net:50325
- Thử restart AdsPower

### OpenAI API lỗi 401
- Kiểm tra API key trong .env
- Đảm bảo đã nạp tiền: https://platform.openai.com/billing

---

## 🎯 Bước tiếp theo

Sau khi cài đặt xong:
1. ✅ Chạy `python setup.py` để kiểm tra
2. 📝 Đọc `README.md` để hiểu cách sử dụng
3. 🎬 Thêm URLs vào `urls.txt`
4. 🚀 Chạy: `python src/main.py`

---

Nếu gặp vấn đề, mở issue trên GitHub! 🙏
