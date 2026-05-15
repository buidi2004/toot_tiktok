# 🤖 TikTok Automation Bot

Bot tự động hóa quy trình crawl video từ Douyin, chỉnh sửa, thêm AI voiceover và đăng lên TikTok.

## ✨ Tính năng

- 🎬 **Crawl video** từ Douyin (không watermark)
- 🎨 **Chỉnh sửa video** tự động (thêm border, filter, headline)
- 🗣️ **AI Voiceover** bằng Edge-TTS (tiếng Việt tự nhiên)
- 🤖 **AI Caption** dịch và tối ưu từ tiếng Trung sang tiếng Việt
- 📤 **Auto Upload** lên TikTok qua Playwright
- 💬 **Auto Reply** comment bằng AI
- 📱 **Telegram Notification** theo dõi tiến trình
- 🔄 **Multi-account** hỗ trợ nhiều tài khoản TikTok

## 📋 Yêu cầu hệ thống

- Python 3.8+
- FFmpeg
- AdsPower hoặc GoLogin (quản lý profile)
- OpenAI API Key (cho AI features)
- Telegram Bot (cho notifications)

## 🚀 Cài đặt

### 1. Clone repository
```bash
git clone <repo-url>
cd tiktok-automation-bot
```

### 2. Tạo virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

### 3. Cài đặt dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 4. Cài đặt FFmpeg

**Windows:**
```bash
winget install ffmpeg
# Hoặc tải từ: https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg  # Ubuntu/Debian
```

### 5. Cấu hình môi trường

Tạo file `.env`:
```env
OPENAI_API_KEY=sk-...
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=123456789
```

### 6. Cấu hình TikTok accounts

Chỉnh sửa `src/config.py`:
```python
TIKTOK_ACCOUNTS = [
    {"name": "Kênh 1", "profile_id": "adspower_profile_id_1", "proxy": ""},
    {"name": "Kênh 2", "profile_id": "adspower_profile_id_2", "proxy": ""},
]
```

### 7. Kiểm tra cài đặt
```bash
python setup.py
```

## 📖 Sử dụng

### Chế độ 1: Crawl từ danh sách URLs

1. Thêm URLs vào `urls.txt`:
```
https://v.douyin.com/iF8Y9988S/
https://v.douyin.com/iF8Y9989T/
```

2. Chạy bot:
```bash
python src/main.py
```

### Chế độ 2: Crawl từ profile user

```python
from src.crawler.crawler import DouyinCrawler

crawler = DouyinCrawler()
urls = crawler.get_user_video_urls("https://www.douyin.com/user/MS4wLjABAAAA...", max_videos=50)

# Lưu vào urls.txt
with open("urls.txt", "w") as f:
    f.write("\n".join(urls))
```

### Chế độ 3: Tìm kiếm theo keyword

```python
from src.crawler.crawler import DouyinCrawler

crawler = DouyinCrawler()
urls = crawler.search_videos("affiliate marketing", max_videos=20)

with open("urls.txt", "w") as f:
    f.write("\n".join(urls))
```

## 🧪 Testing

### Test từng module riêng:
```bash
# Test AI Service
python src/services/ai_service.py

# Test TTS Service
python src/services/tts_service.py

# Test Video Editor
python src/editor/editor.py

# Test Crawler
python src/crawler/crawler.py
```

### Test toàn bộ workflow:
```bash
python scratch/verify_features.py
python scratch/test_workflow.py
```

## 📁 Cấu trúc thư mục

```
tiktok-automation-bot/
├── data/
│   ├── raw/              # Video gốc đã crawl
│   ├── processed/        # Video đã chỉnh sửa
│   ├── temp/             # File tạm (TTS, v.v.)
│   ├── music/            # Nhạc nền
│   └── database.json     # Database tracking
├── src/
│   ├── automation/       # Browser automation (Playwright)
│   ├── crawler/          # Douyin crawler
│   ├── editor/           # Video editor (FFmpeg)
│   ├── services/         # AI, TTS, Notifier
│   ├── static/           # Web UI assets
│   ├── templates/        # Web UI templates
│   ├── config.py         # Cấu hình chính
│   ├── main.py           # Entry point
│   └── web_server.py     # FastAPI server (optional)
├── scratch/              # Test scripts
├── .env                  # Environment variables
├── requirements.txt      # Python dependencies
└── setup.py             # Setup checker
```

## ⚙️ Cấu hình nâng cao

### Tùy chỉnh Video Editor

Trong `src/editor/editor.py`:
```python
def process_video(self, input_file, 
                  voiceover_file=None,    # File TTS
                  headline=None,           # Tiêu đề hiển thị
                  add_border=True,         # Thêm viền
                  change_speed=True):      # Thay đổi tốc độ
```

### Tùy chỉnh AI Prompt

Trong `src/services/ai_service.py`, chỉnh sửa prompt:
```python
prompt = f"""
Bạn là chuyên gia TikTok Marketing...
[Tùy chỉnh prompt tại đây]
"""
```

### Tùy chỉnh TTS Voice

Trong `src/services/tts_service.py`:
```python
# Giọng nữ
TTSService(voice="vi-VN-HoaiMyNeural")

# Giọng nam
TTSService(voice="vi-VN-NamMinhNeural")
```

## 🔧 Troubleshooting

### Lỗi: FFmpeg not found
```bash
# Kiểm tra FFmpeg
ffmpeg -version

# Nếu chưa có, cài đặt lại
winget install ffmpeg  # Windows
```

### Lỗi: Playwright browser not found
```bash
playwright install chromium
```

### Lỗi: AdsPower connection failed
- Đảm bảo AdsPower đang chạy
- Kiểm tra port: http://local.adspower.net:50325
- Kiểm tra profile_id trong config.py

### Lỗi: OpenAI API
- Kiểm tra API key trong .env
- Kiểm tra credit: https://platform.openai.com/usage

## 📊 Monitoring

Bot sẽ gửi thông báo qua Telegram:
- ✅ Khi upload thành công
- ⚠️ Khi có lỗi xảy ra
- 📊 Thống kê hàng ngày

## 🛡️ Bảo mật

- ⚠️ **KHÔNG** commit file `.env` lên Git
- 🔒 Sử dụng proxy cho mỗi account
- 🕐 Thêm delay giữa các lần upload
- 🎭 Warm-up account trước khi upload

## 📝 Roadmap

- [ ] Web UI dashboard
- [ ] Scheduler (đăng theo lịch)
- [ ] Analytics & reporting
- [ ] Multi-platform (YouTube Shorts, Instagram Reels)
- [ ] Auto hashtag research
- [ ] Comment bot nâng cao

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first.

## 📄 License

MIT License

## ⚠️ Disclaimer

Tool này chỉ dùng cho mục đích học tập và nghiên cứu. Người dùng chịu trách nhiệm tuân thủ Terms of Service của các nền tảng.

---

Made with ❤️ by [Your Name]
